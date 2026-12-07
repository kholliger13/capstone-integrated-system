"""Edition B market-implied gross margins at the frozen closing price."""

from corporate import COST_project1_revised as model
from corporate.edition_b import load_edition_b


def edition_b_reverse_dcf():
    decision, price_date, config = load_edition_b()
    return {
        "decision_date": str(decision),
        "price_date": str(price_date),
        "endpoints": {
            str(allocation): model.reverse_margin(
                lease_interest_in_costs=allocation, valuation_date=decision, config=config,
            )
            for allocation in (0, 63)
        },
    }
