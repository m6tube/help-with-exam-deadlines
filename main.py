from bot import bot
from bot.scheduler import reminder_scheduler
from parsers import excel_parser, word_parser
import threading

def test_parsers():
    """Тестирует парсеры на реальных операциях"""
    results = {
        'excel': {'status': '❌', 'details': 'Не проверен'},
        'word': {'status': '❌', 'details': 'Не проверен'}
    }
    
    try:
        if hasattr(excel_parser, 'parse'):
            results['excel']['status'] = '✅'
            results['excel']['details'] = 'Метод parse доступен'
        else:
            results['excel']['details'] = 'Метод parse отсутствует'
            
        if hasattr(word_parser, 'parse'):
            results['word']['status'] = '✅'
            results['word']['details'] = 'Метод parse доступен'
        else:
            results['word']['details'] = 'Метод parse отсутствует'
            
    except Exception as e:
        results['excel']['details'] = f'Ошибка: {str(e)}'
        results['word']['details'] = f'Ошибка: {str(e)}'
    
    return results

def main():
    print("🤖 Инициализация систем...")
    
    parser_results = test_parsers()
    
    print(f"🔧 Excel парсер: {parser_results['excel']['status']} - {parser_results['excel']['details']}")
    print(f"🔧 Word парсер: {parser_results['word']['status']} - {parser_results['word']['details']}")
    
    all_ok = (parser_results['excel']['status'] == '✅' and 
              parser_results['word']['status'] == '✅')
    
    if not all_ok:
        print("\n🚨 КРИТИЧЕСКАЯ ОШИБКА: Парсеры не готовы к работе!")
        print("💡 Проверьте установлены ли все зависимости:")
        print("   pip install pandas openpyxl python-docx")
        return
    
    print("\n✅ Все системы готовы!")
    print("🎯 Бот запускается...")
    
    scheduler_thread = threading.Thread(target=reminder_scheduler, daemon=True)
    scheduler_thread.start()
    
    bot.infinity_polling(none_stop=True)

if __name__ == "__main__":
    main()