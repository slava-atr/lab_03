from collections.abc import Iterator

from .exceptions import DuplicateIdError, InvalidEntityError, ObjectNotFoundError
from .models import TransportRoute


class Catalog:
    """Каталог транспортных маршрутов.

    Порядок итерации соответствует порядку добавления объектов в каталог.
    """

    def __init__(self) -> None:
        self._items: dict[str, TransportRoute] = {}

    def add(self, item: TransportRoute) -> None:
        """Добавить маршрут или отклонить неверный тип объекта/дубликат ID."""
        if not isinstance(item, TransportRoute):
            raise InvalidEntityError(
                f"В каталог можно добавлять только объекты TransportRoute "
                f"Тип объекта: {type(item).__name__}"
            )
        if item.id in self._items:
            raise DuplicateIdError(f"Маршрут с ID '{item.id}' уже существует")

        self._items[item.id] = item

    def get(self, item_id: str) -> TransportRoute:
        """Вернуть маршрут по нормализованному ID или вызвать ObjectNotFoundError."""
        item_id = item_id.strip().lower()

        if item_id not in self._items:
            raise ObjectNotFoundError(f"Маршрут с ID '{item_id}' не найден")
        return self._items[item_id]

    def remove(self, item_id: str) -> None:
        """Удалить маршрут по нормализованному ID или вызвать ObjectNotFoundError."""
        item_id = item_id.strip().lower()

        if item_id not in self._items:
            raise ObjectNotFoundError(f"Маршрут с ID '{item_id}' не найден")
        del self._items[item_id]

    def find_by_category(self, category: str) -> list[TransportRoute]:
        """Вернуть новый список маршрутов указанной категории без учёта регистра."""
        category = category.strip().lower()
        return [item for item in self._items.values() if item.category == category]

    def find_by_name(self, query: str) -> list[TransportRoute]:
        """Найти подстроку без учёта регистра. Пустой запрос даёт пустой список."""
        query = query.strip().lower()
        if not query:
            return []
        return [item for item in self._items.values() if query in item.name.lower()]

    def __len__(self) -> int:
        return len(self._items)

    def __iter__(self) -> Iterator[TransportRoute]:
        return iter(self._items.values())

    def __contains__(self, item_id: str) -> bool:
        item_id = item_id.strip().lower()
        return item_id in self._items

    def _replace_with(self, other: Catalog) -> None:
        """Заменить содержимое каталога копией словаря другого каталога."""
        self._items = other._items.copy()
