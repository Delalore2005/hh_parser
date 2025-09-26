import sys
import os


sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

try:
    from hh_parser.parser_app.main import main
    
    if __name__ == "__main__":
        print("🤖 Запуск парсера HH.ru...")
        print("📍 Парсер будет обрабатывать запросы из базы данных")
        print("🛑 Для остановки нажмите Ctrl+C")
        
        main()
        
except ImportError as e:
    print(f"❌ Ошибка импорта: {e}")
    print("💡 Убедитесь, что все модули доступны")
    sys.exit(1)
except Exception as e:
    print(f"❌ Ошибка запуска парсера: {e}")
    sys.exit(1)