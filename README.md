Установка:
# 1. Установите зависимости
pip install -r requirements.txt

# 2. Установите браузеры Playwright
playwright install

# 3. Создайте файл .env с данными для авторизации
echo "TEST_LOGIN=ваш_логин" > .env
echo "TEST_PASSWORD=ваш_пароль" >> .env
Запуск тестов:

# Все тесты
python run_tests.py all

# Только smoke-тесты
python run_tests.py smoke

# Только позитивные тесты
python run_tests.py positive

# Только негативные тесты
python run_tests.py negative

# Только базовые тесты
python run_tests.py basic

# Конкретный тест
python run_tests.py single test_basic_1_all_fields

# Режим отладки (с видимым браузером)
python run_tests.py debug

# Запуск через pytest напрямую
pytest tests/ui/test_all_publication_scenarios.py -v
pytest tests/ui/test_all_publication_scenarios.py -m smoke
pytest tests/ui/test_all_publication_scenarios.py -m negative