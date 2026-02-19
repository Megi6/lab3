"""
Модели для десктопного приложения.
Используем общие модели из shared/database.py
"""
from shared.database import Book
from shared.exceptions import BookError, BookValidationError, BookNotFoundError

# Переэкспортируем для обратной совместимости
__all__ = ['Book', 'BookError', 'BookValidationError', 'BookNotFoundError']