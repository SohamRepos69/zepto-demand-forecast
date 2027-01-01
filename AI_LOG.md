# AI log

I used Claude (paid plan) as a tutor. It wrote the code and drafted the text for this project. I ran every script on my own computer.

| Task | Tool | What I asked | What I checked | What I changed |
|---|---|---|---|---|
| Supplied scripts | Claude | Copy the two scripts from the brief into files | 30,374 raw rows, as in the brief | none |
| A1, A2 | Claude | Write the cleaning script and the weekly SQL | 30,324 rows, 33 SKUs, 12 blanked and 254 blank, as in the brief | Renamed the folder to `sql` |
| A3 | Claude | Draft the data-quality log | Read it | none |
| B1 to B3 | Claude | Write the forecast functions and the ranking SQL | Ran them, 120 forecast rows as in the brief | none |
| C1 to C3 | Claude | Write the backtest and the accuracy band | Ran it, 360 rows as in the brief | none |
| D1 to D3 | Claude | Draft the prompt, the audit and the library entry | Read it | none |
| E1, E2 | Claude | Draft the memo and the model card | Read it | none |
| E3 | Claude | Write the cold-start query, script and note | Ran them, 12 rows as in the brief | none |
| E5 | Claude | Write the run order and check the repository | none | none |

## Analysis limits

- The data is synthetic, so the results say nothing about real Zepto sales.
- Each festival has only two or three past occurrences.
- The data has no stock levels, so a low-sales day could be a sell-out.
- There are no price changes, offers or competitor data, so the cause of a change in sales is unknown.
- The three new SKUs have only two normal weeks each.
