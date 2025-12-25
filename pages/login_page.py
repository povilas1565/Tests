from playwright.sync_api import Page, expect
from utils.config import LOGIN_URL
import logging

logger = logging.getLogger(__name__)


class LoginPage:
    def __init__(self, page: Page):
        self.page = page

    def login(self, username: str, password: str):
        """Выполнение входа в систему"""
        logger.info(f"Логин с пользователем: {username}")

        # Если на странице есть модальные окна - закрываем их
        self.close_splash_windows()

        # Находим поля для ввода и кнопку входа
        username_input = self.page.locator("input[name='username'], input[name='email'], input[type='text']")
        password_input = self.page.locator("input[name='password'], input[type='password']")
        login_button = self.page.locator("button[type='submit'], input[type='submit']")

        # Заполняем форму
        username_input.fill(username)
        password_input.fill(password)
        login_button.click()

        # Ждем перехода на главную страницу или успешного входа
        self.page.wait_for_load_state("networkidle")
        logger.info("Успешный вход в систему")

    def close_splash_windows(self):
        """Закрытие всплывающих окон"""
        try:
            # Ищем кнопки закрытия модальных окон
            close_selectors = [
                "button.close",
                ".modal-close",
                "[data-dismiss='modal']",
                ".btn-close",
                "button:has-text('Закрыть')",
                "button:has-text('Close')"
            ]

            for selector in close_selectors:
                close_btn = self.page.locator(selector)
                if close_btn.count() > 0:
                    close_btn.click()
                    logger.info(f"Закрыто всплывающее окно с селектором: {selector}")
                    break
        except Exception as e:
            logger.debug(f"Не удалось закрыть всплывающее окно: {e}")
