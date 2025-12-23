
from fastapi import FastAPI, Depends, HTTPException
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session
import string
import random
from datetime import datetime
import models
import database
from pydantic import BaseModel

app = FastAPI(
    title="ShortURL Service",
    description="Сервис для создания коротких ссылок",
    version="1.0.0",
    docs_url="/docs"
)

models.Base.metadata.create_all(bind=database.engine)

# --- Модели ---

# Модель для запроса на сокращение
class URLRequest(BaseModel):
    url: str  # Полная ссылка

# --- Вспомогательные функции ---

def generate_short_id(length: int = 6) -> str:
    """
    Генерирует случайный короткий ID.
    Пример: abc123, xY9zQ2
    """
    characters = string.ascii_letters + string.digits  # A-Z, a-z, 0-9
    return ''.join(random.choice(characters) for _ in range(length))

# --- ЭНДПОИНТЫ ---

# СОЗДАТЬ короткую ссылку
@app.post("/shorten")
def shorten_url(
    request: URLRequest,  # Получаем полный URL
    db: Session = Depends(database.get_db)
):
    """
    Создать короткую ссылку для полного URL.
    
    Пример тела запроса:
    {
        "url": "https://example.com/very-long-url"
    }
    """
    # Генерируем короткий ID
    short_id = generate_short_id()
    

    existing = db.query(models.ShortURL).filter(
        models.ShortURL.short_id == short_id
    ).first()
    
    if existing:
        short_id = generate_short_id()
    
    # Создаём запись в базе
    db_url = models.ShortURL(
        short_id=short_id,
        full_url=request.url
    )
    
    db.add(db_url)
    db.commit()
    db.refresh(db_url)
    
    # Возвращаем результат
    return {
        "short_id": short_id,
        "short_url": f"http://localhost:8001/{short_id}",
        "full_url": request.url,
        "message": "Ссылка создана успешно"
    }

#  ПЕРЕЙТИ по короткой ссылке (редирект)
@app.get("/{short_id}")
def redirect_url(
    short_id: str,  # Короткий ID из URL
    db: Session = Depends(database.get_db)
):
    """
    Перенаправляет на полный URL по короткому ID.
    Пример: /abc123 → переходит на полную ссылку
    """
    url_item = db.query(models.ShortURL).filter(
        models.ShortURL.short_id == short_id
    ).first()
    
    if not url_item:
        raise HTTPException(
            status_code=404, 
            detail=f"Ссылка с ID '{short_id}' не найдена"
        )
    
    url_item.clicks += 1
    db.commit()
    
    return RedirectResponse(url=url_item.full_url)

# ПОЛУЧИТЬ СТАТИСТИКУ по ссылке
@app.get("/stats/{short_id}")
def get_stats(
    short_id: str,
    db: Session = Depends(database.get_db)
):
    """
    Получить статистику по короткой ссылке.
    
    Пример: /stats/abc123
    """
    url_item = db.query(models.ShortURL).filter(
        models.ShortURL.short_id == short_id
    ).first()
    
    if not url_item:
        raise HTTPException(status_code=404, detail="Ссылка не найдена")
    
    return {
        "short_id": url_item.short_id,
        "full_url": url_item.full_url,
        "short_url": f"http://localhost:8001/{url_item.short_id}",
        "created_at": url_item.created_at,
        "clicks": url_item.clicks,
        "last_accessed": datetime.utcnow()
    }

# ПОЛУЧИТЬ ВСЕ ссылки (дополнительно)
@app.get("/")
def get_all_urls(db: Session = Depends(database.get_db)):
    """
    Получить список всех сокращённых ссылок.
    """
    urls = db.query(models.ShortURL).all()
    return urls

#  УДАЛИТЬ ссылку (дополнительно)
@app.delete("/{short_id}")
def delete_url(
    short_id: str,
    db: Session = Depends(database.get_db)
):
    """
    Удалить короткую ссылку.
    """
    url_item = db.query(models.ShortURL).filter(
        models.ShortURL.short_id == short_id
    ).first()
    
    if not url_item:
        raise HTTPException(status_code=404, detail="Ссылка не найдена")
    
    db.delete(url_item)
    db.commit()
    
    return {"message": f"Ссылка с ID '{short_id}' удалена"}