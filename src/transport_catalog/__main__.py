import re
from datetime import datetime
from pathlib import Path

from .catalog import Catalog
from .constants import ALLOWED_CATEGORIES, ALLOWED_TRANSPORT_MODES, ROUTE_ID_PATTERN
from .exceptions import CatalogError
from .models import TransportRoute
from .storage import load_catalog, save_catalog

FILE_PATH = Path("catalog.json")


def select_option(title: str, options: tuple[str]) -> str:
    """Запрашивать номер, пока пользователь не выберет один из вариантов."""
    values = options
    print(f"\n{title}")
    for number, value in enumerate(values, start=1):
        print(f"{number}. {value}")

    while True:
        choice = input("Выберите номер: ").strip()

        if not choice.isdigit():
            print("Введите целое число")
            continue

        index = int(choice)
        if 1 <= index <= len(values):
            return values[index - 1]
        print(f"Введите число от 1 до {len(values)}")


def read_datetime(prompt: str) -> datetime:
    """Запрашивать дату и время с часовым смещением до успешного разбора."""
    while True:
        value = input(f"{prompt} (ДД.ММ.ГГГГ ЧЧ:ММ ±HH:MM): ").strip()

        try:
            return datetime.strptime(value, "%d.%m.%Y %H:%M %z")
        except ValueError:
            print("Неверный формат. Пример: 07.12.2026 20:21 +03:00")


def _format_datetime(value: datetime) -> str:
    result = value.strftime("%d.%m.%Y %H:%M %z")
    return f"{result[:-2]}:{result[-2:]}"


def read_route_id(catalog: Catalog) -> str:
    """Запрашивать ID, пока он не пройдёт проверку на формат и уникальность."""
    while True:
        route_id = input("ID: ").strip().lower()

        if not re.fullmatch(ROUTE_ID_PATTERN, route_id):
            print("Некорректный ID. Пример: route001 или route-001")
            continue
        if route_id in catalog:
            print(f"Маршрут с ID '{route_id}' уже существует")
            continue

        return route_id


def add_route(catalog: Catalog) -> None:
    """Запросить поля транспортного маршрута и добавить его в каталог."""
    try:
        print("\n=== ДОБАВИТЬ ТРАНСПОРТНЫЙ МАРШРУТ ===")

        route_id = read_route_id(catalog)
        name = input("Название: ")
        category = select_option("Допустимые категории:", ALLOWED_CATEGORIES)
        transport_mode = select_option("Виды транспорта:", ALLOWED_TRANSPORT_MODES)
        origin = input("Откуда: ")
        destination = input("Куда: ")
        departure_time = read_datetime("Время отправления")
        arrival_time = read_datetime("Время прибытия")

        route = TransportRoute(
            id=route_id,
            name=name,
            category=category,
            transport_mode=transport_mode,
            origin=origin,
            destination=destination,
            departure_time=departure_time,
            arrival_time=arrival_time,
        )
        catalog.add(route)

    except (CatalogError, ValueError) as error:
        print(f"Ошибка: {error}")
    else:
        print("Транспортный маршрут добавлен в каталог")


def _print_routes(routes: list[TransportRoute]) -> None:
    if not routes:
        print("Маршруты не найдены")
        return

    for number, route in enumerate(routes, start=1):
        print(f"\n=== МАРШРУТ №{number} ===")
        print(f"ID: {route.id}")
        print(f"Название: {route.name}")
        print(f"Категория: {route.category}")
        print(f"Вид транспорта: {route.transport_mode}")
        print(f"Откуда: {route.origin}")
        print(f"Куда: {route.destination}")
        print(f"Отправление: {_format_datetime(route.departure_time)}")
        print(f"Прибытие: {_format_datetime(route.arrival_time)}")
        print(f"Длительность: {route.duration}")


def show_routes(catalog: Catalog) -> None:
    print("\n=== ВСЕ МАРШРУТЫ ===")
    if len(catalog) == 0:
        print("Каталог пуст")
        return
    _print_routes(list(catalog))


def find_route(catalog: Catalog) -> None:
    print("\n=== ПОИСК ПО ID ===")
    route_id = input("Введите ID маршрута: ")
    try:
        route = catalog.get(route_id)
    except CatalogError as error:
        print(f"Ошибка: {error}")
    else:
        _print_routes([route])


def search_by_name(catalog: Catalog) -> None:
    print("\n=== ПОИСК ПО НАЗВАНИЮ ===")
    query = input("Введите название или его часть: ")
    routes = catalog.find_by_name(query)
    _print_routes(routes)


def search_by_category(catalog: Catalog) -> None:
    print("\n=== ПОИСК ПО КАТЕГОРИИ ===")
    category = select_option("Выберите категорию:", ALLOWED_CATEGORIES)
    routes = catalog.find_by_category(category)
    _print_routes(routes)


def remove_route(catalog: Catalog) -> None:
    print("\n=== УДАЛИТЬ МАРШРУТ ===")
    route_id = input("Введите ID маршрута: ")
    try:
        catalog.remove(route_id)
    except CatalogError as error:
        print(f"Ошибка: {error}")
    else:
        print(f"Маршрут '{route_id}' успешно удалён")


def save_data(catalog: Catalog) -> None:
    try:
        save_catalog(catalog, FILE_PATH)
    except OSError as error:
        print(f"Ошибка сохранения файла: {error}")
    else:
        print(f"Каталог сохранён в файл '{FILE_PATH}'")


def load_data(catalog: Catalog) -> None:
    """Загрузить каталог из файла catalog.json, предупредив о замене текущего каталога."""
    print("\n=== ЗАГРУЗКА КАТАЛОГА ===")

    if len(catalog) > 0:
        confirmation = (
            input("Текущий каталог будет заменён. Продолжить? (да/нет): ")
            .strip()
            .lower()
        )

        if confirmation not in ("да", "д", "yes", "y"):
            print("Загрузка отменена")
            return

    try:
        load_catalog(FILE_PATH, catalog)
    except (CatalogError, OSError) as error:
        print(f"Ошибка загрузки: {error}")
    else:
        print(f"Каталог успешно загружен. Маршрутов: {len(catalog)}")


def main() -> None:
    """Запустить интерактивное меню с пустым каталогом."""
    catalog = Catalog()

    actions = {
        "1": lambda: add_route(catalog),
        "2": lambda: show_routes(catalog),
        "3": lambda: find_route(catalog),
        "4": lambda: search_by_name(catalog),
        "5": lambda: search_by_category(catalog),
        "6": lambda: remove_route(catalog),
        "7": lambda: save_data(catalog),
        "8": lambda: load_data(catalog),
    }

    while True:
        print("\n========== TRANSPORT CATALOG ==========")
        print("1. Добавить маршрут")
        print("2. Показать все маршруты")
        print("3. Найти маршрут по ID")
        print("4. Поиск по названию")
        print("5. Поиск по категории")
        print("6. Удалить маршрут")
        print("7. Сохранить каталог")
        print("8. Загрузить каталог")
        print("0. Выход")

        choice = input("\nВыберите действие: ").strip()

        if choice == "0":
            print("Завершение программы")
            break
        action = actions.get(choice)
        if action is None:
            print("Неизвестная команда. Попробуйте ещё раз")
            continue

        action()


if __name__ == "__main__":
    main()
