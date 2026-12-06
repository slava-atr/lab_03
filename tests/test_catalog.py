
import pytest
from datetime import datetime

from transport_catalog.catalog import Catalog
from transport_catalog.models import TransportRoute
from transport_catalog.exceptions import (
    DuplicateIdError,
    ObjectNotFoundError,
    InvalidEntityError
)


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

# Добавление и получение

def test_add_and_get_route():
    catalog = Catalog()
    route = make_route()
    catalog.add(route)
    assert catalog.get("route-001") is route


def test_add_duplicate_id():
    catalog = Catalog()
    catalog.add(make_route())
    with pytest.raises(DuplicateIdError):
        catalog.add(make_route(name="Another Route"))
    assert len(catalog) == 1


def test_add_invalid_item():
    catalog = Catalog()
    with pytest.raises(InvalidEntityError):
        catalog.add("not a route")


def test_get_nonexistent_route():
    catalog = Catalog()
    with pytest.raises(ObjectNotFoundError):
        catalog.get("route-999")


def test_get_normalizes_id():
    catalog = Catalog()
    route = make_route()
    catalog.add(route)
    assert catalog.get(" ROUTE-001 ") is route

# Удаление

def test_remove_route():
    catalog = Catalog()
    route = make_route()
    catalog.add(route)
    catalog.remove("route-001")

    assert len(catalog) == 0
    assert "route-001" not in catalog


def test_remove_nonexistent_route():
    catalog = Catalog()
    with pytest.raises(ObjectNotFoundError):
        catalog.remove("route-999")

# Поиск

def test_find_by_category():
    catalog = Catalog()

    route1 = make_route(id="route-001")
    route2 = make_route(id="route-002", category="cargo")
    route3 = make_route(id="route-003", category="passenger")

    catalog.add(route1)
    catalog.add(route2)
    catalog.add(route3)

    assert catalog.find_by_category(" PASSENGER ") == [route1, route3]


def test_find_by_name():
    catalog = Catalog()

    route1 = make_route(name="Moscow Express")
    route2 = make_route(id="route-002", name="Night Moscow Bus")
    route3 = make_route(id="route-003", name="Tver Express")

    catalog.add(route1)
    catalog.add(route2)
    catalog.add(route3)

    assert catalog.find_by_name("MOSCOW") == [route1, route2]


def test_search_returns_empty_list():
    catalog = Catalog()
    catalog.add(make_route())
    assert catalog.find_by_category("cargo") == []
    assert catalog.find_by_name("Airport") == []


# Магические методы

def test_catalog_length():
    catalog = Catalog()
    assert len(catalog) == 0

    catalog.add(make_route())
    catalog.add(make_route(id="route-002"))
    assert len(catalog) == 2

    catalog.remove("route-001")
    assert len(catalog) == 1


def test_contains_route():
    catalog = Catalog()
    catalog.add(make_route())
    assert "route-001" in catalog
    assert " ROUTE-001 " in catalog
    assert "route-999" not in catalog


def test_iteration_preserves_insertion_order():
    catalog = Catalog()

    route1 = make_route(id="route-001")
    route2 = make_route(id="route-002")
    route3 = make_route(id="route-003")

    catalog.add(route1)
    catalog.add(route2)
    catalog.add(route3)

    assert list(catalog) == [route1, route2, route3]


def test_iteration_order_after_remove_and_add():
    catalog = Catalog()

    route1 = make_route(id="route-001")
    route2 = make_route(id="route-002")
    route3 = make_route(id="route-003")
    route4 = make_route(id="route-002", name="New Route")

    catalog.add(route1)
    catalog.add(route2)
    catalog.add(route3)

    catalog.remove("route-002")
    catalog.add(route4)

    assert list(catalog) == [route1, route3, route4]


# Независимость результатов поиска

def test_category_search_returns_independent_list():
    catalog = Catalog()
    catalog.add(make_route())
    result = catalog.find_by_category("passenger")
    result.clear()
    assert len(catalog) == 1


def test_name_search_returns_independent_list():
    catalog = Catalog()
    catalog.add(make_route())
    result = catalog.find_by_name("Moscow")
    result.clear()
    assert len(catalog) == 1
