import pytest
import logging
from playwright.sync_api import Page, BrowserContext
import os
from datetime import datetime

# Настройка логирования
@pytest.fixture(scope="session")
def logger():
    log_dir = "logs"
    if not os.path.exists(log_dir):
        os.makedirs(log_dir)

    log_file = os.path.join(log_dir, f"test_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log")

    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(log_file),
            logging.StreamHandler()
        ]
    )
    return logging.getLogger(__name__)

# Фикстура для создания скриншотов при падении теста
@pytest.fixture(autouse=True)
def take_screenshot_on_failure(page: Page, request):
    yield
    if request.node.rep_call.failed:
        screenshot_dir = "screenshots/failures"
        if not os.path.exists(screenshot_dir):
            os.makedirs(screenshot_dir)

        test_name = request.node.name
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        screenshot_path = os.path.join(screenshot_dir, f"{test_name}_{timestamp}.png")

        page.screenshot(path=screenshot_path, full_page=True)
        print(f"Screenshot saved: {screenshot_path}")

# Фикстура для работы с тестовыми данными
@pytest.fixture
def test_data_factory():
    from pages.data_factory import (
        data_basic_test_1,
        data_basic_test_2,
        data_positive_test_3,
        data_negative_test_4,
        data_negative_test_5
    )

    return {
        "basic_1": data_basic_test_1,
        "basic_2": data_basic_test_2,
        "positive_3": data_positive_test_3,
        "negative_4": data_negative_test_4,
        "negative_5": data_negative_test_5
    }

# Фикстура для автоматического логина
@pytest.fixture
def logged_in_page(page: Page, request):
    """Фикстура возвращает авторизованную страницу"""
    from pages.login_page import LoginPage
    from pages.main_page import MainPage
    from utils.config import LOGIN, PASSWORD

    # Логинимся
    login_page = LoginPage(page)
    login_page.login(LOGIN, PASSWORD)

    # Переходим на главную
    main_page = MainPage(page)

    yield page

@pytest.fixture
def publication_page_fixture(page: Page):
    """Фикстура возвращает подготовленную страницу публикации"""
    from pages.login_page import LoginPage
    from pages.main_page import MainPage
    from pages.publication_page import PublicationPage
    from utils.config import LOGIN, PASSWORD, TEST_CARD_ID, TEST_ARTICLE_TYPE

    # Логинимся
    login_page = LoginPage(page)
    login_page.login(LOGIN, PASSWORD)

    # Переходим к добавлению публикации
    main_page = MainPage(page)
    main_page.go_to_publications()
    main_page.go_to_add_publication()

    # Инициализируем страницу публикации
    publication_page = PublicationPage(page)

    # Выбираем карточку и тип статьи
    publication_page.select_card(TEST_CARD_ID)
    publication_page.select_article_type(TEST_ARTICLE_TYPE)

    return publication_page

@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """Хук для получения результатов тестов"""
    outcome = yield
    rep = outcome.get_result()
    setattr(item, "rep_" + rep.when, rep)