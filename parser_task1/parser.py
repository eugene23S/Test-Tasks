# parser.py
import os
import csv
import json
from datetime import datetime
import requests
from bs4 import BeautifulSoup
import logging
import time
from typing import List, Dict, Optional
import config


class LentaParser:
    """
    Парсер новостей с сайта Lenta.ru
    """

    def __init__(
            self,
            pages: int = config.DEFAULT_PAGES,
            output_format: str = config.DEFAULT_OUTPUT_FORMAT,
            delay: int = config.DEFAULT_DELAY,
            max_items: int = config.MAX_ITEMS
    ):
        """
        Инициализация парсера

        Args:
            pages: Количество страниц для парсинга
            output_format: Формат вывода ('csv' или 'json')
            delay: Задержка между запросами в секундах
            max_items: Максимальное количество новостей
        """
        self.base_url = config.BASE_URL
        self.pages = pages
        self.output_format = output_format.lower()
        self.delay = delay
        self.max_items = max_items

        self.headers = config.HEADERS
        self.selectors = config.SELECTORS
        self.timeout = config.DEFAULT_TIMEOUT
        self.retries = config.DEFAULT_RETRIES

        self.session = requests.Session()
        self.session.headers.update(self.headers)

        self.collected_data: List[Dict] = []

        self._setup_logging()

        self.logger.info(f"Парсер инициализирован: страниц={pages}, формат={output_format}, задержка={delay}с")

    def _setup_logging(self):
        """Настройка логирования"""
        logging.basicConfig(
            level=getattr(logging, config.LOG_LEVEL),
            format=config.LOG_FORMAT
        )
        self.logger = logging.getLogger(__name__)

    def fetch_page(self, url: str, retries: Optional[int] = None) -> Optional[str]:
        """
        Загрузка HTML страницы с retry-логикой и обработкой ошибок

        Args:
            url: URL страницы для загрузки
            retries: Количество попыток (по умолчанию из config)

        Returns:
            HTML контент страницы или None в случае ошибки
        """
        if retries is None:
            retries = self.retries

        for attempt in range(1, retries + 1):
            try:
                self.logger.info(f"Загрузка страницы: {url} (попытка {attempt}/{retries})")

                response = self.session.get(
                    url,
                    timeout=self.timeout,
                    allow_redirects=True
                )

                #статус код
                response.raise_for_status()

                response.encoding = response.apparent_encoding or 'utf-8'

                self.logger.info(f"Страница успешно загружена. Статус: {response.status_code}")

                return response.text

            except requests.exceptions.Timeout:
                self.logger.warning(f"⏱️  Таймаут при загрузке {url} (попытка {attempt}/{retries})")

            except requests.exceptions.HTTPError as e:
                self.logger.error(f"HTTP ошибка {e.response.status_code}: {url}")
                # Если 404 или 403 - пропуск
                if e.response.status_code in [404, 403]:
                    return None

            except requests.exceptions.ConnectionError:
                self.logger.warning(f"Ошибка соединения с {url} (попытка {attempt}/{retries})")

            except requests.exceptions.RequestException as e:
                self.logger.error(f"Ошибка запроса: {e}")

            #увеличение задержки с каждой попыткой
            if attempt < retries:
                wait_time = 2 ** attempt  # 2, 4, 8 секунд
                self.logger.info(f"⏳ Ожидание {wait_time} сек перед следующей попыткой...")
                time.sleep(wait_time)

        self.logger.error(f"❌ Не удалось загрузить страницу после {retries} попыток: {url}")
        return None

    def parse_news_item(self, item) -> Optional[Dict]:
        """
        Парсинг одной новости из HTML элемента

        Args:
            item: BeautifulSoup элемент с новостью

        Returns:
            Словарь с данными новости или None при ошибке
        """
        try:
            #ссылка на новость
            link_tag = item.find('a', class_=self.selectors['link'].split('.')[-1])

            if not link_tag:
                self.logger.warning("Не найдена ссылка в элементе новости")
                return None

            #заголовок
            title_tag = link_tag.find('h3', class_=self.selectors['title'].split('.')[-1])
            title = title_tag.get_text(strip=True) if title_tag else None

            if not title:
                self.logger.warning("Не найден заголовок новости")
                return None

            #ссылка
            url = link_tag.get('href', '')
            if url and not url.startswith('http'):
                url = 'https://lenta.ru' + url

            #дата
            time_tag = link_tag.find('time', class_=self.selectors['date'].split('.')[-1])
            date = time_tag.get_text(strip=True) if time_tag else 'Не указано'

            #рубрика
            rubric_tag = link_tag.find('span', class_=self.selectors['rubric'].split('.')[-1])
            rubric = rubric_tag.get_text(strip=True) if rubric_tag else 'Не указано'

            news_data = {
                'title': title,
                'date': date,
                'rubric': rubric,
                'url': url
            }

            self.logger.debug(f"Извлечена новость: {title[:50]}...")
            return news_data

        except AttributeError as e:
            self.logger.warning(f"Ошибка парсинга элемента: {e}")
            return None
        except Exception as e:
            self.logger.error(f"Неожиданная ошибка при парсинге: {e}")
            return None

    def parse_page(self, html: str) -> List[Dict]:
        """
        Парсинг всех новостей на странице

        Args:
            html: HTML контент страницы

        Returns:
            Список словарей с данными новостей
        """
        news_list = []

        try:
            soup = BeautifulSoup(html, 'html.parser')

            #поиск контейнера новостей
            container = soup.find('ul', class_=self.selectors['container'].split('.')[-1])

            if not container:
                self.logger.warning("⚠️  Не найден контейнер с новостями")
                return news_list

            items = container.find_all('li', class_=self.selectors['item'].split('.')[-1])

            self.logger.info(f"Найдено элементов новостей на странице: {len(items)}")

            #парсинг новостей
            for i, item in enumerate(items, 1):
                news_data = self.parse_news_item(item)

                if news_data:
                    news_list.append(news_data)

                    #проверка лимита новостей
                    if len(self.collected_data) + len(news_list) >= self.max_items:
                        self.logger.info(f"Достигнут лимит в {self.max_items} новостей")
                        break

            self.logger.info(f"Успешно извлечено {len(news_list)} новостей с страницы")

        except Exception as e:
            self.logger.error(f"Ошибка при парсинге страницы: {e}")

        return news_list

    def scrape(self) -> List[Dict]:
        """
        Основной метод сбора данных с нескольких страниц

        Returns:
            Список всех собранных новостей
        """
        self.logger.info("Начало парсинга")
        self.logger.info(f"Параметры: страниц={self.pages}, макс. новостей={self.max_items}")

        self.collected_data = []

        for page_num in range(1, self.pages + 1):

            #первая страница: /parts/news/
            #вторая итд: /parts/news/2/, /parts/news/3/ и т.д.
            if page_num == 1:
                page_url = self.base_url
            else:
                page_url = f"{self.base_url}{page_num}/"

            self.logger.info(f"\n{'=' * 60}")
            self.logger.info(f"Парсинг страницы {page_num}/{self.pages}")
            self.logger.info(f"URL: {page_url}")
            self.logger.info(f"{'=' * 60}")

            html = self.fetch_page(page_url)

            if not html:
                self.logger.warning(f"Пропускаем страницу {page_num} из-за ошибки ")
                continue

            news_list = self.parse_page(html)

            if news_list:
                self.collected_data.extend(news_list)
                self.logger.info(f"Добавлено {len(news_list)} новостей. Всего собрано: {len(self.collected_data)}")
            else:
                self.logger.warning(f"На странице {page_num} нет новостей")

            if len(self.collected_data) >= self.max_items:
                self.logger.info(f"Достигнут лимит в {self.max_items}, остановка.")
                break

            if page_num < self.pages and len(self.collected_data) < self.max_items:
                self.logger.info(f"Ожидание {self.delay} сек перед следующей страницей")
                time.sleep(self.delay)

        self.logger.info(f"\n{'=' * 60}")
        self.logger.info(f"Парсинг завершён")
        self.logger.info(f"Всего обрано новостей: {len(self.collected_data)}")
        self.logger.info(f"{'=' * 60}\n")

        return self.collected_data

    def _create_output_dir(self):
        """Создание директории для результатов"""
        if not os.path.exists(config.OUTPUT_DIR):
            os.makedirs(config.OUTPUT_DIR)
            self.logger.info(f"Создана папка: {config.OUTPUT_DIR}")

    def save_to_csv(self, data: List[Dict], filename: str = None) -> str:
        """
        Сохранение данных в CSV файл

        Args:
            data: Список словарей с данными
            filename: Имя файла (опционально)

        Returns:
            Путь к сохранённому файлу
        """
        if not data:
            self.logger.warning("Нет данных для сохранения")
            return None

        self._create_output_dir()

        if filename is None:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"lenta_news_{timestamp}.csv"

        filepath = os.path.join(config.OUTPUT_DIR, filename)

        try:
            with open(filepath, 'w', encoding='utf-8', newline='') as f:
                fieldnames = ['title', 'date', 'rubric', 'url']
                writer = csv.DictWriter(f, fieldnames=fieldnames)

                writer.writeheader()

                for item in data:
                    writer.writerow(item)

            self.logger.info(f"csv сохранен: {filepath}")
            self.logger.info(f"Записано строк: {len(data)}")
            return filepath

        except Exception as e:
            self.logger.error(f"Ошибка сохранения csv: {e}")
            return None

    def save_to_json(self, data: List[Dict], filename: str = None) -> str:
        """
        Сохранение данных в JSON файл

        Args:
            data: Список словарей с данными
            filename: Имя файла (опционально)

        Returns:
            Путь к сохранённому файлу
        """
        if not data:
            self.logger.warning("Нет данных для сохранения")
            return None

        self._create_output_dir()

        #имя файла + timestamp
        if filename is None:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"lenta_news_{timestamp}.json"

        filepath = os.path.join(config.OUTPUT_DIR, filename)

        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)

            self.logger.info(f"Данные сохранены в json: {filepath}")
            self.logger.info(f"Записано объектов: {len(data)}")
            return filepath

        except Exception as e:
            self.logger.error(f"Ошибка сохранения json: {e}")
            return None

    def save_results(self, data: List[Dict] = None) -> str:
        """
        Сохранение результатов в выбранном формате

        Args:
            data: Данные для сохранения (по умолчанию self.collected_data)

        Returns:
            Путь к сохранённому файлу
        """
        if data is None:
            data = self.collected_data

        if not data:
            self.logger.warning("Нет данных для сохранения")
            return None

        if self.output_format == 'csv':
            return self.save_to_csv(data)
        elif self.output_format == 'json':
            return self.save_to_json(data)
        else:
            self.logger.error(f"Неизвестный формат: {self.output_format}")
            return None


if __name__ == "__main__":
    parser = LentaParser(pages=2, max_items=15, output_format='csv')
    print("Парсер инициализирован!\n")

    print("Парсинг...")
    print("=" * 60)

    news_data = parser.scrape()

    print("\nФИНАЛЬНЫЕ РЕЗУЛЬТАТЫ:")
    print(f"Собрано {len(news_data)} новостей")

    if news_data:
        #save
        print("\nСохранение...")
        filepath = parser.save_results()

        if filepath:
            print(f"Файл сохранён: {filepath}")

            json_path = parser.save_to_json(news_data)
            print(f"JSON файл: {json_path}")