import pandas as pd


def show(step, df):
    """Print the row count and the number of distinct sku_id values."""
    print(step, "| rows:", len(df), "| distinct sku_id:", df["sku_id"].nunique())


sales = pd.read_csv("data/raw_daily_sales.csv")
show("Before cleaning", sales)

# Rule 1: drop exact duplicate rows
sales = sales.drop_duplicates()
show("After rule 1", sales)

# Rule 2: strip spaces from sku_id and make it uppercase
sales["sku_id"] = sales["sku_id"].str.strip().str.upper()
show("After rule 2", sales)

# Rule 3: keep only the digits of the price
sales["price_inr"] = sales["selling_price"].str.replace(r"\D", "", regex=True).astype(int)
show("After rule 3", sales)

# Rule 4: more than 1,000 units in a day is an entry error, so make it blank
errors = sales["units_sold"] > 1000
sales.loc[errors, "units_sold"] = None
show("After rule 4", sales)
print("Values blanked by rule 4:", errors.sum())

# Rule 5: all other blanks stay blank, they are not 0
show("After rule 5", sales)
print("Blank units_sold in total:", sales["units_sold"].isna().sum())

sales = sales[["sale_date", "sku_id", "units_sold", "price_inr"]]
sales.to_csv("data/clean_daily_sales.csv", index=False)
