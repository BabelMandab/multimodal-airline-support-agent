from app.tools.airline import flight_status, booking_lookup, baggage_policy, flight_search


def test_flight_status_known_synthetic_flight():
    result = flight_status({"flight_number": "AI202", "travel_date": "2026-12-24"})
    assert result["found"] is True
    assert result["status"] == "On time"
    assert result["gate"] == "A12"


def test_flight_status_unknown_flight_is_explicit():
    result = flight_status({"flight_number": "AI999", "travel_date": "2026-12-24"})
    assert result["found"] is False


def test_booking_lookup_requires_both_reference_and_surname():
    result = booking_lookup({"booking_reference": "A1B2C3", "passenger_last_name": "Sharma"})
    assert result["found"] is True
    assert result["seat"] == "18A"
    assert result["allow_changes"] is False


def test_baggage_policy_returns_demo_notice():
    result = baggage_policy({"cabin": "economy", "route_type": "domestic"})
    assert result["allowance"]["checked_weight_kg"] == 15
    assert result["demo_policy"] is True


def test_flight_search_matches_route_and_date():
    result = flight_search({"origin": "DEL", "destination": "BOM", "travel_date": "2026-12-24"})
    assert len(result["results"]) == 1
    assert result["results"][0]["flight_number"] == "AI202"
