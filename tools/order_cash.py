"""Check one conditional purchase against dated unrestricted cash. Python 3.9+."""
import json
import re
import sys
from datetime import date


def unique_fields(pairs):
    record = {}
    for name, value in pairs:
        if name in record:
            raise ValueError(f"Duplicate field: {name}")
        record[name] = value
    return record


def fields(record, required):
    if not isinstance(record, dict) or set(record) != set(required.split()):
        raise ValueError(f"Expected fields: {required}")


def integer(value, name, minimum=None):
    if type(value) is not int or (minimum is not None and value < minimum):
        raise ValueError(f"{name} must be an integer" + (f" >= {minimum}" if minimum is not None else ""))
    return value


def iso_date(value):
    if not isinstance(value, str):
        raise ValueError("Use YYYY-MM-DD dates")
    parsed = date.fromisoformat(value)
    if parsed.isoformat() != value:
        raise ValueError("Use YYYY-MM-DD dates")
    return parsed


def analyze(plan):
    fields(plan, "currency decimal_places as_of opening_unrestricted floor capacity_units requested_units events")
    if not isinstance(plan["currency"], str) or not re.fullmatch("[A-Z]{3}", plan["currency"]):
        raise ValueError("Provide a three-letter uppercase currency label")
    places = integer(plan["decimal_places"], "decimal_places", 0)
    if places > 3:
        raise ValueError("Supported decimal_places are 0 to 3")
    floor = integer(plan["floor"], "floor", 0)
    capacity = integer(plan["capacity_units"], "capacity_units", 0)
    quantity = integer(plan["requested_units"], "requested_units", 0)
    opening = plan["opening_unrestricted"]
    if opening is not None:
        integer(opening, "opening_unrestricted")
    last_date = iso_date(plan["as_of"])
    if not isinstance(plan["events"], list) or not plan["events"]:
        raise ValueError("Provide at least one dated clearing event")

    seen = {"opening"}
    cumulative_base = cumulative_setup = cumulative_per_unit = 0
    # Opening is itself a checkpoint, including for an already-deficient baseline.
    prefixes = [("opening", plan["as_of"], 0, 0, 0)]
    for event in plan["events"]:
        fields(event, "id date base_cash setup_outflow unit_outflow")
        event_id = event["id"]
        if not isinstance(event_id, str) or not event_id.strip() or event_id in seen:
            raise ValueError("Event IDs must be unique nonempty strings; opening is reserved")
        seen.add(event_id)
        current_date = iso_date(event["date"])
        if current_date < last_date:
            raise ValueError("Events must be listed in clearing order on or after as_of")
        last_date = current_date
        cumulative_base += integer(event["base_cash"], "base_cash")
        cumulative_setup += integer(event["setup_outflow"], "setup_outflow", 0)
        cumulative_per_unit += integer(event["unit_outflow"], "unit_outflow", 0)
        prefixes.append((event_id, event["date"], cumulative_base, cumulative_setup, cumulative_per_unit))

    schedule = []
    first_breach = None
    required = baseline_required = 0
    maximum = capacity if opening is not None else None
    for event_id, day, base, setup, per_unit in prefixes:
        movement = base - (setup if quantity else 0) - quantity * per_unit
        required = max(required, floor - movement)
        baseline_required = max(baseline_required, floor - base)
        cash = opening + movement if opening is not None else None
        headroom = cash - floor if cash is not None else None
        if headroom is not None and headroom < 0 and first_breach is None:
            first_breach = event_id
        if maximum is not None:
            after_setup = opening + base - setup - floor
            if after_setup < 0:
                maximum = 0
            elif per_unit:
                maximum = min(maximum, after_setup // per_unit)
        schedule.append({"id": event_id, "date": day, "net_change_since_opening": movement,
                         "requested_cash": cash, "requested_headroom": headroom})
    # A zero order cannot repair a pre-existing breach. Zero and no feasible plan differ.
    if opening is None:
        status = "opening_unknown"
    elif opening < baseline_required:
        status, maximum = "baseline_breach", None
    elif quantity > capacity:
        status = "over_capacity"
    elif first_breach is not None:
        status = "below_floor"
    else:
        status = "within_floor_and_capacity"
    return {"currency": plan["currency"], "decimal_places": places, "status": status,
            "maximum_feasible_units": maximum, "requested_units": quantity,
            "required_opening_for_requested": required, "required_opening_for_zero_order": baseline_required,
            "requested_peak_cash_gap": None if opening is None else max(0, required - opening),
            "requested_first_cash_breach": first_breach, "schedule": schedule}


def main():
    try:
        if len(sys.argv) != 1:
            raise ValueError("Read one plan from standard input; no arguments")
        plan = json.load(sys.stdin, object_pairs_hook=unique_fields)
        result = analyze(plan)
    except (ValueError, TypeError, RecursionError) as error:
        print(f"Invalid order plan: {error}", file=sys.stderr)
        return 2
    print(json.dumps(result, indent=2, allow_nan=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
