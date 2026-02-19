"""
Исключения для десктопного приложения.
Используем общие исключения из shared/exceptions.py
"""
from shared.exceptions import (
    BookError,
    BookValidationError,
    BookNotFoundError
)

__all__ = ['BookError', 'BookValidationError', 'BookNotFoundError']