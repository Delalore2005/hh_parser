import configparser as cfg
import os

from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

config = cfg.ConfigParser()
config_path = os.path.join(os.path.dirname(__file__), 'hh_config.ini')
config.read(config_path)
engine = create_engine(config["SQLite"]["path"])
Session = sessionmaker(autocommit=False, autoflush=False, bind=engine)
db_session = Session()
Base = declarative_base()

def init_db():
    """Инициализация базы данных"""
    Base.metadata.create_all(bind=engine)

def shutdown_session(exception=None):
    """Закрытие сессии БД"""
    db_session.close()

def create_db():
    """Пересоздание базы данных"""
    Base.metadata.drop_all(engine)
    # Создание новых таблиц
    Base.metadata.create_all(engine)
    db_session.close()
