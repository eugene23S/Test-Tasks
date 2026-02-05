# main.py

from parser import LentaParser
import config
import sys


def print_banner():

    print("=" * 60)
    print("ПАРСЕР НОВОСТЕЙ LENTA.RU")
    print("=" * 60)
    print(f"  Источник: {config.BASE_URL}")
    print(f"  Макс. новостей: {config.MAX_ITEMS}")
    print("=" * 60 + "\n")


def get_user_params() -> dict:
    """
    Получение параметров от пользователя через input()

    Returns:
        Словарь с параметрами парсера
    """
    print("Настройки парсера (Enter — оставить по умолчанию):\n")

    pages_input = input(f"  Количество страниц [{config.DEFAULT_PAGES}]: ").strip()
    pages = int(pages_input) if pages_input.isdigit() and int(pages_input) > 0 else config.DEFAULT_PAGES

    items_input = input(f"  Количество новостей [{config.MAX_ITEMS}]: ").strip()
    max_items = int(items_input) if items_input.isdigit() and int(items_input) > 0 else config.MAX_ITEMS

    format_input = input(f"  Формат вывода (csv/json) [{config.DEFAULT_OUTPUT_FORMAT}]: ").strip().lower()
    output_format = format_input if format_input in ['csv', 'json'] else config.DEFAULT_OUTPUT_FORMAT

    delay_input = input(f"  Задержка между запросами (сек) [{config.DEFAULT_DELAY}]: ").strip()
    delay = int(delay_input) if delay_input.isdigit() and int(delay_input) > 0 else config.DEFAULT_DELAY

    params = {
        'pages': pages,
        'output_format': output_format,
        'delay': delay,
        'max_items': max_items
    }

    print(f"\n Параметры:\n"
          f"   Страниц: {params['pages']}\n"
          f"   Новостей: {params['max_items']}\n"
          f"   Формат: {params['output_format']}\n"
          f"   Задержка: {params['delay']} сек\n")

    return params



def print_results(news_data: list):
    """Вывод результатов парсинга в консоли"""
    if not news_data:
        print("\nНет данных для отображения")
        return

    print(f"\nСОБРАННЫЕ НОВОСТИ ({len(news_data)} шт.):")
    print("-" * 60)

    for i, news in enumerate(news_data, 1):
        print(f"\n  {i}. {news['title']}")
        print(f"{news['date']} |  {news['rubric']}")
        print(f"{news['url']}")

    print("\n" + "-" * 60)


def main():
    print_banner()

    params = get_user_params()

    parser = LentaParser(
        pages=params['pages'],
        output_format=params['output_format'],
        delay=params['delay'],
        max_items=params['max_items']
    )

    print("Запуск парсинга\n")
    news_data = parser.scrape()

    print_results(news_data)

    if news_data:
        print("\nСохранение результатов")
        filepath = parser.save_results()

        if filepath:
            print(f"Файл сохранён: {filepath}")
        else:
            print("Ошибка сохранения файла")
    else:
        print("\nНе удалось собрать данные")


if __name__ == "__main__":
    main()