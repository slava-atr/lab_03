import pytest
from datetime import datetime, timedelta
from dataclasses import FrozenInstanceError

from transport_catalog.models import TransportRoute
from transport_catalog.exceptions import InvalidEntityError


def make_route(**overrides):
    data = {
        "id": "route-001",
        "name": "Moscow Express",
        "category": "passenger",
        "transport_mode": "bus",
        "origin": "Moscow",
        "destination": "Tver",
        "departure_time": datetime.fromisoformat(
            "2026-12-06T18:00:00+03:00"
        ),
        "arrival_time": datetime.fromisoformat(
            "2026-12-06T20:30:00+03:00"
        )
    }
    data.update(overrides)
    return TransportRoute(**data)


def test_create_transport_route():
    route = TransportRoute(
        id="ROUTE-001",
        name="Moscow Express",
        category="passenger",
        transport_mode="bus",
        origin="Moscow",
        destination="Tver",
        departure_time=datetime.fromisoformat("2026-12-06T18:00:00+03:00"),
        arrival_time=datetime.fromisoformat("2026-12-06T20:30:00+03:00")
    )

    assert route.id == "route-001"
    assert route.name == "Moscow Express"
    assert route.category == "passenger"
    assert route.transport_mode == "bus"
    assert route.origin == "Moscow"
    assert route.destination == "Tver"
    assert route.duration == timedelta(hours=2, minutes=30)


@pytest.mark.parametrize("field_name", [
    "id",
    "name",
    "category",
    "transport_mode",
    "origin",
    "destination"
])
def test_string_fields_are_not_empty(field_name):
    with pytest.raises(InvalidEntityError):
        make_route(**{field_name: "    "})


@pytest.mark.parametrize("field_name", [
    "id",
    "name",
    "category",
    "transport_mode",
    "origin",
    "destination"
])
def test_string_fields_are_strings(field_name):
    with pytest.raises(InvalidEntityError):
        make_route(**{field_name: 67})


@pytest.mark.parametrize("field_name", [
    "departure_time",
    "arrival_time"
])
def test_datetime_fields_are_datetime(field_name):
    with pytest.raises(InvalidEntityError):
        make_route(**{field_name: "2026-12-06T23:14:37+03:00"})


@pytest.mark.parametrize("field_name", [
    "departure_time",
    "arrival_time"
])
def test_datetime_fields_require_timezone(field_name):
    with pytest.raises(InvalidEntityError):
        make_route(**{field_name: datetime(2026, 12, 6, 18, 0)})


@pytest.mark.parametrize("route_id", [
    "-route001",
    "route-",
    "route--001",
    "route_001",
    "route-001-",
    "маршрут-001"
])
def test_invalid_id_format(route_id):
    with pytest.raises(InvalidEntityError):
        make_route(id=route_id)


def test_invalid_category():
    with pytest.raises(InvalidEntityError):
        make_route(category="business")


def test_invalid_transport_mode():
    with pytest.raises(InvalidEntityError):
        make_route(transport_mode="spaceship")


@pytest.mark.parametrize("arrival_time", [
    datetime.fromisoformat("2026-12-06T17:00:00+03:00"),
    datetime.fromisoformat("2026-12-06T18:00:00+03:00")
])
def test_arrival_time_must_be_later(arrival_time):
    with pytest.raises(InvalidEntityError):
        make_route(arrival_time=arrival_time)


def test_duration_with_different_timezones():
    route = make_route(
        departure_time=datetime.fromisoformat(
            "2026-12-06T18:00:00+03:00"
        ),
        arrival_time=datetime.fromisoformat(
            "2026-12-06T17:00:00+01:00"
        )
    )
    assert route.duration == timedelta(hours=1)


@pytest.mark.parametrize("field_name", [
    "id",
    "name",
    "category",
    "transport_mode",
    "origin",
    "destination",
    "departure_time",
    "arrival_time"
])
def test_route_is_immutable(field_name):
    route = make_route()
    with pytest.raises(FrozenInstanceError):
        setattr(route, field_name, "changed")

