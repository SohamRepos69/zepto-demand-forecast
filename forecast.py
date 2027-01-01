import os
import pandas as pd

ORIGIN = 144


def load_weekly():
    """Return the weekly table with each SKU's name and category added."""
    weekly = pd.read_csv("data/weekly_demand.csv")
    skus = pd.read_csv("data/sku_master.csv")
    return weekly.merge(skus[["sku_id", "sku_name", "category"]], on="sku_id")


def baseline(weekly, sku_id, week):
    """R2: mean units of the non-festive weeks among the 12 weeks before `week`.

    Returns None when the SKU has fewer than 4 such weeks (a cold-start SKU).
    """
    past = weekly[(weekly["sku_id"] == sku_id)
                  & (weekly["week_no"].between(week - 12, week - 1))
                  & (weekly["is_festive_week"] == 0)]
    if len(past) < 4:
        return None
    return past["weekly_units"].mean()


def festive_multipliers(origin):
    """R3 and R4: mean festive ratio for each category and festival, up to the origin week."""
    weekly = load_weekly()
    weekly = weekly[weekly["week_no"] <= origin]
    festive = weekly[weekly["is_festive_week"] == 1].copy()
    festive["baseline"] = [baseline(weekly, s, w) for s, w in zip(festive["sku_id"], festive["week_no"])]
    festive = festive.dropna(subset=["baseline"])
    festive["ratio"] = festive["weekly_units"] / festive["baseline"].astype(float)
    return festive.groupby(["category", "festival_label"])["ratio"].mean()


def make_forecast(origin):
    """R5: forecast the 4 weeks after the origin for every SKU that qualifies."""
    weekly = load_weekly()
    weekly = weekly[weekly["week_no"] <= origin]
    multipliers = festive_multipliers(origin)
    weeks = pd.read_csv("data/calendar.csv").drop_duplicates("week_no")
    weeks = weeks[weeks["week_no"].between(origin + 1, origin + 4)]
    rows = []
    for (sku_id, category, price), _ in weekly.groupby(["sku_id", "category", "price_inr"]):
        base = baseline(weekly, sku_id, origin + 1)
        if base is None:
            continue
        for week in weeks.itertuples():
            multiplier = multipliers[(category, week.festival_label)] if week.is_festive_week else 1.0
            units = base * multiplier
            rows.append([sku_id, week.week_no, week.week_start, week.festival_label,
                         base, multiplier, units, price, units * price])
    return pd.DataFrame(rows, columns=["sku_id", "week_no", "week_start", "festival_label", "baseline_units",
                                       "multiplier", "forecast_units", "price_inr", "value_inr"])


if __name__ == "__main__":
    os.makedirs("outputs", exist_ok=True)
    forecast = make_forecast(ORIGIN)
    forecast.to_csv("outputs/forecast_next4w.csv", index=False)
    print("Forecast rows:", len(forecast))
    print(forecast.groupby(["week_no", "festival_label"], dropna=False)[["forecast_units", "value_inr"]].sum().round(0))
    print("Total units:", round(forecast["forecast_units"].sum()), "| Total INR:", round(forecast["value_inr"].sum()))
    everyone = load_weekly()[["sku_id", "sku_name"]].drop_duplicates()
    print("Cold-start SKUs left out:")
    print(everyone[~everyone["sku_id"].isin(forecast["sku_id"])].to_string(index=False))
