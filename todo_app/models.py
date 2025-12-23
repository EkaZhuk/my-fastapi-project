

from sqlalchemy import Column, Integer, String, Boolean, Text
from sqlalchemy.ext.declarative import declarative_base

# Базовый класс для всех моделей
Base = declarative_base()

# Модель "Задача"
class TodoItem(Base):
    __tablename__ = "todos"  
    
    
    id = Column(Integer, primary_key=True, index=True)  
    title = Column(String, nullable=False)              
    description = Column(Text, nullable=True)           
    completed = Column(Boolean, default=False)          