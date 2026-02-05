# config.py

"""
Lenta.ru parser
"""

#URL
BASE_URL = "https://lenta.ru/parts/news/"

SELECTORS = {
    'container': 'ul.parts-page__body',
    'item': 'li.parts-page__item',
    'link': 'a.card-full-news',
    'title': 'h3.card-full-news__title',
    'date': 'time.card-full-news__date',
    'rubric': 'span.card-full-news__rubric'
}

# User-Agent
HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
    'Accept-Language': 'ru-RU,ru;q=0.9,en;q=0.8',
    'Connection': 'keep-alive',
    'Upgrade-Insecure-Requests': '1'
}

DEFAULT_PAGES = 3           #количество страниц для парсинга
DEFAULT_OUTPUT_FORMAT = 'csv'  # csv или json
DEFAULT_DELAY = 2           #задержка между запросами сек
DEFAULT_TIMEOUT = 10        #таймаут запроса сек
DEFAULT_RETRIES = 3         #количество ретраев при ошибке
MAX_ITEMS = 15              #макс количество новостей

#dirs
OUTPUT_DIR = 'results'
CSV_FILENAME = 'lenta_news.csv'
JSON_FILENAME = 'lenta_news.json'

#logs
LOG_FORMAT = '%(asctime)s - %(levelname)s - %(message)s'
LOG_LEVEL = 'INFO'  #'DEBUG', 'INFO', 'WARNING', 'ERROR'