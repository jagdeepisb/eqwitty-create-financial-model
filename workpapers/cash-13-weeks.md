# A rolling 13-week direct cash plan

Use this when a dated payment, a payroll run or funds held for someone else can change the answer within a month. The decision is whether to commit, defer or resize a payment. Use unrestricted cash in one currency. List restrictions and bank reconciliation separately. Where deadlines within a week matter, split that week by day or settlement timestamp before authorizing a payment.

## Build one editable sheet

Name the tab **Weekly**. Enter whole currency units, or retain cents consistently. Keep the untouched prior forecast. In B2 enter the Monday start date; in B3 enter verified unrestricted opening cash or leave blank; in B4 enter the owner's nonnegative constant floor. For a variable floor add dated amounts to each week and calculate the maximum of each week's floor less cumulative movement. Record the opening-date floor as well.

Use row 7 for headings and rows 8–20 for weeks 1–13 in chronological order. Enter receipts and payments as positive magnitudes. A confirmed zero means the schedule was checked. Blank is unknown. Label input source IDs beside each week or maintain a separate event sheet keyed to week/date, counterparty class and evidence ID. The formula cells below use English Excel notation and copy down through row 20 except where a first-week formula differs.

| Column | Meaning | Row 8; subsequent rule where different |
| --- | --- | --- |
| A | Week starting | `=IFERROR(IF(AND(ISNUMBER($B$2),$B$2>0,$B$2=INT($B$2),WEEKDAY($B$2,2)=1),$B$2,""),"")`; A9 = `=IF(ISNUMBER(A8),A8+7,"")` then copy down |
| B | Customer/processor cash available | Input by **cleared date**, after distinguishing merchant funds and restrictions |
| C | Other unrestricted receipts | Input, excluding debt/equity |
| D | Financing receipts | Input only for named, dated scenario; run no/delay alternative |
| E | Inventory/supplier cash | Input dated contractual payment |
| F | Payroll, rent and other operating cash | Input from payroll and payment calendar |
| G | Taxes, capex, principal and other cash payments | Input from itemized event ledger; exclude transfers within unrestricted cash |
| H | Weekly net | `=IF(AND(COUNT(B8:G8)=6,MIN(B8:G8)>=0),SUM(B8:D8)-SUM(E8:G8),"")` |
| I | Cumulative net since opening | `=IF(COUNT($H$8:H8)=ROWS($H$8:H8),SUM($H$8:H8),"")` |
| J | Closing unrestricted cash | `=IF(COUNT($B$3,I8)=2,$B$3+I8,"")` |
| K | Closing headroom | `=IF(AND(COUNT(J8,$B$4)=2,$B$4>=0),J8-$B$4,"")` |
| L | Weekly status | `=IF(COUNT(K8)=0,"UNKNOWN",IF(K8<0,"BREACH","AT/ABOVE"))` |

Set date validation on B2. A missing date, a time fraction or a start other than Monday leaves the dated result unknown. Relative week amounts can still support a required-opening estimate. Set B4 and flow inputs to nonnegative numbers. Add the following decision cells. A shortfall already present at opening belongs in the decision. Missing or invalid inputs must be resolved or explicitly bounded.

| Cell | Result | Exact formula |
| --- | --- | --- |
| B22 | Minimum opening cash required, applying floor at opening and week ends | `=IF(AND(COUNT(I8:I20)=13,ISNUMBER(B4),B4>=0),MAX(0,B4-MIN(0,I8:I20)),"")` |
| B23 | First observed breach at opening or a week end; format numeric result as date | `=IF(OR(COUNT(B3:B4,A8)<>3,B4<0),"UNKNOWN",IF(B3<B4,A8,IF(COUNTIF(L8:L20,"BREACH")>0,INDEX(A8:A20,MATCH("BREACH",L8:L20,0))+6,IF(COUNT(K8:K20)=13,"NONE","UNKNOWN"))))` |
| B24 | Largest modeled gap, including opening | `=IF(COUNT(B22,B3)=2,MAX(0,B22-B3),"")` |

An unknown week blocks every subsequent cumulative balance. A valid observed breach before that week remains reportable. B23 identifies the observation date: Monday for an opening shortfall, Sunday for a weekly closing shortfall. Use exact clearing dates to identify an earlier payment deadline within the interval. Include the last confirmed period in the decision. Transfers from legally restricted cash enter only when release is supported. Borrowing capacity is distinct from cash in the bank.

## Use it every week

Reconcile last week's modeled closing to cleared cash and restrictions; tag each difference as timing, amount, scope or unresolved. Shift the window one week and add a new week 13. Keep signed deposits, aged AR and settlement receipts separate from the sales forecast. Sum dated cash **events** back to calendar months, splitting weeks spanning month-end. Reconcile the cash bridge on matching dates; prorating a payroll or settlement can hide a breach.

Run base, delayed-collections, no-funding and defer-spend branches as relevant. For each return the floor, first breach, maximum shortfall, its week, triggers and who owns the next action. Escalate payment priority, solvency and restricted-fund questions. Transfer the dated gap to capital planning without choosing a security or lender. Try the [worked partial-input case](../examples/partial-input.md).
