"""Exact optimizer replay for trial COST returns with a fixed historical universe."""

from dataclasses import dataclass

from investment import portfolio as engine
from investment.satellite import CAP, OBJECTIVE, RESERVE_MIN, TICKERS, exposure, historical_inputs, load_holdings


@dataclass(frozen=True)
class EntryGrid:
    sigma: float
    core_volatility: float
    core_weights: tuple
    satellites_by_risk: tuple

    def select_weights(self, compound_return):
        """Convert the trial rate and select the minimum-volatility feasible grid mix."""
        arithmetic = compound_return + 0.5 * self.sigma ** 2
        for cutoff, weights in self.satellites_by_risk:
            if arithmetic >= cutoff:
                return weights
        return self.core_weights

    def direct_weight(self, compound_return):
        return self.select_weights(compound_return)[-1]


def build_entry_grid(*, qqq_cost=None):
    sleeves, correlations, _, _, _ = historical_inputs("all")
    if qqq_cost is None:
        qqq_cost = load_holdings()["percentage_of_net_assets"] / 100
    covariance = engine.build_covariance_matrix(sleeves, correlations)
    base_sleeves = [*sleeves[:-1], {**sleeves[-1], "return": 0.0}]
    core = None
    core_weights = None
    satellite = []
    for order, weights in enumerate(engine.grid_weights(len(TICKERS), last_sleeve_max_units=1)):
        if exposure(weights, qqq_cost)[2] > CAP + 1e-12:
            continue
        if engine.reserve_eligible_weight(weights, sleeves) < RESERVE_MIN - 1e-12:
            continue
        contribution = engine.expected_return(weights, base_sleeves)
        if weights[-1] == 0 and contribution < OBJECTIVE - 1e-12:
            continue
        key = (engine.portfolio_volatility(weights, covariance), order)
        if weights[-1] > 0:
            cutoff = (OBJECTIVE - 1e-12 - contribution) / weights[-1]
            satellite.append((key, cutoff, tuple(weights)))
        elif core is None or key < core:
            core = key
            core_weights = tuple(weights)
    if core is None:
        raise ValueError("The frozen optimizer grid has no feasible six-fund mix.")
    # The zero-COST mix is unchanged by trial returns. Only lower-risk
    # candidates (including the engine's grid-order tie break) can replace it.
    competitive = tuple((cutoff, weights) for key, cutoff, weights in sorted(satellite) if key < core)
    return EntryGrid(sleeves[-1]["volatility"], core[0], core_weights, competitive)
