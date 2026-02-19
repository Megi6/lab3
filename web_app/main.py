"""
Главный файл FastAPI приложения для книжного клуба.
"""
from fastapi import FastAPI, Request, Depends, Form, HTTPException
from fastapi.responses import HTMLResponse, RedirectResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from typing import List, Optional
import os

# Импортируем из shared
from shared.database import BookClubManager, Book
from shared.exceptions import BookValidationError, BookNotFoundError

# Создаем экземпляр приложения
app = FastAPI(
    title="Book Club Manager API",
    description="Веб-приложение для управления книжным клубом",
    version="1.0.0",
    docs_url="/docs",  # Включить Swagger UI
    redoc_url="/redoc"  # Включить ReDoc
)

# Настраиваем статические файлы и шаблоны
app.mount("/static", StaticFiles(directory="web_app/static"), name="static")
templates = Jinja2Templates(directory="web_app/templates")


# Зависимость для получения менеджера БД
def get_db_manager():
    """Зависимость для получения менеджера БД."""
    return BookClubManager()


# Главная страница
@app.get("/", response_class=HTMLResponse)
async def read_root(request: Request, manager: BookClubManager = Depends(get_db_manager)):
    """Главная страница с книгами."""
    books = manager.get_all_books()
    stats = manager.get_statistics()

    return templates.TemplateResponse(
        "index.html",
        {
            "request": request,
            "books": [book.to_dict() for book in books],
            "stats": stats,
            "total_books": stats["total_books"]
        }
    )


# Страница добавления книги
@app.get("/books/add", response_class=HTMLResponse)
async def add_book_page(request: Request):
    """Страница добавления новой книги."""
    return templates.TemplateResponse(
        "add_book.html",
        {"request": request}
    )


# API endpoint для получения всех книг (JSON)
@app.get("/api/books", response_class=JSONResponse)
async def get_books_api(manager: BookClubManager = Depends(get_db_manager)):
    """API для получения всех книг в формате JSON."""
    books = manager.get_all_books()
    return {"books": [book.to_dict() for book in books]}


# API endpoint для получения книги по ID
@app.get("/api/books/{book_id}", response_class=JSONResponse)
async def get_book_api(book_id: int, manager: BookClubManager = Depends(get_db_manager)):
    """API для получения книги по ID."""
    try:
        book = manager.get_book_by_id(book_id)
        if not book:
            raise HTTPException(status_code=404, detail="Книга не найдена")
        return {"book": book.to_dict()}
    except BookNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))


# API endpoint для добавления книги
@app.post("/api/books")
async def create_book_api(
        title: str = Form(...),
        author: str = Form(...),
        year: int = Form(...),
        genre: str = Form("Роман"),
        status: str = Form("В наличии"),
        reader: Optional[str] = Form(None),
        rating: Optional[float] = Form(None),
        manager: BookClubManager = Depends(get_db_manager)
):
    """API для добавления новой книги."""
    try:
        book = Book(
            title=title,
            author=author,
            year=year,
            genre=genre,
            status=status,
            reader=reader,
            rating=rating
        )

        added_book = manager.add_book(book)
        return RedirectResponse(url="/", status_code=303)
    except BookValidationError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ошибка сервера: {str(e)}")


# API endpoint для обновления книги
@app.put("/api/books/{book_id}")
async def update_book_api(
        book_id: int,
        title: Optional[str] = Form(None),
        author: Optional[str] = Form(None),
        year: Optional[int] = Form(None),
        genre: Optional[str] = Form(None),
        status: Optional[str] = Form(None),
        reader: Optional[str] = Form(None),
        rating: Optional[float] = Form(None),
        manager: BookClubManager = Depends(get_db_manager)
):
    """API для обновления книги."""
    try:
        updates = {}
        if title is not None:
            updates["title"] = title
        if author is not None:
            updates["author"] = author
        if year is not None:
            updates["year"] = year
        if genre is not None:
            updates["genre"] = genre
        if status is not None:
            updates["status"] = status
        if reader is not None:
            updates["reader"] = reader
        if rating is not None:
            updates["rating"] = rating

        if not updates:
            raise HTTPException(status_code=400, detail="Нет данных для обновления")

        updated_book = manager.update_book(book_id, updates)
        return {"message": "Книга обновлена", "book": updated_book.to_dict()}
    except BookNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except BookValidationError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ошибка сервера: {str(e)}")


# API endpoint для удаления книги
@app.delete("/api/books/{book_id}")
async def delete_book_api(book_id: int, manager: BookClubManager = Depends(get_db_manager)):
    """API для удаления книги."""
    try:
        success = manager.delete_book(book_id)
        if success:
            return {"message": "Книга удалена"}
        else:
            raise HTTPException(status_code=404, detail="Книга не найдена")
    except BookNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ошибка сервера: {str(e)}")


# API endpoint для поиска книг
@app.get("/api/books/search/{query}")
async def search_books_api(query: str, manager: BookClubManager = Depends(get_db_manager)):
    """API для поиска книг."""
    try:
        books = manager.search_books(title=query, author=query)
        return {"books": [book.to_dict() for book in books]}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ошибка поиска: {str(e)}")


# API endpoint для получения статистики
@app.get("/api/stats")
async def get_stats_api(manager: BookClubManager = Depends(get_db_manager)):
    """API для получения статистики."""
    try:
        stats = manager.get_statistics()
        return {"statistics": stats}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ошибка получения статистики: {str(e)}")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)