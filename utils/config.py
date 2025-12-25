import os
from dotenv import load_dotenv

load_dotenv()

# Данные для авторизации
LOGIN = os.getenv("TEST_LOGIN", "autotest")
PASSWORD = os.getenv("TEST_PASSWORD", "autotest7895123")

# URL-адреса
BASE_URL = "https://metafora.rcsi.science"
LOGIN_URL = f"{BASE_URL}/login.php"
PUBLICATIONS_URL = f"{BASE_URL}/publications"
PUBLICATION_EDIT_URL = f"{BASE_URL}/publication_edit.php"

# Тестовые данные
TEST_CARD_ID = "1204"  # ID тестового журнала
TEST_ARTICLE_TYPE = "ARTICLE"

# Таймауты
DEFAULT_TIMEOUT = 10000  # 10 секунд
LONG_TIMEOUT = 30000     # 30 секунд
SHORT_TIMEOUT = 5000     # 5 секунд

# Пути
SCREENSHOTS_DIR = "screenshots"
LOGS_DIR = "logs"