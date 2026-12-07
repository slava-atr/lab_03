class CatalogError(Exception):
    """Базовое исключение каталога объектов."""



class InvalidEntityError(CatalogError):
    """Исключение для неверной сущности."""



class DuplicateIdError(CatalogError):
    """Исключение для дубликата ID."""



class ObjectNotFoundError(CatalogError):
    """Исключение для ненайденного объекта."""



class UnsupportedVersionError(CatalogError):
    """Исключение для неподдерживаемой версии формата."""



class CorruptedFileError(CatalogError):
    """Исключение для поврежденного файла."""
