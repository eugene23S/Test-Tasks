#!/bin/bash
set -e

echo "Инициализация базы данных..."
python init_db.py

echo "Запуск Flask приложения..."
python app/app.py