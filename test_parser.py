import sys
import os
import configparser as cfg

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_single_request():
    try:
        from hh_parser.parser_app.process_request import read_requests, process_request
        from hh_parser.parser_app.database import db_session
        
        print("🤖 Поиск запросов для обработки...")
        
        config = cfg.ConfigParser()
        config_path = os.path.join(os.path.dirname(__file__), "hh_parser/web_app/hh_config.ini")
        config.read(config_path)
        file_folder = config["Json"]["path"]
        
        
        rows = read_requests(db_session)
        
        if rows:
            print(f"📋 Найдено запросов: {len(rows)}")
            row_request = rows[0]
            print(f"📝 Обрабатываем запрос:")
            print(f"   - ID: {row_request.id}")
            print(f"   - Пользователь: {row_request.user_id}")
            print(f"   - Регион: {row_request.region}")
            print(f"   - Запрос: {row_request.text_request}")
            print(f"   - Статус: {row_request.status}")
            
            print("\n🚀 Начинаем обработку...")
            
            try:
                process_request(db_session, file_folder, row_request)
                print("✅ Запрос успешно обработан!")
                
                db_session.refresh(row_request)
                print(f"📊 Новый статус: {row_request.status}")
                if row_request.file_name:
                    print(f"📁 Результат сохранен в: {row_request.file_name}")
                    print(f"📈 Найдено вакансий: {row_request.vacancy_number}")
                
            except Exception as e:
                print(f"❌ Ошибка при обработке запроса: {e}")
                import traceback
                traceback.print_exc()
        else:
            print("📝 Нет запросов для обработки")
            
    except Exception as e:
        print(f"❌ Ошибка: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    print("🧪 Тестовая обработка запроса HH Parser")
    print("=" * 50)
    test_single_request()
    print("=" * 50)
    print("✨ Тестирование завершено!")