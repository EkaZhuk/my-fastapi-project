
from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
import models
import database

app = FastAPI(
    title="ToDo Service",  
    description="Микросервис для управления задачами", 
    version="1.0.0",
    docs_url="/docs"  
)

models.Base.metadata.create_all(bind=database.engine)

# --- Модели для запросов/ответов (Pydantic) ---

# Модель для СОЗДАНИЯ задачи
class TodoCreate(BaseModel):
    title: str                    # Заголовок (обязательно)
    description: str = None       # Описание (необязательно)

# Модель для ОБНОВЛЕНИЯ задачи
class TodoUpdate(BaseModel):
    title: str = None            # Можно обновить заголовок
    description: str = None      # Можно обновить описание
    completed: bool = None       # Можно изменить статус

# --- ЭНДПОИНТЫ (маршруты API) ---

#  СОЗДАТЬ задачу
@app.post("/items", response_model=dict)
def create_item(
    item: TodoCreate,  # Получаем данные из тела запроса
    db: Session = Depends(database.get_db)  # Получаем доступ к базе
):
    """
    Создать новую задачу.
    
    Пример тела запроса:
    {
        "title": "Купить молоко",
        "description": "2 литра"
    }
    """
    
    db_item = models.TodoItem(
        title=item.title,
        description=item.description
    )
    
    
    db.add(db_item)
    db.commit()
    db.refresh(db_item)  # Обновляем объект, чтобы получить ID
    

    return {
        "id": db_item.id,
        "title": db_item.title,
        "description": db_item.description,
        "completed": db_item.completed,
        "message": "Задача создана успешно"
    }

#  ПОЛУЧИТЬ ВСЕ задачи
@app.get("/items")
def get_items(db: Session = Depends(database.get_db)):
    """
    Получить список всех задач.
    """
    items = db.query(models.TodoItem).all()
    return items

#  ПОЛУЧИТЬ ОДНУ задачу по ID
@app.get("/items/{item_id}")
def get_item(
    item_id: int,  # ID задачи из URL
    db: Session = Depends(database.get_db)
):
    """
    Получить задачу по ID.
    Пример: /items/1
    """
    item = db.query(models.TodoItem).filter(models.TodoItem.id == item_id).first()
    
    if not item:
        raise HTTPException(
            status_code=404, 
            detail=f"Задача с ID {item_id} не найдена"
        )
    
    return item

# ОБНОВИТЬ задачу
@app.put("/items/{item_id}")
def update_item(
    item_id: int,
    item: TodoUpdate,  # Новые данные
    db: Session = Depends(database.get_db)
):
    """
    Обновить задачу по ID.
    Можно обновить заголовок, описание или статус.
    """
    # Ищем задачу в базе
    db_item = db.query(models.TodoItem).filter(models.TodoItem.id == item_id).first()
    
    if not db_item:
        raise HTTPException(status_code=404, detail="Задача не найдена")
    
    update_data = item.dict(exclude_unset=True) 
    
    for key, value in update_data.items():
        setattr(db_item, key, value)  
    
    db.commit()
    db.refresh(db_item)
    
    return {
        "message": "Задача обновлена",
        "item": db_item
    }

# УДАЛИТЬ задачу
@app.delete("/items/{item_id}")
def delete_item(
    item_id: int,
    db: Session = Depends(database.get_db)
):
    """
    Удалить задачу по ID.
    """
    db_item = db.query(models.TodoItem).filter(models.TodoItem.id == item_id).first()
    
    if not db_item:
        raise HTTPException(status_code=404, detail="Задача не найдена")
    
    db.delete(db_item)
    db.commit()
    
    return {"message": f"Задача с ID {item_id} удалена"}

# ПОМЕТИТЬ задачу как ВЫПОЛНЕННУЮ
@app.patch("/items/{item_id}/complete")
def complete_item(
    item_id: int,
    db: Session = Depends(database.get_db)
):
    """
    Отметить задачу как выполненную.
    """
    db_item = db.query(models.TodoItem).filter(models.TodoItem.id == item_id).first()
    
    if not db_item:
        raise HTTPException(status_code=404, detail="Задача не найдена")
    
    db_item.completed = True
    db.commit()
    db.refresh(db_item)
    
    return {"message": "Задача отмечена как выполненная", "item": db_item}