import re
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta

from .constants import ALLOWED_CATEGORIES, ALLOWED_TRANSPORT_MODES, ROUTE_ID_PATTERN
from .exceptions import InvalidEntityError


@dataclass(frozen=True)
class TransportRoute:
    """Неизменяемый маршрут с пунктами и временем отправления и прибытия."""

    id: str
    name: str
    category: str
    transport_mode: str
    origin: str
    destination: str
    departure_time: datetime
    arrival_time: datetime

    def __post_init__(self) -> None:
        """Нормализовать строки и проверить поля маршрута при создании."""
        str_fields = {
            "id": self.id,
            "name": self.name,
            "category": self.category,
            "transport_mode": self.transport_mode,
            "origin": self.origin,
            "destination": self.destination,
        }
        # Валидация и нормализация строковых полей
        for field_name, value in str_fields.items():
            if not isinstance(value, str):
                raise InvalidEntityError(
                    f"Поле '{field_name}' должно быть в строковом формате"
                )
            if not value.strip():
                raise InvalidEntityError(f"Поле '{field_name}' не может быть пустым")
            object.__setattr__(self, field_name, value.strip())

        object.__setattr__(self, "id", self.id.lower())
        object.__setattr__(self, "category", self.category.lower())
        object.__setattr__(self, "transport_mode", self.transport_mode.lower())

        datetime_fields = {
            "departure_time": self.departure_time,
            "arrival_time": self.arrival_time,
        }
        # Валидация полей datetime
        for field_name, value in datetime_fields.items():
            if not isinstance(value, datetime):
                raise InvalidEntityError(
                    f"Поле '{field_name}' должно быть в формате \
                                         datetime с часовым смещением"
                )
            if value.utcoffset() is None:
                raise InvalidEntityError(
                    f"Поле '{field_name}' должно быть в формате \
                                         datetime с часовым смещением"
                )

        if not re.fullmatch(ROUTE_ID_PATTERN, self.id):
            raise InvalidEntityError("ID маршрута не соответствует формату")

        if self.category not in ALLOWED_CATEGORIES:
            raise InvalidEntityError(
                f"Недопустимая категория маршрута: '{self.category}'"
            )

        if self.transport_mode not in ALLOWED_TRANSPORT_MODES:
            raise InvalidEntityError(
                f"Недопустимый вид транспорта: '{self.transport_mode}'"
            )

        departure_utc = self.departure_time.astimezone(UTC)
        arrival_utc = self.arrival_time.astimezone(UTC)
        if arrival_utc <= departure_utc:
            raise InvalidEntityError(
                f"Время прибытия должно быть строго позже времени отправления.\n\
                                     Время отправления в UTC: {departure_utc}\n\
                                     Время прибытия в UTC: {arrival_utc}"
            )

    @property
    def duration(self) -> timedelta:
        """Вернуть время в пути с учётом часовых смещений."""
        departure_utc = self.departure_time.astimezone(UTC)
        arrival_utc = self.arrival_time.astimezone(UTC)
        return arrival_utc - departure_utc
