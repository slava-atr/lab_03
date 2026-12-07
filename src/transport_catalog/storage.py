import json
from datetime import datetime
from pathlib import Path

from .catalog import Catalog
from .exceptions import CatalogError, CorruptedFileError, UnsupportedVersionError
from .models import TransportRoute

FORMAT_VERSION = 1


def _route_to_dict(route: TransportRoute) -> dict[str, object]:
    return {
        "id": route.id,
        "name": route.name,
        "category": route.category,
        "transport_mode": route.transport_mode,
        "origin": route.origin,
        "destination": route.destination,
        "departure_time": route.departure_time.isoformat(),
        "arrival_time": route.arrival_time.isoformat(),
    }


def _route_from_dict(data: dict) -> TransportRoute:
    return TransportRoute(
        id=data["id"],
        name=data["name"],
        category=data["category"],
        transport_mode=data["transport_mode"],
        origin=data["origin"],
        destination=data["destination"],
        departure_time=datetime.fromisoformat(data["departure_time"]),
        arrival_time=datetime.fromisoformat(data["arrival_time"]),
    )


def save_catalog(catalog: Catalog, file_path: str | Path) -> None:
    """Записать версионированный JSON, сохранив порядок маршрутов и смещения времени."""
    data = {
        "format_version": FORMAT_VERSION,
        "routes": [_route_to_dict(route) for route in catalog],
    }
    with Path(file_path).open("w", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent=4)


def load_catalog(file_path: str | Path, catalog: Catalog) -> None:
    """Заменить содержимое каталога после проверки версии файла и всех маршрутов."""
    try:
        with Path(file_path).open("r", encoding="utf-8") as file:
            data = json.load(file)
    except (json.JSONDecodeError, UnicodeDecodeError) as error:
        raise CorruptedFileError("Файл содержит некорректный JSON") from error

    if not isinstance(data, dict):
        raise CorruptedFileError("Корень JSON должен быть словарем")

    if "format_version" not in data:
        raise CorruptedFileError("Отсутствует поле format_version")

    if type(data["format_version"]) is not int:
        raise CorruptedFileError("format_version должен быть целым числом")

    if data["format_version"] != FORMAT_VERSION:
        raise UnsupportedVersionError(
            f"Неподдерживаемая версия формата: {data['format_version']}"
        )

    if "routes" not in data or not isinstance(data["routes"], list):
        raise CorruptedFileError("Поле routes должно содержать список маршрутов")

    temporary_catalog = Catalog()
    for route_data in data["routes"]:
        if not isinstance(route_data, dict):
            raise CorruptedFileError("Данные маршрута должны быть объектом JSON")

        try:
            route = _route_from_dict(route_data)
            temporary_catalog.add(route)
        except (CatalogError, KeyError, TypeError, ValueError) as error:
            raise CorruptedFileError(
                f"Некорректные данные маршрута: {error}"
            ) from error

    catalog._replace_with(temporary_catalog)
