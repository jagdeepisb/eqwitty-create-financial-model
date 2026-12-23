<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/banner-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="assets/banner-light.svg">
    <img src="assets/banner-light.svg" alt="eqwitty. When does cash run low? Trace receipts and payments." width="900">
  </picture>
</p>

# Create a Financial Model

Can you pay for equipment this month if customers pay a month late? Use this founder methodology to connect sales, delivery and payment dates to the cash available for a decision. Start with the records you have. An idea can support a driver model. Reconciled opening records can support linked financial statements.

**Resources** · [Financial model guide](methodology.md) · [Editable model](examples/linked/equipment-decision.xlsx) · [Model review checklist](templates/model-review.md)

Copy the [full prompt](prompts/website.md) into a private assistant and add your decision and available records. You can leave the version out. The assistant checks the latest published stable edition by default. If access or verification fails, it can still complete the supported work from the prompt and should explain the limits.

**Prompts** · [Create a financial model](prompts/master.md)

## Use the Prompt

Open the [master prompt](prompts/master.md), copy its full text, and fill in your decision, deadline and authorized records. It includes the method for assistants that cannot open the repository. For an assistant with repository access, use this shorter invocation.

```text
Use this GitHub repository:
jagdeepisb/eqwitty-create-financial-model
Check the latest stable release unless I specify a revision. Verify its full commit and required files. If unavailable, disclose the gap and ask for the full offline prompt.
Read AGENTS.md, prompts/master.md
and methodology.md at that revision.
List any files you could not read.
Decision and deadline: [describe].
Authorized records and gaps: [list].
Build the model the records support.
Show checks and what would change
the decision.
```

## Choose a starting point

| Your starting point | Work through |
| --- | --- |
| An idea or an untested price | [Select operating drivers](workpapers/drivers.md) |
| Cash pressure or incomplete opening records | [Build a 13-week cash plan](workpapers/cash-13-weeks.md) |
| Reconciled historical figures | [Link the monthly schedules](workpapers/monthly-model.md) |
| An order that might leave cash too tight | [Calculate the maximum quantity](workpapers/order-ceiling.md) |
| A collection or acquisition assumption to test | [Check forecast evidence](workpapers/forecast-evidence.md) |

## Worked decisions

- [Equipment purchase](examples/linked/README.md) — Open the editable monthly model, change collections and trace the decision through cash, profit and the balance sheet.
- [A supplier deposit with incomplete records](examples/partial-input.md) — Work out the minimum opening cash and prepare a handoff for capital planning.
- [One month of subscription revenue](examples/worked-example.md) — Compare immediate and delayed collection while holding service delivery constant.

For a stock order, follow the [dated supplier-payment example](workpapers/order-ceiling.md) to see why a payment due before a receipt can set the order limit.

Use the [decision record](templates/decision-record.md) to keep period definitions, source evidence, conflicting figures and next actions together. The [research register](research/SOURCES.md) explains where accounting policy needs specialist review.

## Use the files

[Open the example workbook](examples/linked/equipment-decision.xlsx) · [Sources and limits](research/SOURCES.md) · [How to verify this edition](RELEASE.md)

Download and extract the repository first. Keep your completed work in a separate private folder. The examples are fictional. Review the evidence, timing and assumptions before relying on a conclusion.

## Licensing

Original methodology, educational content, prompts and instructional templates use [CC BY 4.0](LICENSES/CC-BY-4.0.txt). Original code, scripts and automated tests use [MIT](LICENSES/MIT.txt). All rights reserved for Eqwitty branding, logos and visual identity. Fonts and other third-party material retain their own terms.

See the [licensing guide](LICENSE.md) for attribution and mixed files, and [notices](NOTICE.md) for credits and third-party rights.

**eqwitty.** · [tryeqwitty.com](https://tryeqwitty.com)

## Monthly cash and first breach

Opening unrestricted cash of 104 and a reserve of 20 with three monthly outflows of 28, 28 and 29 leaves 19 in month three. Cutting the last outflow by one meets the reserve exactly.

Use this fictional check before relying on the editable [decision record](templates/decision-record.md). The [automated example](tests/test_decision_check.py) shows the inputs and expected result.
