import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

try:
    from hh_parser.web_app import create_app
    
    if __name__ == "__main__":
        print("🚀 Запуск HH Parser...")
        print("📍 URL: http://127.0.0.1:5000")
        print("🛑 Для остановки нажмите Ctrl+C")
        
        app = create_app()
        app.run(debug=True, host='127.0.0.1', port=5000)
        
except ImportError as e:
    print(f"❌ Ошибка импорта: {e}")
    print("💡 Убедитесь, что установлены все зависимости:")
    print("   pip install -r requirements.txt")
    sys.exit(1)
except Exception as e:
    print(f"❌ Ошибка запуска: {e}")
    sys.exit(1)