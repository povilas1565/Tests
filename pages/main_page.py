from playwright.sync_api import Page, expect
from utils.config import PUBLICATIONS_URL
import logging

logger = logging.getLogger(__name__)


class MainPage:
    def __init__(self, page: Page):
        self.page = page

    def go_to_publications(self):
        """Переход в раздел 'Публикации'"""
        logger.info("Переход в раздел 'Публикации'")

        # Ищем ссылку на публикации
        publication_selectors = [
            "a:has-text('Публикации')",
            "a:has-text('Publications')",
            "nav a:has-text('Публикации')",
            "[href*='publications']",
            "li:has-text('Публикации') a"
        ]

        for selector in publication_selectors:
            publications_link = self.page.locator(selector)
            if publications_link.count() > 0:
                publications_link.click()
                self.page.wait_for_load_state("networkidle")

                # Проверяем, что перешли на нужную страницу
                expect(self.page).to_have_url(PUBLICATIONS_URL)
                logger.info("Успешный переход в раздел публикаций")
                return

        raise Exception("Не найдена ссылка на раздел 'Публикации'")

    def go_to_add_publication(self):
        """Нажатие на 'Добавить публикацию'"""
        logger.info("Нажатие на 'Добавить публикацию'")

        # Ищем кнопку добавления публикации
        add_selectors = [
            "a:has-text('Добавить публикацию')",
            "a:has-text('Add publication')",
            "button:has-text('Добавить публикацию')",
            "[href*='publication_edit.php']",
            "a.btn-primary:has-text('Добавить')"
        ]

        for selector in add_selectors:
            add_button = self.page.locator(selector)
            if add_button.count() > 0:
                add_button.click()
                self.page.wait_for_load_state("networkidle")

                # Проверяем, что перешли на страницу редактирования
                expect(self.page).to_have_url("https://metafora.rcsi.science/publication_edit.php")
                logger.info("Успешный переход к добавлению публикации")
                return

        raise Exception("Не найдена кнопка 'Добавить публикацию'")

    def is_logged_in(self):
        """Проверка, что пользователь авторизован"""
        try:
            # Проверяем наличие элементов, которые видны только после входа
            user_elements = [
                ":has-text('Выход')",
                ":has-text('Logout')",
                "[href*='logout']",
                ".user-menu",
                ".profile-link"
            ]

            for selector in user_elements:
                if self.page.locator(selector).count() > 0:
                    return True
            return False
        except:
            return False
