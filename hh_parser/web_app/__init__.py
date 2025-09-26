from flask import Flask
import configparser as cfg
import os

def create_app():
    app = Flask(__name__)
    
    # Загрузка конфигурации
    config = cfg.ConfigParser()
    config_path = os.path.join(os.path.dirname(__file__), 'hh_config.ini')
    config.read(config_path)
    
    # Настройка безопасности
    app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY') or config.get('App', 'secret_key', fallback='dev-key-change-in-production')
    app.config['DEBUG'] = config.getboolean('App', 'debug', fallback=False)
    
    from .flask_parser.flask_parser import parser_blueprint
    app.register_blueprint(parser_blueprint)
    from .authorization.auth import auth_blueprint
    app.register_blueprint(auth_blueprint)
    
    # Настройка базы данных
    from .database import init_db, shutdown_session
    
    # Инициализация БД
    with app.app_context():
        init_db()
    
    # Регистрация teardown функции
    app.teardown_appcontext(shutdown_session)

    return app
