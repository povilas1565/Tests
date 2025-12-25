import pytest
import time
from playwright.sync_api import expect
from pages.login_page import LoginPage
from pages.main_page import MainPage
from pages.publication_page import PublicationPage
from utils.config import LOGIN, PASSWORD, PUBLICATIONS_URL, TEST_CARD_ID


class TestPublicationScenarios:
    """Класс с тестами для всех сценариев публикаций"""

    @pytest.fixture(autouse=True)
    def setup(self, page):
        """Настройка перед каждым тестом"""
        self.page = page
        self.login_page = LoginPage(page)
        self.main_page = MainPage(page)

        # Логинимся
        self.login_page.login(LOGIN, PASSWORD)
        yield

        # После теста возвращаемся на страницу публикаций
        self.page.goto(PUBLICATIONS_URL)

    def navigate_to_add_publication(self):
        """Переход к добавлению публикации"""
        self.main_page.go_to_publications()
        self.main_page.go_to_add_publication()

        self.publication_page = PublicationPage(self.page)
        self.publication_page.select_card(TEST_CARD_ID)
        self.publication_page.select_article_type("ARTICLE")

    @pytest.mark.ui
    @pytest.mark.smoke
    @pytest.mark.positive
    def test_basic_1_all_fields(self, test_data_factory):
        """
        Базовый тест №1: все поля заполнены, 3 автора
        У первого автора - 3 аффилиации, у второго - 2, у третьего - 1
        """
        # 1. Переходим к добавлению публикации
        self.navigate_to_add_publication()

        # 2. Получаем тестовые данные
        test_data = test_data_factory["basic_1"]()

        # 3. Заполняем форму
        self.publication_page.fill_form_comprehensive(test_data)

        # 4. Сохраняем
        save_result = self.publication_page.save()

        # 5. Проверяем успешное сохранение
        assert save_result is True, "Публикация не была сохранена"
        expect(self.page).to_have_url(PUBLICATIONS_URL)

        # 6. Проверяем, что публикация появилась в списке
        doi = test_data["basic"]["doi"]
        expect(self.page.locator(f"text={doi}")).to_be_visible(timeout=10000)

        print(f"✓ Базовый тест №1 пройден: создана публикация с DOI {doi}")

    @pytest.mark.ui
    @pytest.mark.smoke
    @pytest.mark.positive
    def test_basic_2_required_fields_only(self, test_data_factory):
        """
        Базовый тест №2: заполнены только обязательные поля, 1 автор, 1 аффилиация
        """
        # 1. Переходим к добавлению публикации
        self.navigate_to_add_publication()

        # 2. Получаем тестовые данные
        test_data = test_data_factory["basic_2"]()

        # 3. Заполняем форму (простой вариант)
        form_data = test_data["basic"].copy()
        if test_data["authors"]:
            form_data.update(test_data["authors"][0])

        self.publication_page.fill_form_simple(form_data)

        # 4. Сохраняем
        save_result = self.publication_page.save()

        # 5. Проверяем успешное сохранение
        assert save_result is True, "Публикация не была сохранена"
        expect(self.page).to_have_url(PUBLICATIONS_URL)

        # 6. Проверяем, что публикация появилась в списке
        doi = test_data["basic"]["doi"]
        expect(self.page.locator(f"text={doi}")).to_be_visible(timeout=10000)

        print(f"✓ Базовый тест №2 пройден: создана публикация с DOI {doi}")

    @pytest.mark.ui
    @pytest.mark.positive
    def test_positive_3_no_optional_fields(self, test_data_factory):
        """
        Позитивный тест №3: на основе базового теста №1
        Без лицензионной информации, без тома, без идентификаторов
        """
        # 1. Переходим к добавлению публикации
        self.navigate_to_add_publication()

        # 2. Получаем тестовые данные
        test_data = test_data_factory["positive_3"]()

        # 3. Проверяем, что определенные поля отсутствуют в данных
        assert "copyright_statement_rus" not in test_data["basic"]
        assert "volume" not in test_data["basic"]
        assert "elocation_id" not in test_data["basic"]

        # 4. Заполняем форму
        self.publication_page.fill_form_comprehensive(test_data)

        # 5. Сохраняем
        save_result = self.publication_page.save()

        # 6. Проверяем успешное сохранение
        assert save_result is True, "Публикация не была сохранена"
        expect(self.page).to_have_url(PUBLICATIONS_URL)

        # 7. Проверяем, что публикация появилась в списке
        doi = test_data["basic"]["doi"]
        expect(self.page.locator(f"text={doi}")).to_be_visible(timeout=10000)

        print(f"✓ Позитивный тест №3 пройден: создана публикация с DOI {doi}")

    @pytest.mark.ui
    @pytest.mark.negative
    def test_negative_4_no_authors(self, test_data_factory):
        """
        Негативный тест №4: базовый тест №2, без авторов
        Ожидаем ошибку валидации
        """
        # 1. Переходим к добавлению публикации
        self.navigate_to_add_publication()

        # 2. Получаем тестовые данные (без авторов)
        test_data = test_data_factory["negative_4"]()

        # 3. Заполняем только основные поля
        self.publication_page.fill_basic_fields(test_data["basic"])

        # 4. Пытаемся сохранить (должна быть ошибка)
        save_result = self.publication_page.save()

        # 5. Проверяем, что сохранение не удалось
        assert save_result is False, "Ожидалась ошибка при сохранении без авторов"

        # 6. Проверяем наличие сообщения об ошибке
        errors = self.publication_page.get_errors()
        assert len(errors) > 0, "Не найдено сообщений об ошибке"

        # 7. Проверяем, что остались на той же странице
        expect(self.page).not_to_have_url(PUBLICATIONS_URL)

        print(f"✓ Негативный тест №4 пройден: получена ожидаемая ошибка: {errors[0] if errors else 'Неизвестная ошибка'}")

    @pytest.mark.ui
    @pytest.mark.negative
    def test_negative_5_invalid_doi(self, test_data_factory):
        """
        Негативный тест №5: базовый тест №1 с неправильной маской DOI
        Ожидаем ошибку валидации DOI
        """
        # 1. Переходим к добавлению публикации
        self.navigate_to_add_publication()

        # 2. Получаем тестовые данные с невалидным DOI
        test_data = test_data_factory["negative_5"]()

        # 3. Проверяем, что DOI невалидный
        doi = test_data["basic"]["doi"]
        assert not doi.startswith("10.") or len(doi.split("/")) != 2

        # 4. Заполняем форму
        self.publication_page.fill_form_comprehensive(test_data)

        # 5. Пытаемся сохранить (должна быть ошибка)
        save_result = self.publication_page.save()

        # 6. Проверяем, что сохранение не удалось
        assert save_result is False, "Ожидалась ошибка при сохранении с невалидным DOI"

        # 7. Проверяем наличие сообщения об ошибке DOI
        has_doi_error = self.publication_page.is_error_displayed("DOI") or \
                        any("doi" in error.lower() for error in self.publication_page.get_errors())

        assert has_doi_error, "Не найдено сообщение об ошибке DOI"

        # 8. Проверяем, что остались на той же странице
        expect(self.page).not_to_have_url(PUBLICATIONS_URL)

        print(f"✓ Негативный тест №5 пройден: получена ошибка валидации DOI")

    @pytest.mark.ui
    @pytest.mark.regression
    def test_all_scenarios_in_sequence(self, test_data_factory):
        """Запуск всех сценариев в последовательности"""
        scenarios = [
            ("basic_1", self._run_basic_1),
            ("basic_2", self._run_basic_2),
            ("positive_3", self._run_positive_3),
        ]

        for scenario_name, test_method in scenarios:
            try:
                # Сбрасываем состояние для каждого теста
                self.page.goto(PUBLICATIONS_URL)
                test_method(test_data_factory)
                print(f"✓ Сценарий {scenario_name} успешно выполнен")
            except Exception as e:
                print(f"✗ Сценарий {scenario_name} упал с ошибкой: {str(e)}")
                # Делаем скриншот при ошибке
                self.page.screenshot(path=f"screenshots/error_{scenario_name}.png", full_page=True)
                raise

    # Вспомогательные методы для последовательного запуска
    def _run_basic_1(self, test_data_factory):
        """Запуск базового теста №1"""
        self.navigate_to_add_publication()
        test_data = test_data_factory["basic_1"]()
        self.publication_page.fill_form_comprehensive(test_data)
        save_result = self.publication_page.save()
        assert save_result is True
        expect(self.page).to_have_url(PUBLICATIONS_URL)

    def _run_basic_2(self, test_data_factory):
        """Запуск базового теста №2"""
        self.navigate_to_add_publication()
        test_data = test_data_factory["basic_2"]()
        form_data = test_data["basic"].copy()
        if test_data["authors"]:
            form_data.update(test_data["authors"][0])
        self.publication_page.fill_form_simple(form_data)
        save_result = self.publication_page.save()
        assert save_result is True
        expect(self.page).to_have_url(PUBLICATIONS_URL)

    def _run_positive_3(self, test_data_factory):
        """Запуск позитивного теста №3"""
        self.navigate_to_add_publication()
        test_data = test_data_factory["positive_3"]()
        self.publication_page.fill_form_comprehensive(test_data)
        save_result = self.publication_page.save()
        assert save_result is True
        expect(self.page).to_have_url(PUBLICATIONS_URL)