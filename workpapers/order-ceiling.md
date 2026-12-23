# How many units can you commit to?

**Decision.** A fictional equipment-parts trader wants 100 kits. The supplier can deliver up to 120. The bank reports £12,150, of which £1,500 is protected. The owner requires £3,450 of unrestricted cash at every clearing event. A larger order earns no additional cash inside this test horizon. Confirm those conditions before using the result.

**84 kits is the cash limit.** At 100 kits, the rent payment takes unrestricted cash to £2,810, £640 below the floor. The customer clears later the same day. An end-of-day forecast would approve the commitment on incomplete evidence.

<p>
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="../assets/workflow-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="../assets/workflow-light.svg">
    <img src="../assets/workflow-light.svg" width="480" alt="Cash at six clearing events for 100 kits. Rent leaves £2,810, £640 below the £3,450 floor. The later customer payment restores cash to £5,910. The table gives all balances.">
  </picture>
</p>

| Clearing event | Independent cash movement | Conditional purchase payment | Cash at 100 kits | Cash at 84 kits |
| --- | ---: | ---: | ---: | ---: |
| 1 Apr · opening | £10,650 available | — | £10,650 | £10,650 |
| 2 Apr · payroll | −£1,900 | — | £8,750 | £8,750 |
| 2 Apr · order | — | £240 setup plus £40 per kit | £4,510 | £5,150 |
| 3 Apr · rent clears first | −£1,700 | — | £2,810 | £3,450 |
| 3 Apr · customer clears | +£3,100 | — | £5,910 | £6,550 |
| 4 Apr · dispatch | −£420 | £15 per kit | £3,990 | £4,870 |

The 85th kit takes cash to £3,410 when rent clears. If bank evidence establishes that the customer clears **before** the rent, the limit becomes 109 kits. At dispatch the positive-order cash is £9,490 − £55 × quantity, so 110 kits leave £3,440. A promise of earlier payment belongs in a scenario until clearing is supported.

## Apply the calculation to your own order

1. Start with reconciled unrestricted opening cash. List all fixed operating and financing cash events by actual clearing date and within-day sequence. Record the floor, demand/capacity cap, purchase-only fees and dated per-unit payments. Keep an unknown financing receipt out of the committed case. If same-day order is unknown, run both orders, including payments first.
2. For each checkpoint calculate **A** = opening + cumulative signed cash independent of this order − floor. If any A is negative, even zero units fail the floor. Ask the owner to revisit the baseline separately.
3. For a positive whole-unit order, subtract cumulative conditional setup **S** and cumulative per-unit outlay **U × q**. Where U > 0, the ceiling is the integer floor of (A − S) / U. Where U = 0, check A ≥ S directly. If any checkpoint cannot support one unit but the baseline is viable, the maximum is zero. Take the smallest admissible quantity across checkpoints and the physical/demand cap.
4. Check quantity zero independently (no conditional fee), the maximum, the next unit and the proposed order. Record the first failed payment, trough and peak gap. For unknown opening, compute the largest value of **floor − cumulative proposed net movement**, including opening itself. It is the opening cash the plan needs. In the example 100 kits require £11,290; zero kits require £7,050.
5. Compare the cost of waiting, lost demand, minimum order lots and noncash consequences before deciding. The owner confirms the bank evidence, supplier timing and committed demand before signing. A cash-feasible order can still destroy value.

## Editable inputs and optional check

Copy [stock-order.json](../examples/stock-order.json) for a private case. Run the standard-library [calculator](../tools/order_cash.py) locally. It reads one JSON document from standard input and writes a result to standard output.

```sh
python tools/order_cash.py \
  < examples/stock-order.json
```

| Field | Meaning and validation |
| --- | --- |
| `currency`, `decimal_places` | One reporting currency label and scale, 0–3 decimal places. Every money field is an integer at that scale. At 2 decimal places, 175 means 1.75 currency units. The tool performs no FX conversion. |
| `as_of`, `opening_unrestricted`, `floor` | ISO opening date, verified unrestricted cash or JSON null, constant nonnegative floor in the same units. |
| `capacity_units`, `requested_units` | Nonnegative whole quantities. Set capacity to the lower documented physical or demand limit. |
| `events` | Ordered rows with a unique ID, ISO date, signed baseline cash, nonnegative setup outflow conditional on any positive order and nonnegative outflow per unit. On the same date, array order is clearing order. A documented zero is an input. An unresolved event amount requires separate bounded runs. |
| Results | `requested_cash` and `requested_headroom` show every checkpoint. `maximum_feasible_units` is null for an unknown opening or a failing zero-order baseline. Read `status` with the amount; inspect both capacity and cash when the requested order exceeds both. The required opening and peak gap refer to the requested quantity even if capacity is lower. |

**Boundary.** Constant floor, single currency, indivisible units, linear payment terms, finite horizon, and no order-dependent receipts within the horizon. For lot sizes, tiered discounts, taxes with thresholds, quantity-dependent sales receipts or variable floors, enumerate eligible quantities and recompute each event path. For valuation, profitability or funding choice, use separate evidence and decisions. Transfer any **dated** funding gap using the [decision record](../templates/decision-record.md).
