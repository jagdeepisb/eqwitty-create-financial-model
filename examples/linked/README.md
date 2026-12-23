# Can the studio order its inspection bench?

A fictional studio completes inspection jobs and invoices on acceptance. The owner is considering a $4,800 bench in May 2028. The immediate decision is whether the business can pay cash for it while keeping unrestricted cash at or above $5,000 at each month end through July. This example assesses affordability. It contains no evidence of incremental sales or investment return.

Open [the editable workbook](equipment-decision.xlsx) in a spreadsheet application. Change the collection case at `Decision!C5` and recalculate. Blue-tinted cells hold editable assumptions or opening records. Periods run from May to July across columns C–E. The opening record is dated 30 April. Amounts are nominal USD in individual dollars, with outflow inputs entered as positive magnitudes. The owner sets the floor.

## Decision and reversal condition

| Current invoices collected in month of issue | May cash | June cash | July cash | Lowest headroom |
| --- | ---: | ---: | ---: | ---: |
| Base, 50% | 5,660 | 7,668 | 9,309 | 660 |
| Slow, 0% | 1,660 | 2,868 | 4,109 | (3,340) |
| Fast, 100% | 9,660 | 12,468 | 14,509 | 4,660 |

In the base case the order clears the floor by only $660 in May. Collecting $3,340 of May's $8,000 invoices in May covers the floor exactly (41.75%), assuming the full $2,000 opening receivable and the $2,000 loan draw arrive as scheduled. The downside misses the floor in all three months. Defer the order until a dated 13-week forecast shows its payment and all financing arrive in time. A month-end balance can conceal a missed payment earlier that month.

The delayed-collections case preserves May's $528 net income. It moves $4,000 from cash into receivables. Another explanation for the thin cushion is financing dependence. Set May's draw at `Assumptions!C13` to zero on a copy: May base cash falls to $3,660 and June interest falls from $60 to $40. Setting only May capex to zero instead yields $10,460 in May base cash. Holding jobs constant isolates cash timing. Revise that assumption if jobs require the new bench.

## Fictional records and model boundary

| Record | Locator and status | Facts or assumptions |
| --- | --- | --- |
| TB-1 | `Opening!C7:C13`, fictional 30 April close | Cash 9,000, receivables 2,000, trade payables 1,000, debt 4,000, paid-in capital 6,000. Retained earnings, tax payable, equipment and all other accounts open at documented zero. No restricted cash. |
| OP-1 | `Assumptions!C8:E11`, forecast | 40, 48, 52 jobs accepted. Each earns and bills $200 and incurs $40 supplier expense, payable the next month. Fixed operating cash expense is $5,500 monthly. No customer deposits, cancellations or advance billing. |
| AR-1 | `Assumptions!C22:E25`, scenario | Each month collects all opening receivables plus the selected share of current invoices. This assumes full recovery within one subsequent month. Provide an aging or collections curve for longer delays and defaults. |
| FA-1 | `Assumptions!C12:E12` and `C19`, forecast | Pay $4,800 in May. All additions enter service on day one of purchase month, with zero residual and 24 months straight-line depreciation. No opening equipment, disposals or impairment. The workbook accepts whole useful lives of at least three months, its fixed horizon. |
| FN-1 | `Assumptions!C13:E18`, forecast | Draw $2,000 at May close, repay $500 at each of the June and July closes, issue $1,000 equity in June. Interest is paid monthly at 12% annually on opening principal. All contributions, draws and repayments are scenario assumptions. No fees or dividends. |
| TX-1 | `Assumptions!C17:E17`, simplifying assumption | Apply 20% to positive book profit as a proxy and pay the previous month's provision next month. No tax benefit for losses, loss carryforwards, deferred tax or indirect taxes. No jurisdiction or filing treatment is implied. |

The month-end posting order allows financing to affect closing cash immediately. It changes interest from the next month. Net income includes depreciation, interest and current tax. Capital and unrestricted cash follow actual cash timing. A negative projected cash balance quantifies an uncovered need.

## Inspect the links

| What to inspect | Where | Independent tie |
| --- | --- | --- |
| Month-one receipts and operating profit | `Forecast!C10:C24` | Earn/bill 40 × 200 = 8,000. Collect 2,000 + 50% × 8,000 = 6,000. Profit before tax = 8,000 − 1,600 − 5,500 − 200 − 40 = 660. |
| Operating cash by two methods | `Forecast!C51:E56` | Direct May = 6,000 − 1,000 − 5,500 − 40 − 0 = −540. Indirect May = 528 + 200 − 2,000 increase in receivables + 600 increase in payables + 132 increase in tax payable = −540. |
| Cash decision | `Forecast!C50:E59` | May = 9,000 − 540 − 4,800 + 2,000 = 5,660. Cash gap against floor = max(0, 5,000 − 5,660) = 0. Check each later month as well. |
| Opening and closing balance sheets | `Opening!C15:C16`, `Forecast!C62:E65` | April assets = liabilities + equity = 11,000. May assets = 5,660 + 4,000 + 4,600 = 14,260. May liabilities = 1,600 + 132 + 6,000 = 7,732. Equity = 6,000 + 528 = 6,528. |
| Roll forward | `Forecast!D21:E50` | Forecast uses previous closing receivables, supplier and tax payables, equipment cost and depreciation, debt, contributed capital, retained earnings and cash as the next opening. |

The input summary on Assumptions row 27 is diagnostic. Each calculation uses the inputs it needs. A missing May draw leaves May revenue ($8,000), interest ($40) and net income ($528) available. Closing cash and the next month's interest are unknown. A missing May floor leaves May cash ($5,660) available and the equipment decision open.

A missing May supplier cost leaves May's direct cash flow at −$540 because May pays April's suppliers. May income and June payments are unknown. A confirmed cash-floor breach still requires deferral even if unneeded accrual inputs or a later period are incomplete. Passing the complete hurdle requires reconciled accounts for every period. Forecast row 48 checks each repayment against opening principal plus the current draw, counted once. A repayment above this amount prevents a cash or closing-debt conclusion. An exact repayment clears the balance and the next month's interest is zero.

A missing selected rate or required amount yields a source warning and unavailable dependent results. Enter a known zero explicitly. A missing opening balance prevents a complete statement decision. A mismatch leaves the residual visible. The workbook's cutoff is fixed, so use a new version when a month closes. Tie it to the ledger, preserve the prior forecast, and explain the differences in volume, price and collection timing.

## Reproduce the checks

The [frozen reference](reference.json) contains original expected values for all three months. It is an answer key for workbook regression, separate from the prompt benchmark. Run the following command from the repository root.

```sh
python -m unittest discover -s tests -p test_linked_model.py -v
```

The native suite has 23 variants. Fifteen cover the original scenario and boundary cases. Eight exercise a missing draw, cash floor, supplier cost, useful life or equity receipt, excessive or exact principal repayment, and a confirmed breach with incomplete accrual accounts. Each checks figures expected to survive as well as affected results.

The standard-library tests inspect this workbook's visible sheets, formulas, local dependencies and saved base values. With LibreOffice Calc installed (`soffice` on PATH), the native test opens disposable variants with formula caches removed, recalculates them, and compares freshly saved values. It skips explicitly when Calc is unavailable. A synthetic trial balance and a successful model test provide no accounting assurance.
