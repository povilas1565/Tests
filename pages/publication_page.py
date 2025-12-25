from playwright.sync_api import Page, expect
import logging
import time

logger = logging.getLogger(__name__)

class PublicationPage:
    def __init__(self, page: Page):
        self.page = page
        # Инициализируем базовые локаторы
        self._init_basic_locators()

    def _init_basic_locators(self):
        """Инициализация базовых локаторов"""
        # Основные поля по data-testid
        self.artTitle_rus = self.page.locator("[data-testid='publication-edit-input-title-rus']")
        self.artTitle_eng = self.page.locator("[data-testid='publication-edit-input-title-eng']")
        self.doi = self.page.locator("[data-testid='publication-edit-input-doi']")
        self.abstract_rus = self.page.locator("[data-testid='publication-edit-input-abstract-rus']")
        self.keyword_rus = self.page.locator("[data-testid='publication-edit-input-keywords-rus']")
        self.datePublication = self.page.locator("[data-testid='publication-edit-input-date-publication']")
        self.fpage = self.page.locator("[data-testid='publication-edit-input-fpage']")
        self.lpage = self.page.locator("[data-testid='publication-edit-input-lpage']")
        self.refs_ru = self.page.locator("[data-testid='publication-edit-input-references-rus']")
        self.save_btn = self.page.locator("[data-testid='publication-edit-btn-submit']")

        # Селекторы для выбора
        self.article_type_select = self.page.locator("select[name='article_type']")
        self.card_select = self.page.locator("select[name='card_id']")

        # Кнопки добавления авторов и аффилиаций
        self.add_author_btn = self.page.locator("button:has-text('Добавить автора')")
        self.add_affiliation_btn = self.page.locator("button:has-text('Добавить аффилиацию')")

        # Оповещения об ошибках
        self.error_messages = self.page.locator(".alert-danger, .text-danger, [data-testid='error-message']")

    def select_card(self, card_value: str):
        """Выбор карточки (журнала)"""
        logger.info(f"Выбираем карточку {card_value}")
        self.card_select.select_option(card_value)
        # Ждем появления полей
        self.page.wait_for_selector("#article_data:not(.d-none)", timeout=10000)
        time.sleep(1)  # Небольшая задержка для стабилизации

    def select_article_type(self, article_type: str):
        """Выбор типа статьи"""
        logger.info(f"Выбираем тип статьи {article_type}")
        self.article_type_select.select_option(article_type)
        time.sleep(0.5)

    def add_author(self, author_data: dict, author_index: int = 0):

        logger.info(f"Добавляем автора #{author_index + 1}")

        # Если это не первый автор, добавляем нового
        if author_index > 0:
            self.add_author_btn.click()
            time.sleep(0.5)

        # Заполняем данные автора
        author_prefix = f"authors[{author_index}]"

        # Фамилия и имя
        self.page.locator(f"[name='{author_prefix}[surname_ru]']").fill(author_data.get("surname_ru", ""))
        self.page.locator(f"[name='{author_prefix}[surname_en]']").fill(author_data.get("surname_en", ""))
        self.page.locator(f"[name='{author_prefix}[given_names_ru]']").fill(author_data.get("given_names_ru", ""))
        self.page.locator(f"[name='{author_prefix}[given_names_en]']").fill(author_data.get("given_names_en", ""))

        # Email и ORCID (опционально)
        if "email" in author_data:
            self.page.locator(f"[name='{author_prefix}[email]']").fill(author_data["email"])
        if "orcid" in author_data:
            self.page.locator(f"[name='{author_prefix}[orcid]']").fill(author_data["orcid"])

    def add_affiliations_for_author(self, author_index: int, affiliations: list):

        logger.info(f"Добавляем {len(affiliations)} аффилиаций для автора #{author_index + 1}")

        author_prefix = f"authors[{author_index}][affiliations]"

        for i, affiliation in enumerate(affiliations):
            # Если это не первая аффилиация, добавляем новую
            if i > 0:
                # Находим кнопку добавления аффилиации для этого автора
                add_btn = self.page.locator(f"[data-author-index='{author_index}'] button:has-text('Добавить аффилиацию')")
                if add_btn.count() > 0:
                    add_btn.click()
                time.sleep(0.3)

            # Заполняем аффилиацию
            if isinstance(affiliation, dict):
                # Если аффилиация в виде словаря
                aff_prefix = f"{author_prefix}[{i}]"
                self.page.locator(f"[name='{aff_prefix}[name_ru]']").fill(affiliation.get("name_ru", ""))
                self.page.locator(f"[name='{aff_prefix}[name_en]']").fill(affiliation.get("name_en", ""))
            else:
                # Если аффилиация в виде строки
                aff_prefix = f"{author_prefix}[{i}]"
                self.page.locator(f"[name='{aff_prefix}[name_ru]']").fill(str(affiliation))

    def fill_basic_fields(self, data: dict):
        """Заполнение основных полей публикации"""
        logger.info("Заполняем основные поля публикации")

        # Основные обязательные поля
        if "artTitle_rus" in data:
            self.artTitle_rus.fill(data["artTitle_rus"])
        if "artTitle_eng" in data:
            self.artTitle_eng.fill(data["artTitle_eng"])
        if "doi" in data:
            self.doi.fill(data["doi"])
        if "abstract_rus" in data:
            self.abstract_rus.fill(data["abstract_rus"])
        if "keyword_rus" in data:
            self.keyword_rus.fill(data["keyword_rus"])
        if "datePublication" in data:
            self.datePublication.fill(data["datePublication"])
        if "fpage" in data:
            self.fpage.fill(data["fpage"])
        if "lpage" in data:
            self.lpage.fill(data["lpage"])
        if "refs_ru" in data:
            self.refs_ru.fill(data["refs_ru"])

        # Дополнительные поля (если есть)
        optional_fields = [
            "volume", "number", "elocation_id", "copyright_statement_rus",
            "copyright_statement_eng", "copyright_year", "dateReceived",
            "dateAccepted", "url", "edn"
        ]

        for field in optional_fields:
            if field in data:
                locator = self.page.locator(f"[name='{field}']")
                if locator.count() > 0:
                    locator.fill(str(data[field]))

    def fill_form_comprehensive(self, data: dict):

        # Заполняем основные поля
        self.fill_basic_fields(data.get("basic", {}))

        # Добавляем авторов
        authors = data.get("authors", [])
        for i, author in enumerate(authors):
            self.add_author(author, i)

            # Добавляем аффилиации для автора
            affiliations = author.get("affiliations", [])
            if affiliations:
                self.add_affiliations_for_author(i, affiliations)

    def fill_form_simple(self, data: dict):
        """Простое заполнение формы (для одного автора)"""
        logger.info("Заполняем форму (простой вариант)")

        # Заполняем основные поля
        self.fill_basic_fields(data)

        # Если есть данные автора, заполняем первого автора
        if "surname_ru" in data or "given_names_ru" in data:
            author_data = {
                "surname_ru": data.get("surname_ru", ""),
                "surname_en": data.get("surname_en", ""),
                "given_names_ru": data.get("given_names_ru", ""),
                "given_names_en": data.get("given_names_en", ""),
                "email": data.get("email", ""),
                "orcid": data.get("orcid", "")
            }
            self.add_author(author_data, 0)

            # Если есть аффилиация
            if "aff_ru" in data:
                self.add_affiliations_for_author(0, [data["aff_ru"]])

    def save(self):
        """Сохранить публикацию"""
        logger.info("Сохраняем публикацию")
        current_url = self.page.url

        self.save_btn.click()

        try:
            self.page.wait_for_url("https://metafora.rcsi.science/publications", timeout=10000)
            logger.info("Публикация успешно сохранена")
            return True
        except:
            # Проверяем, есть ли ошибки на странице
            if self.error_messages.count() > 0:
                error_text = self.error_messages.first.text_content()
                logger.error(f"Ошибка при сохранении: {error_text}")
                return False
            # Если не перешли и нет ошибок, возможно что-то пошло не так
            logger.warning("Не удалось определить результат сохранения")
            return False

    def is_error_displayed(self, error_text: str = None) -> bool:

        if error_text:
            return self.page.locator(f"text={error_text}").count() > 0
        return self.error_messages.count() > 0

    def get_errors(self) -> list:
        """Получить список ошибок"""
        errors = []
        for i in range(self.error_messages.count()):
            errors.append(self.error_messages.nth(i).text_content())
        return errors