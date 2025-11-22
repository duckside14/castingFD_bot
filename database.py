"""
Модели базы данных для бота "Битва Курьеров"
"""

from sqlalchemy import create_engine, Column, Integer, String, Text, DateTime, Boolean
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime
from typing import Optional
import json

Base = declarative_base()

class Application(Base):
    """Модель заявки на участие"""
    
    __tablename__ = 'applications'
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(String, unique=True, index=True, nullable=False)
    username = Column(String, nullable=True)
    full_name = Column(String, nullable=False)
    age = Column(Integer, nullable=False)
    phone = Column(String, nullable=False)
    email = Column(String, nullable=False)
    social_links = Column(Text, nullable=True)
    motivation = Column(Text, nullable=False)
    
    # Метаданные
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    is_processed = Column(Boolean, default=False)
    
    def to_dict(self) -> dict:
        """Преобразует объект в словарь"""
        return {
            'id': self.id,
            'user_id': self.user_id,
            'username': self.username,
            'full_name': self.full_name,
            'age': self.age,
            'phone': self.phone,
            'email': self.email,
            'social_links': self.social_links,
            'motivation': self.motivation,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M:%S'),
            'updated_at': self.updated_at.strftime('%Y-%m-%d %H:%M:%S'),
            'is_processed': self.is_processed
        }
    
    def to_excel_row(self) -> dict:
        """Данные для экспорта в Excel"""
        return {
            'ID': self.id,
            'User ID': self.user_id,
            'Username': self.username or '',
            'ФИО': self.full_name,
            'Возраст': self.age,
            'Телефон': self.phone,
            'Email': self.email,
            'Соцсети': self.social_links or '',
            'Мотивация': self.motivation,
            'Дата подачи': self.created_at.strftime('%d.%m.%Y %H:%M'),
            'Обработан': 'Да' if self.is_processed else 'Нет'
        }
    
    def __repr__(self):
        return f"<Application(id={self.id}, user_id='{self.user_id}', full_name='{self.full_name}')>"

class DatabaseManager:
    """Менеджер базы данных"""
    
    def __init__(self, database_url: str):
        self.engine = create_engine(database_url)
        self.SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=self.engine)
        self.init_database()
    
    def init_database(self):
        """Инициализация базы данных"""
        Base.metadata.create_all(bind=self.engine)
    
    def get_session(self):
        """Получение сессии базы данных"""
        db = self.SessionLocal()
        try:
            yield db
        finally:
            db.close()
    
    def create_application(self, user_data: dict) -> Application:
        """Создание новой заявки"""
        from sqlalchemy.orm import Session
        
        with Session(self.engine) as db:
            # Проверяем, нет ли уже заявки от этого пользователя
            existing = db.query(Application).filter(Application.user_id == user_data['user_id']).first()
            if existing:
                # Обновляем существующую заявку
                for key, value in user_data.items():
                    if hasattr(existing, key) and key not in ['id', 'created_at']:
                        setattr(existing, key, value)
                existing.updated_at = datetime.utcnow()
            else:
                # Создаем новую заявку
                application = Application(**user_data)
                db.add(application)
                existing = application
            
            db.commit()
            db.refresh(existing)
            return existing
    
    def get_all_applications(self, processed: Optional[bool] = None) -> list[Application]:
        """Получение всех заявок"""
        from sqlalchemy.orm import Session
        
        with Session(self.engine) as db:
            query = db.query(Application)
            
            if processed is not None:
                query = query.filter(Application.is_processed == processed)
            
            return query.order_by(Application.created_at.desc()).all()
    
    def get_application_by_id(self, app_id: int) -> Optional[Application]:
        """Получение заявки по ID"""
        from sqlalchemy.orm import Session
        
        with Session(self.engine) as db:
            return db.query(Application).filter(Application.id == app_id).first()
    
    def mark_as_processed(self, app_id: int) -> bool:
        """Отметка заявки как обработанной"""
        from sqlalchemy.orm import Session
        
        with Session(self.engine) as db:
            application = db.query(Application).filter(Application.id == app_id).first()
            if application:
                application.is_processed = True
                application.updated_at = datetime.utcnow()
                db.commit()
                return True
            return False
    
    def get_statistics(self) -> dict:
        """Получение статистики заявок"""
        from sqlalchemy.orm import Session
        
        with Session(self.engine) as db:
            total = db.query(Application).count()
            processed = db.query(Application).filter(Application.is_processed == True).count()
            pending = total - processed
            
            return {
                'total': total,
                'processed': processed,
                'pending': pending,
                'processed_percent': round((processed / total * 100) if total > 0 else 0, 1)
            }