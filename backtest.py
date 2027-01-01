import pandas as pd
from forecast import load_weekly, make_forecast

ORIGINS = [94, 113, 134]


def ape(actual, forecast):
    """Absolute percentage error, in percent."""
    return abs(actual - forecast) / actual * 100


def run_backtest():
    """C1: forecast from each past origin and attach the actual units and both errors."""
    weekly = load_weekly()
    parts = []
    for origin in ORIGINS:
        part = make_forecast(origin)
        part.insert(0, "origin", origin)
        parts.append(part)
    result = pd.concat(parts, ignore_index=True)
    actual = weekly[["sku_id", "category", "week_no", "is_festive_week", "weekly_units"]]
    result = result.merge(actual, on=["sku_id", "week_no"], how="left").rename(columns={"weekly_units": "actual_units"})
    result["no_uplift_units"] = result["baseline_units"]
    result["ape_model"] = ape(result["actual_units"], result["forecast_units"])
    result["ape_no_uplift"] = ape(result["actual_units"], result["no_uplift_units"])
    return result


def add_band(result):
    """C3: measure the relative error, check the band and add it to the forecast file."""
    error = (result["actual_units"] - result["forecast_units"]) / result["forecast_units"]
    mu, s = error.mean(), error.std()
    low, high = 1 + mu - 1.96 * s, 1 + mu + 1.96 * s
    inside = result["actual_units"].between(result["forecast_units"] * low, result["forecast_units"] * high)
    print("mu:", round(mu, 4), "| s:", round(s, 4))
    print("Within 1 s:", round((abs(error - mu) <= s).mean() * 100, 1), "% (rule: 68%)")
    print("Within 2 s:", round((abs(error - mu) <= 2 * s).mean() * 100, 1), "% (rule: 95%)")
    print("Actuals inside the band:", round(inside.mean() * 100, 1), "%")
    print("Band: forecast x", round(low, 4), "to forecast x", round(high, 4))
    forecast = pd.read_csv("outputs/forecast_next4w.csv")
    forecast["lower_units"] = forecast["forecast_units"] * low
    forecast["upper_units"] = forecast["forecast_units"] * high
    forecast.to_csv("outputs/forecast_next4w.csv", index=False)
    for name, factor in [("Lower", low), ("Upper", high)]:
        print(name, "units:", round(forecast["forecast_units"].sum() * factor),
              "| INR:", round(forecast["value_inr"].sum() * factor))


if __name__ == "__main__":
    backtest = run_backtest()
    backtest.to_csv("outputs/backtest.csv", index=False)
    errors = ["ape_model", "ape_no_uplift"]
    print("Backtest rows:", len(backtest))
    print("MAPE overall:")
    print(backtest[errors].mean().round(2).to_string())
    print(backtest.groupby("is_festive_week")[errors].mean().round(2))
    print(backtest.groupby("category")[errors].mean().round(2))
    add_band(backtest)
