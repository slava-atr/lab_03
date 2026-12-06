class CatalogError(Exception):
    """Базовое исключение каталога объектов."""
    pass


class InvalidEntityError(CatalogError):
    """Исключение для неверной сущности."""
    pass


class DuplicateIdError(CatalogError):
    """Исключение для дубликата ID."""
    pass


class ObjectNotFoundError(CatalogError):
    """Исключение для ненайденного объекта."""
    pass


class UnsupportedVersionError(CatalogError):
    """Исключение для неподдерживаемой версии формата."""
    pass


class CorruptedFileError(CatalogError):
    """Исключение для поврежденного файла."""
    pass
