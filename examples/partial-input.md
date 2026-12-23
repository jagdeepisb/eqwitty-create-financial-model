# Can the prototype team place a supplier deposit?

A fictional workshop is considering a nonrefundable deposit on 3 July 2028. Its owner requires USD 2,000 of unrestricted cash at opening and at every week end. The cash ledger, opening trial balance and bank confirmation are missing at the decision cutoff. Keep the deposit conditional and calculate how much opening cash the decision needs. No balance sheet or historical profit is supportable.

## Fictional inputs

The owner supplied hypothetical operating payments (O1) of 500 each week. A supplier quote (S1) places a 3,500 deposit in week 1. The collections sheet (C1) assumes 2,500 in week 2, 3,200 in week 4 and 500 weekly in weeks 5–13. All other categories are explicitly zero for this isolated scenario. The customer has not confirmed the week 2 clearing date. The downside moves that receipt in full to week 4. Both branches assume no new financing.

In [the editable inputs](partial-cash-inputs.csv), the two customer columns are alternatives. For each branch, paste its customer column into Weekly B8:B20 and the remaining five flow categories into C:G, following the [weekly formula specification](../workpapers/cash-13-weeks.md). Enter 3 July 2028 in B2, leave B3 blank and enter 2000 in B4.

| Week starting | Base net | Base cumulative | Delayed net | Delayed cumulative |
| --- | ---: | ---: | ---: | ---: |
| 3 Jul | −4,000 | −4,000 | −4,000 | −4,000 |
| 10 Jul | +2,000 | −2,000 | −500 | −4,500 |
| 17 Jul | −500 | −2,500 | −500 | −5,000 |
| 24 Jul | +2,700 | +200 | +5,200 | +200 |
| 31 Jul through 25 Sep, per week | 0 | +200 | 0 | +200 |

**Base requires 6,000 of unrestricted opening cash. Delayed collection requires 7,000.** The end of week 13 looks identical under both assumptions. Using that endpoint to approve the deposit misses the week 3 trough. Absolute closing cash, first actual floor breach and size of any funding gap remain unknown without the opening cash.

## Conditional handoff to capital planning

| Field | Information that can travel without another repository |
| --- | --- |
| Decision and evidence status | Whether to commit the deposit. All figures are fictional. The timing of C1 and opening unrestricted cash are unresolved. |
| Basis and horizon | USD units, one entity, Monday weeks from 3 July through 1 October 2028, direct unrestricted cash, fixed floor 2,000. |
| Cash need if evidence arrives | If an independently verified 6,200 of unrestricted cash is later established, base week 1 closes at 2,200 (200 headroom). Under delay, week 2 closes at 1,700 (300 below floor), week 3 at 1,200 (peak shortfall 800). |
| Strongest contrary explanation | A receipt can clear after a payment within the same week. Map bank settlement and deposit deadline to actual dates before accepting the week-end result. Obtain supplier agreement before assuming any deferral. |
| Owner, date and action | Before 3 July, the founder obtains bank/restriction reconciliation and cleared-date confirmation, then tests daily timing. Until then keep the order conditional. Capital planning can compare ways to meet a **verified, dated** shortfall with deferral; financing structure and approvals stay with the founder and advisers. |

A later sale or an accounting profit cannot verify today's cash. Historical ledger gaps remain open even if the bank subsequently confirms the spendable balance.
