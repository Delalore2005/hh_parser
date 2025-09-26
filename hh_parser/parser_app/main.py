import configparser as cfg
import time
import sys
from .process_request import read_requests, process_request
from .database import db_session


def main():
    # Читаем конфигурационные параметры
    config = cfg.ConfigParser()
    import os
    config_path = os.path.join(os.path.dirname(__file__), "../web_app/hh_config.ini")
    config.read(config_path)
    sqlite_db = config["SQLite"]["path"]
    file_folder = config["Json"]["path"]

    i_cycle = 0
    while True:
        # Читаем записи со статусом 0 из БД
        rows = read_requests(db_session)
        if rows:
            # Если записи найдены, то начинаем обработку
            for row_request in rows:
                print(
                    f"\nОбработка запроса: {row_request.region} {row_request.text_request} начата.")
                process_request(db_session, file_folder, row_request)
                print(
                    f"Обработка запроса: {row_request.region} {row_request.text_request} завершена.")

        else:
            ## Переходим в режим ожидания
            time.sleep(5)
            sys.stdout.write("\r")
            sys.stdout.write(f"Новых запросов не найдено. Цикл {i_cycle}")
        i_cycle += 1
