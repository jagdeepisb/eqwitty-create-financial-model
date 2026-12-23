# Build a monthly close and forecast

**Decision.** Can the business accept the new operating commitment, and in which month does it constrain cash? Use a bounded cash model when you only know cash and dated movements. Use the integrated route when supported ledger balances and policies can explain both the opening and each movement. If a material opening account or revenue policy is unresolved, isolate the affected schedule and qualify the decision.

## Set the calendar and the cutoff

Set an actual close date, explicit fiscal year-end, 12 monthly or mapped fiscal periods (including 4-4-5 where used), local reporting currency, scale, accounting basis and entity perimeter. Record FX source/date, transaction currency and reporting translation separately when material. Do not add month-end stock balances when forming quarterly or annual statements. Sum flows and use the final closing balance for stocks. Eliminate internal sales, loans and transfers on consolidation, or state that the model is single-entity.

At the actual cutoff tie bank balances, deposits in transit and outstanding payments to the ledger. Identify restricted cash and undeposited processor funds separately. Tie invoice subledger to AR, purchase aging to AP, stock counts to inventory, asset register to PP&E, signed financing schedules to debt/equity and the trial balance to the statements. Document each difference, its owner and whether later figures depend on it. A spreadsheet that balances after entering an invented equity number fails this step.

## Assign a place to each input and formula

| Tab role | Editable fields | Formula outputs and controls |
| --- | --- | --- |
| Control and evidence | Entity, fiscal close, as-of, scenario, floor, version, source IDs | Active scenario, input readiness and scope |
| Actuals | Locked snapshot or separate immutable source copy, ledger map, opening balances, bank reconciliation | Trial-balance residual, ledger/subledger differences |
| Drivers | Volume, price, timing, capacity, cost, service dates, payment terms, scenario-specific overrides | Service earned, billed, due and collected by vintage |
| Schedules | Confirmed contract, inventory, asset and financing events | AR/AP, prepayments, inventory, tax, PP&E, debt and equity closings |
| Statements | User edits belong in upstream schedules | Monthly P&L, BS, direct and indirect cash, restricted/unrestricted split |
| Decision and checks | Prior frozen forecast and selected alternative | First breach, lowest headroom, scenario bridge, residuals and decision owner |

For blank required inputs, show an explicit blocker and suppress the dependent headline. A confirmed zero and an excluded category need different labels. Keep historical values and assumptions visually and textually differentiated. Retain the original to compare against later reforecasts.

## Build in dependency order

The following are economic identities. Implement each for the relevant period and currency. The [linked model](../examples/linked/README.md) gives a complete fictional subset with editable cells.

| Schedule | Period calculation, using positive balance and expense magnitudes | What to check |
| --- | --- | --- |
| Performance | Recognize the portion delivered under the adopted policy. Invoiced but unperformed work increases a contract liability. Earned but not unconditionally billable work may increase a contract asset. | Trace one advance and one arrears event end-to-end. Never count billing and recognition twice. |
| AR and customer cash | Closing AR = opening + invoices − collections − credits − write-offs. Where invoices include indirect tax, reconcile it separately from revenue. | Collection vintage percentages across time cannot exceed eligible invoice value. Count opening AR only once. |
| Supplier AP | Closing AP = opening + purchases/expenses on credit − cash paid − credits. Cash-bought assets bypass AP. Separate capex payables when reconciling operating cash. | Trace the due date and cash payment. Reconcile payable and inventory cash timing. |
| Inventory | Opening carrying value + eligible purchase/conversion cost − costs released on sale − losses/write-downs + eligible returned stock = close. | Match units at cost to the value roll-forward. Write-down is noncash at recognition. Avoid double counting the same adjustment in indirect cash. |
| Assets and depreciation | Gross close = opening + eligible additions − disposed cost. Accumulated depreciation close = opening + charge − depreciation removed on disposal. Derive net PP&E and reconcile impairment. | Start depreciation when available for use under the supported policy. Cap depreciation at depreciable carrying amount. Cash follows the payment date and can precede use. |
| Debt and equity | Debt close = opening + draws + capitalized amounts per terms − principal repaid ± supported adjustments. Model interest on dated outstanding principal and contractual day-count basis. Contributed equity follows actual/assumed issuance, separately identified. | Separate principal, interest, fees and noncash conversion. Use an explicit opening-balance or dated convention to avoid a cash/interest circularity. |
| Tax | Reconcile taxable base to book profit. Model expense, payments and payable separately by jurisdiction. Carry losses only subject to applicable limits. Document indirect tax, credit and deferred-tax scope. | A missing tax profile is an unknown exposure. Publish pre-tax results or bounded sensitivity and route policy to a qualified adviser. |
| Profit and equity | Net income = recognized revenue − COGS − opex − depreciation − interest − tax ± other supported items. Retained earnings close = opening + net income − distributions ± documented adjustments. | Check the opening balance against the ledger and isolate direct-to-equity movements. |
| Cash and BS | Direct CFO = customer cash − supplier/payroll/other operating payments under the stated classifications. Add investing and financing cash and, if applicable, FX on cash. Indirect CFO starts from a stated profit subtotal, adds noncash items and reverses investing/financing P&L items then adjusts operating balances (asset increases use cash, liability increases provide cash). | Match direct vs indirect CFO using consistent classifications, end cash vs ledger/BS, and assets − liabilities − equity for every period. Exclude debt, owner distributions and financing equity from operating working capital. |

## Close and explain the change

Freeze the prior plan, then map the newly closed actual period to the same scope and dates. For a single product with comparable units, prior plan 100 units × 20 = 2,000 and actual 90 × 22 = 1,980. Under a volume-then-price bridge, volume contributes (90−100) × 20 = −200 and price contributes 90 × (22−20) = +180. The residual is zero. For mixed portfolios calculate by SKU and define treatment of new or discontinued items.

Bridge cash separately. If plan collections were 2,000 and actual collections 1,500 on the same invoice pool, investigate the 500 receivable timing difference before treating it as permanent loss. Reconcile signed actual movements to the closing balance and reforecast forward from that close. Retain an unexplained residual until resolved. Do not rewrite the previous plan. Compare base to combined downside and defer/decline/no-funding options, with the driver that changes the action and its evidence deadline.

Use the [review checklist](../templates/model-review.md) on every supported period. Escalate complex revenue arrangements, grants, leases, pensions, consolidation, regulatory capital, tax or solvency questions beyond the model's remit.

## Repair a decision after the close

Keep the issued model, a copy of the new close and a separate working revision. Reproduce the old headline using its original inputs. Locate the first changed source amount, period definition or formula. Reconcile each repaired account forward before replacing any management figure. Record the before/after value, reason, first affected period, downstream cash decision and reviewer. Recalculate one unrelated metric as a control. A financing draw changes available cash and can change interest under its terms. Show cash before financing, confirmed financing and a separately labeled possible financing path. For nonpositive or unstable operating burn, report the dated cash-floor path; a cash/burn shortcut needs positive representative burn and a stated cash basis. Use [forecast evidence](forecast-evidence.md) to compare revisions without hindsight.
