"""Read-only demo airline adapter. Replace this module with an approved airline API client.

All data below is synthetic. No real bookings or flight operations are accessed.
"""
from datetime import date
from app.schemas import (
    BaggagePolicyInput,
    BookingLookupInput,
    FlightSearchInput,
    FlightStatusInput,
)

_DEMO_FLIGHTS = {
    ("AI202", "2026-12-24"): {
        "flight_number": "AI202", "travel_date": "2026-12-24", "origin": "DEL",
        "destination": "BOM", "status": "On time", "scheduled_departure": "09:15",
        "estimated_departure": "09:15", "scheduled_arrival": "11:25",
        "estimated_arrival": "11:25", "terminal": "3", "gate": "A12",
    },
    ("AI503", "2026-12-24"): {
        "flight_number": "AI503", "travel_date": "2026-12-24", "origin": "BLR",
        "destination": "DEL", "status": "Delayed", "scheduled_departure": "14:10",
        "estimated_departure": "15:00", "scheduled_arrival": "17:00",
        "estimated_arrival": "17:50", "terminal": "1", "gate": "C04",
    },
}

_DEMO_BOOKINGS = {
    ("A1B2C3", "SHARMA"): {
        "booking_reference": "A1B2C3", "passenger_name": "Aarav Sharma",
        "flight_number": "AI202", "travel_date": "2026-12-24", "route": "DEL → BOM",
        "cabin": "Economy", "seat": "18A", "status": "Confirmed",
        "allow_changes": False,
    },
    ("K8M2Q7", "SINGH"): {
        "booking_reference": "K8M2Q7", "passenger_name": "Meera Singh",
        "flight_number": "AI503", "travel_date": "2026-12-24", "route": "BLR → DEL",
        "cabin": "Business", "seat": "4C", "status": "Confirmed",
        "allow_changes": False,
    },
}


def _valid_date(value: str) -> str:
    try:
        return date.fromisoformat(value).isoformat()
    except ValueError as exc:
        raise ValueError("travel_date must use YYYY-MM-DD format") from exc


def flight_status(raw: dict) -> dict:
    args = FlightStatusInput.model_validate(raw)
    key = (args.flight_number.upper(), _valid_date(args.travel_date))
    flight = _DEMO_FLIGHTS.get(key)
    if not flight:
        return {"found": False, "message": "No matching flight in the synthetic demo schedule."}
    return {"found": True, **flight}


def booking_lookup(raw: dict) -> dict:
    args = BookingLookupInput.model_validate(raw)
    key = (args.booking_reference.upper(), args.passenger_last_name.strip().upper())
    booking = _DEMO_BOOKINGS.get(key)
    if not booking:
        return {"found": False, "message": "No demo booking matched those details. Check the reference and surname."}
    # This is mock data only; a production adapter must authenticate the customer first.
    return {"found": True, **booking}


def baggage_policy(raw: dict) -> dict:
    args = BaggagePolicyInput.model_validate(raw)
    allowances = {
        "economy": {"domestic": {"cabin_bags": 1, "cabin_weight_kg": 7, "checked_bags": 1, "checked_weight_kg": 15},
                    "international": {"cabin_bags": 1, "cabin_weight_kg": 7, "checked_bags": 1, "checked_weight_kg": 23}},
        "premium_economy": {"domestic": {"cabin_bags": 1, "cabin_weight_kg": 7, "checked_bags": 2, "checked_weight_kg": 23},
                            "international": {"cabin_bags": 1, "cabin_weight_kg": 7, "checked_bags": 2, "checked_weight_kg": 23}},
        "business": {"domestic": {"cabin_bags": 2, "cabin_weight_kg": 10, "checked_bags": 2, "checked_weight_kg": 32},
                     "international": {"cabin_bags": 2, "cabin_weight_kg": 10, "checked_bags": 2, "checked_weight_kg": 32}},
        "first": {"domestic": {"cabin_bags": 2, "cabin_weight_kg": 10, "checked_bags": 2, "checked_weight_kg": 32},
                  "international": {"cabin_bags": 2, "cabin_weight_kg": 10, "checked_bags": 2, "checked_weight_kg": 32}},
    }
    return {"demo_policy": True, "cabin": args.cabin, "route_type": args.route_type,
            "allowance": allowances[args.cabin][args.route_type],
            "notice": "Synthetic example policy only. Confirm actual allowances with the operating airline."}


def flight_search(raw: dict) -> dict:
    args = FlightSearchInput.model_validate(raw)
    origin, destination = args.origin.upper(), args.destination.upper()
    travel_date = _valid_date(args.travel_date)
    matches = [f for (number, day), f in _DEMO_FLIGHTS.items()
               if day == travel_date and f["origin"] == origin and f["destination"] == destination]
    return {"origin": origin, "destination": destination, "travel_date": travel_date,
            "results": matches, "source": "synthetic_demo_schedule"}
