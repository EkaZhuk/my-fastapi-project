
from sqlalchemy import Column, Integer, String, DateTime
from sqlalchemy.ext.declarative import declarative_base
from datetime import datetime

Base = declarative_base()

class ShortURL(Base):
    __tablename__ = "shorturls"  
    
    
    id = Column(Integer, primary_key=True, index=True)      
    short_id = Column(String, unique=True, index=True)      
    full_url = Column(String, nullable=False)               
    created_at = Column(DateTime, default=datetime.utcnow)  
    clicks = Column(Integer, default=0)                     