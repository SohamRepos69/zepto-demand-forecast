import pandas as pd
from backtest import ape
from forecast import ORIGIN, festive_multipliers, load_weekly

COLD_SKUS = ["SKU031", "SKU032", "SKU033"]


def forecast_cold_start():
    """Forecast weeks 145 to 148, then run the Navratri check and print the intervals."""
    weekly = load_weekly()
    multipliers = festive_multipliers(ORIGIN)
    weeks = pd.read_csv("data/calendar.csv").drop_duplicates("week_no")
    weeks = weeks[weeks["week_no"].between(ORIGIN + 1, ORIGIN + 4)]
    rows, checks, intervals = [], [], []
    for sku_id in COLD_SKUS:
        sku = weekly[weekly["sku_id"] == sku_id]
        category, price = sku["category"].iloc[0], sku["price_inr"].iloc[0]
        normal = sku[sku["is_festive_week"] == 0]["weekly_units"]
        n, base = len(normal), normal.mean()
        margin = 1.96 * normal.std() / n ** 0.5
        intervals.append([sku_id, n, base, normal.std(), base - margin, base + margin])
        for week in weeks.itertuples():
            multiplier = multipliers[(category, week.festival_label)] if week.is_festive_week else 1.0
            units = base * multiplier
            rows.append([sku_id, week.week_no, week.festival_label, n, base, multiplier, units, price, units * price])
        for week in sku[sku["is_festive_week"] == 1].itertuples():
            predicted = base * multipliers[(category, "Navratri")]
            checks.append([sku_id, week.week_no, predicted, week.weekly_units, ape(week.weekly_units, predicted)])
    forecast = pd.DataFrame(rows, columns=["sku_id", "week_no", "festival_label", "n_weeks", "baseline_units",
                                           "multiplier", "forecast_units", "price_inr", "value_inr"])
    forecast.to_csv("outputs/forecast_cold_start.csv", index=False)
    print("Cold-start rows:", len(forecast), "| Total INR:", round(forecast["value_inr"].sum()))
    print(forecast.round(2).to_string(index=False))
    print("Navratri check:")
    check = pd.DataFrame(checks, columns=["sku_id", "week_no", "predicted", "actual", "ape"])
    print(check.round(2).to_string(index=False))
    print("Mean ape:", round(check["ape"].mean(), 2))
    print("Baseline intervals:")
    print(pd.DataFrame(intervals, columns=["sku_id", "n", "baseline", "sd", "low", "high"]).round(1).to_string(index=False))


if __name__ == "__main__":
    forecast_cold_start()
