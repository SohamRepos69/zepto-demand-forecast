# Prompt library

## D1. Prompt for the festive multiplier step

**Task:** Write one SQLite query that returns the festive multiplier for each category and festival, using data up to origin week 144.

**Context:**

- Table `weekly_demand`, one row per SKU per week: `sku_id` (text), `week_no` (integer), `week_start` (text date), `is_festive_week` (integer, 0 or 1), `festival_label` (text, NULL in non-festive weeks), `weekly_units` (decimal), `price_inr` (integer).
- Table `sku_master`, one row per SKU: `sku_id` (text), `sku_name` (text), `category` (text), `launch_date` (text date).
- The tables join on `sku_id`.

**Constraints:**

- Baseline of a SKU for week W: the average `weekly_units` of its weeks with `is_festive_week = 0` among weeks W-12 to W-1.
- A SKU qualifies for week W only if it has at least 4 such weeks. Leave out SKU-weeks that do not qualify.
- Festive ratio: `weekly_units` of festive week W divided by the baseline for W.
- Multiplier: the average festive ratio over all qualifying SKUs of the category and all festive weeks with that label and `week_no <= 144`.
- Use nothing after week 144.
- Find non-festive weeks with `is_festive_week = 0`, never with `festival_label = ''`.
- Use only the columns listed.
- List assumptions instead of guessing.

**Format:** First the SQL in one code block. Then a table with the columns `category`, `festival_label`, `n_ratios` and `multiplier` (2 decimals), sorted by category and festival. Then a list of assumptions.

## D3. Library entry

**Name:** Festival uplift by category

**Use When:** You need to compare sales in a festival week with normal sales before it.

**Inputs:** {sales_table}, {sku_table}, {calendar_table}, {festival_name}, {year}, {baseline_weeks}

**Prompt:**

> Write one SQLite query for the uplift of {festival_name} {year} by category. Uplift is the units in the festival week divided by the average weekly units of the non-festive weeks among the {baseline_weeks} weeks before it. Use {sales_table}, {sku_table} and {calendar_table}. Find the festival week from `festival_label` in {calendar_table}, and do not type a week number from memory. Use only the columns I list. Weekly units are 7 times the average of the non-blank daily units. List assumptions instead of guessing. Return category, festival units, baseline units and uplift.

**Check Before Sending:**

- [ ] The festival week number was looked up in the calendar, and the baseline window ends one week before it
- [ ] Festive weeks are left out of the baseline
- [ ] `sku_id` is trimmed and in uppercase, so the join loses no rows
- [ ] Entry errors above 1,000 units a day are blank
- [ ] Exact duplicate rows are removed
- [ ] Blank days are not counted as 0

**Last Updated:** 1 January 2027
