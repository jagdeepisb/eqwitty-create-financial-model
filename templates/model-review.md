# Model review and recalculation receipt

Work on a copy. Fill in exact file/version or hash, engine and version, as-of date, forecast case, periods reviewed and reviewer role. A static reader can inspect relationships; claiming recalculation requires an application that actually evaluates the saved formulas.

| Check | Perform | Record an observable result |
| --- | --- | --- |
| Boundary and cutoff | Match entity, fiscal calendar, reporting basis, currency/scale, period labels, actual sources and forecast start. | Last closed month, first forecast month, actual-to-opening residuals, blocked schedules. |
| Source independence | Select a key operating assumption and trace it to origin. Compare terms and clearing dates. | ID, locator, independent support or duplicate origin, contrary evidence and owner. |
| Operating economics | Recompute an order/cohort, confirm recognition vs bookings, invoicing and cash. Cap work by inventory or capacity. Check units and denominator. | Formula, input cells, expected and observed value. Zero/negative denominator treatment. |
| Every period | Reconcile opening to prior close for all stocks. Recompute assets − liabilities − equity, retained earnings, direct vs indirect CFO and cash to BS. | Per-period residuals and units. Declare rounding tolerance. Keep material and unknown differences visible. |
| Timing and scenarios | Delay a receipt, switch scenarios and remove a contemplated financing draw. Test a later period and a missing required input versus a confirmed zero. | Input and changed values, first breach and cash gap, affected and unaffected outputs, restored original. |
| Negative cash and funding | Reconcile unrestricted cash separately from restricted/merchant funds. Remove automatic funding assumptions. Inspect the period or day before a payment. | Minimum cash, exact period, floor, peak shortfall, timing caveat and owner. |
| File and formulas | Inspect visible and hidden sheets/rows/ranges, names, external links/connections, stale caches, formula errors, circular references and iteration settings. Check a first/middle/last period formula. | Affected sheet/cell or search scope, results and remaining limits. |
| Recalculation and visual | Open and recalculate a copy in a named engine. Compare a changed input against a separate reference calculation. Reopen the output. Inspect every decision sheet at native scale. | Engine, input→output, source/output identity, missing application checks, clipping or accessibility issues. |
| Founder action | Reconcile the founder-facing totals to the checked model. Explain the strongest alternative, evidence that reverses the decision and specialist route. | Scope, owner, next decision date, pending controls and handoff. |

Use status **passed**, **failed**, **blocked** or **outside stated scope**, with evidence for each. A blank item cannot support sign-off. A full model with an unexplained opening difference cannot support a clean balance-sheet conclusion. If cash alone is verified, deliver the bounded cash result while the owner resolves the discrepancy.

## Controls for a copied schedule

Three ordinary spreadsheet behaviors can change a decision. Addition can treat a blank payment as zero, a sum can omit a missing observation, and rounding each component can move the displayed total. Use the following checks when transferring the dated cash and aging examples into a new workbook. The formulas use English Excel/Calc syntax. For a labeled formula line, select from the first equals sign and paste into the cell named at the left.

**Dated cash.** In B2:F2 enter signed baseline cash movement, positive-order setup outflow, per-unit outflow, previous unrestricted cash and whole-unit order quantity. Record an evidenced zero explicitly. In G2 use the formula below, then roll G2 forward as the next event's previous cash. Validate the quantity against capacity separately. Confirm that the supplied events are complete and ordered before relying on the result.

```text
G2 =IF(COUNT(B2:F2)<>5,"",IF(OR(C2<0,D2<0,F2<0,F2<>INT(F2)),"",E2+B2-IF(F2>0,C2+D2*F2,0)))
```

**Collections at one age.** For each cohort put the age-observed flag in A2 (1 for elapsed, 0 for future), eligible exposure entering the age in B2 and cash that cleared in C2. A future observation has empty B and C. An elapsed observation with no cash needs an explicit zero. Copy D2:F2 down through row 4. D identifies rows needing review, E is exposure and F is cash. Keep the earlier documented credit separate. Excess cash needs reconciliation before it can be used with that exposure.

```text
D2 =IF(COUNT(A2)<>1,"review",IF(AND(A2=0,COUNTA(B2:C2)=0),"future",IF(AND(A2=1,COUNT(B2:C2)=2,B2>=0,C2>=0,C2<=B2),"eligible","review")))
E2 =IF(D2="eligible",B2,IF(D2="future",0,""))
F2 =IF(D2="eligible",C2,IF(D2="future",0,""))
H2 =IF(OR(COUNT(E2:F4)<>6,SUM(E2:E4)<=0),"",SUM(F2:F4)/SUM(E2:E4))
```

H2 is the pooled rate across exactly three cohorts. Expand the range and expected numeric-cell count together. For example, the age-one inputs (1, 600, 450), (1, 560, 400) and (0, blank, blank) yield 850/1,160. Clearing the second observed cash cell makes the pooled rate unavailable. A future row contributes zero to both pool totals and adds no observation. Apply each rate at full precision and round the total once. In the [collection example](../workpapers/forecast-evidence.md), the displayed components of 622.84 and 53.33 produce a full-precision total that rounds to 676.18.

**Paid acquisition.** On a separate sheet put attributed cash spend in B2 and new paying customers from that campaign in C2. In D2 use `=IF(COUNT(B2:C2)<>2,"",IF(OR(B2<0,C2<=0,C2<>INT(C2)),"",B2/C2))`. A documented zero spend and positive denominator give zero CAC. An unknown spend, a zero denominator or an unmatched acquisition cohort cannot support a numeric result. Match the cohort before using the cell. For a reported amount in thousands, show the original unit, scale and full units together, for example £383 thousand × 1,000 = £383,000.

**First observed event and earliest certain event.** Keep a separate 1/0 flag for each dated cash-floor breach or acquisition recovery. Derive flags only from supported balances. A blank means the event is unknown. With flags in chronological order in B2:B5, K2 gives the first *observed* event number. L2 gives the first event only when every preceding observation is known. Both keep a known earlier event when a later amount is missing. A missing earlier flag can make the earliest event uncertain even when a later occurrence is confirmed.

```text
K2 =IFERROR(MATCH(1,B2:B5,0),"")
L2 =IF(ISNUMBER(K2),IF(COUNT(B2:INDEX(B2:B5,K2))=K2,K2,""),"")
```

If all flags are numeric zeros, report no event through the last period. If any are unknown and no event was observed, leave the conclusion open. For example, (0, 0, 1, blank) preserves month three as the first recovery. The latest recovery status and the peak shortfall across an incomplete horizon still need later evidence. In (0, blank, 1, 0), month three is the first observed occurrence, and month two must be resolved to establish the earliest one.
