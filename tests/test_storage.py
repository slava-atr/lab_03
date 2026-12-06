import json
import pytest
from datetime import datetime

from transport_catalog.catalog import Catalog
from transport_catalog.models import TransportRoute
from transport_catalog.storage import (
    FORMAT_VERSION,
    save_catalog,
    load_catalog
)
from transport_catalog.exceptions import (
    CorruptedFileError,
    UnsupportedVersionError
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


def make_route_data(**overrides):
    data = {
        "id": "route-001",
        "name": "Moscow Express",
        "category": "passenger",
        "transport_mode": "bus",
        "origin": "Moscow",
        "destination": "Tver",
        "departure_time": "2026-12-06T18:00:00+03:00",
        "arrival_time": "2026-12-06T20:30:00+03:00"
    }
    data.update(overrides)
    return data


# Сохранение

def test_save_catalog(tmp_path):
    catalog = Catalog()
    route = make_route()
    catalog.add(route)

    file_path = tmp_path / "catalog.json"
    save_catalog(catalog, file_path)
    assert file_path.exists()

    with file_path.open("r", encoding="utf-8") as file:
        data = json.load(file)

    assert data["format_version"] == FORMAT_VERSION
    assert len(data["routes"]) == 1
    assert data["routes"][0]["id"] == "route-001"
    assert data["routes"][0]["departure_time"] == (
        "2026-12-06T18:00:00+03:00"
    )


def test_save_empty_catalog(tmp_path):
    catalog = Catalog()
    file_path = tmp_path / "catalog.json"
    save_catalog(catalog, file_path)

    with file_path.open("r", encoding="utf-8") as file:
        data = json.load(file)
    assert data["routes"] == []


def test_save_preserves_unicode(tmp_path):
    catalog = Catalog()
    route = make_route(
        name="Московский экспресс",
        origin="Москва",
        destination="Тверь"
    )
    catalog.add(route)

    file_path = tmp_path / "catalog.json"
    save_catalog(catalog, file_path)
    content = file_path.read_text(encoding="utf-8")

    assert "Московский экспресс" in content
    assert "Москва" in content


# Загрузка

def test_load_catalog(tmp_path):
    file_path = tmp_path / "catalog.json"

    data = {
        "format_version": FORMAT_VERSION,
        "routes": [make_route_data()]
    }

    file_path.write_text(
        json.dumps(data),
        encoding="utf-8"
    )

    catalog = Catalog()
    load_catalog(file_path, catalog)
    assert len(catalog) == 1
    assert catalog.get("route-001").name == "Moscow Express"


def test_json_round_trip(tmp_path):
    original_catalog = Catalog()
    route = make_route()
    original_catalog.add(route)

    file_path = tmp_path / "catalog.json"
    save_catalog(original_catalog, file_path)

    loaded_catalog = Catalog()
    load_catalog(file_path, loaded_catalog)
    loaded_route = loaded_catalog.get("route-001")

    assert loaded_route == route
    assert loaded_route.departure_time.utcoffset() == route.departure_time.utcoffset()
    assert loaded_route.arrival_time.utcoffset() == route.arrival_time.utcoffset()


def test_load_empty_catalog(tmp_path):
    file_path = tmp_path / "catalog.json"

    data = {
        "format_version": FORMAT_VERSION,
        "routes": []
    }

    file_path.write_text(
        json.dumps(data),
        encoding="utf-8"
    )

    catalog = Catalog()
    catalog.add(make_route())
    load_catalog(file_path, catalog)

    assert len(catalog) == 0


# Проверка повреждённых документов

def test_invalid_json(tmp_path):
    file_path = tmp_path / "catalog.json"
    file_path.write_text("{invalid json", encoding="utf-8")

    catalog = Catalog()
    with pytest.raises(CorruptedFileError):
        load_catalog(file_path, catalog)


def test_json_root_is_dictionary(tmp_path):
    file_path = tmp_path / "catalog.json"
    file_path.write_text("[]", encoding="utf-8")

    catalog = Catalog()
    with pytest.raises(CorruptedFileError):
        load_catalog(file_path, catalog)


def test_missing_format_version(tmp_path):
    file_path = tmp_path / "catalog.json"

    data = {
        "routes": []
    }
    file_path.write_text(json.dumps(data), encoding="utf-8")
    with pytest.raises(CorruptedFileError):
        load_catalog(file_path, Catalog())


@pytest.mark.parametrize("version", [
    "1",
    True
])
def test_format_version_is_integer(tmp_path, version):
    file_path = tmp_path / "catalog.json"

    data = {
        "format_version": version,
        "routes": []
    }
    file_path.write_text(json.dumps(data), encoding="utf-8")
    with pytest.raises(CorruptedFileError):
        load_catalog(file_path, Catalog())


def test_unsupported_version(tmp_path):
    file_path = tmp_path / "catalog.json"

    data = {
        "format_version": 999,
        "routes": []
    }

    file_path.write_text(json.dumps(data), encoding="utf-8")
    with pytest.raises(UnsupportedVersionError):
        load_catalog(file_path, Catalog())


@pytest.mark.parametrize("data", [
    {"format_version": FORMAT_VERSION},
    {"format_version": FORMAT_VERSION, "routes": {}}
])
def test_routes_are_list(tmp_path, data):
    file_path = tmp_path / "catalog.json"
    file_path.write_text(json.dumps(data), encoding="utf-8")
    with pytest.raises(CorruptedFileError):
        load_catalog(file_path, Catalog())


def test_route_data_is_dictionary(tmp_path):
    file_path = tmp_path / "catalog.json"

    data = {
        "format_version": FORMAT_VERSION,
        "routes": ["not a route"]
    }
    file_path.write_text(json.dumps(data), encoding="utf-8")
    with pytest.raises(CorruptedFileError):
        load_catalog(file_path, Catalog())


def test_invalid_route_data(tmp_path):
    file_path = tmp_path / "catalog.json"

    data = {
        "format_version": FORMAT_VERSION,
        "routes": [
            make_route_data(category="unknown")
        ]
    }
    file_path.write_text(json.dumps(data), encoding="utf-8")
    with pytest.raises(CorruptedFileError):
        load_catalog(file_path, Catalog())


def test_duplicate_ids_in_file(tmp_path):
    file_path = tmp_path / "catalog.json"

    data = {
        "format_version": FORMAT_VERSION,
        "routes": [
            make_route_data(),
            make_route_data(name="Another Route")
        ]
    }
    file_path.write_text(json.dumps(data), encoding="utf-8")
    with pytest.raises(CorruptedFileError):
        load_catalog(file_path, Catalog())


# Атомарность загрузки

def test_atomic_loading(tmp_path):
    file_path = tmp_path / "catalog.json"

    catalog = Catalog()
    original_route = make_route()
    catalog.add(original_route)

    data = {
        "format_version": FORMAT_VERSION,
        "routes": [
            make_route_data(id="route-101"),
            make_route_data(
                id="route-102",
                category="unknown"
            )
        ]
    }
    file_path.write_text(json.dumps(data), encoding="utf-8")
    with pytest.raises(CorruptedFileError):
        load_catalog(file_path, catalog)

    assert len(catalog) == 1
    assert catalog.get("route-001") is original_route
    assert "route-101" not in catalog
    assert "route-102" not in catalog


def test_missing_file(tmp_path):
    file_path = tmp_path / "missing.json"
    with pytest.raises(FileNotFoundError):
        load_catalog(file_path, Catalog())
