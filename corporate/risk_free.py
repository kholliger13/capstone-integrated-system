"""Offline DGS10 gate using Project 2's prior-day ALFRED convention."""

import hashlib
import json
from dataclasses import dataclass
from datetime import date, timedelta
from pathlib import Path

from investment.rates_data import parse_snapshot

SNAPSHOTS = Path(__file__).resolve().parents[1] / "data" / "rates_source_vintages"
SERIES = "DGS10"


@dataclass(frozen=True)
class RiskFreeRate:
    series: str
    observation_date: date
    vintage_date: date
    percent: float

    @property
    def decimal(self) -> float:
        return self.percent / 100


def load_risk_free_rate(decision_date: date, *, snapshots: Path = SNAPSHOTS) -> RiskFreeRate:
    vintage = decision_date - timedelta(days=1)
    files = list(snapshots.glob(f"{SERIES}_*_{decision_date}_{vintage}.json"))
    if len(files) != 1:
        raise ValueError(
            f"{SERIES}: expected one captured prior-day vintage for decision date "
            f"{decision_date}, found {len(files)}. Check the captured decision dates."
        )
    metadata_path = files[0]
    metadata = json.loads(metadata_path.read_text())
    published = date.fromisoformat(metadata["requested_vintage"])
    if published >= decision_date:
        raise ValueError(f"{SERIES} vintage {published} must precede decision date {decision_date}.")
    if published != vintage or metadata["series"] != SERIES:
        raise ValueError(f"{SERIES}: unexpected series or vintage in {metadata_path.name}.")

    csv_path = metadata_path.with_suffix(".csv")
    if not csv_path.is_file():
        raise ValueError(f"{SERIES}: missing captured file {csv_path.name}.")
    content = csv_path.read_bytes()
    if hashlib.sha256(content).hexdigest() != metadata["sha256"]:
        raise ValueError(f"{SERIES}: checksum mismatch for {csv_path.name}.")

    start = date.fromisoformat(metadata_path.stem.split("_")[1])
    rows = parse_snapshot(content.decode("utf-8-sig"), SERIES, vintage, start, decision_date)
    if rows and rows[-1]["observation date"] == decision_date.isoformat():
        raise ValueError(f"{SERIES}: same-day observation {decision_date} is ineligible.")
    if not rows or rows[-1]["value"] is None:
        raise ValueError(f"{SERIES}: missing eligible rate for decision date {decision_date}.")
    latest = rows[-1]
    return RiskFreeRate(SERIES, date.fromisoformat(latest["observation date"]), vintage, latest["value"])
