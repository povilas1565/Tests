import random
import string
from datetime import datetime, timedelta
from typing import List, Dict, Any

def generate_random_string(length=10, prefix=""):
    """Генерация случайной строки"""
    chars = string.ascii_letters + string.digits
    random_part = ''.join(random.choices(chars, k=length))
    return f"{prefix}{random_part}"

def generate_doi(valid=True):
    """Генерация DOI"""
    if valid:
        return f"10.{random.randint(1000, 9999)}/{generate_random_string(8)}"
    else:
        # Неправильные DOI
        invalid_formats = [
            "invalid-doi",
            "10.invalid",
            "10.1234",
            "abc/def",
            f"{random.randint(100, 999)}.{random.randint(100, 999)}/invalid",
            ""
        ]
        return random.choice(invalid_formats)

def generate_date(days_offset=0):
    """Генерация даты"""
    date = datetime.now() + timedelta(days=days_offset)
    return date.strftime("%Y-%m-%d")

def generate_author(index: int, num_affiliations: int = 1) -> Dict[str, Any]:
    """Генерация данных автора"""
    surnames_ru = ["Иванов", "Петров", "Сидоров", "Кузнецов", "Смирнов"]
    surnames_en = ["Ivanov", "Petrov", "Sidorov", "Kuznetsov", "Smirnov"]
    names_ru = ["Иван", "Петр", "Алексей", "Дмитрий", "Сергей"]
    names_en = ["Ivan", "Peter", "Alexey", "Dmitry", "Sergey"]

    i = index % len(surnames_ru)

    author = {
        "surname_ru": surnames_ru[i],
        "surname_en": surnames_en[i],
        "given_names_ru": names_ru[i],
        "given_names_en": names_en[i],
        "email": f"author{index+1}@example.com",
        "orcid": f"0000-000{random.randint(1,9)}-{random.randint(1000,9999)}-{random.randint(1000,9999)}"
    }

    # Генерируем аффилиации
    affiliations = []
    for aff_index in range(num_affiliations):
        affiliation = f"Организация {index+1}-{aff_index+1}, г. Город {generate_random_string(3)}"
        affiliations.append(affiliation)

    author["affiliations"] = affiliations
    return author

def generate_publication_data(
        num_authors: int = 1,
        include_all_fields: bool = True,
        include_authors: bool = True,
        valid_doi: bool = True
) -> Dict[str, Any]:

    # Основные данные
    basic_data = {
        "artTitle_rus": f"Тестовая публикация {generate_random_string(5)}",
        "artTitle_eng": f"Test Publication {generate_random_string(5)}",
        "doi": generate_doi(valid_doi),
        "datePublication": generate_date(-random.randint(1, 365)),
        "fpage": str(random.randint(1, 10)),
        "lpage": str(random.randint(11, 30))
    }

    # Обязательные поля
    if include_all_fields:
        basic_data.update({
            "abstract_rus": f"Абстракт тестовой публикации. {generate_random_string(20)}",
            "keyword_rus": "тест, автоматизация, публикация",
            "refs_ru": "1. Тестовая ссылка №1\n2. Тестовая ссылка №2\n3. Тестовая ссылка №3",
            "volume": str(random.randint(1, 50)),
            "number": str(random.randint(1, 12)),
            "copyright_year": str(datetime.now().year),
            "copyright_statement_rus": f"© Авторы, {datetime.now().year}",
            "copyright_statement_eng": f"© Authors, {datetime.now().year}",
            "elocation_id": f"E{random.randint(10000, 99999)}",
            "url": f"https://example.com/article/{generate_random_string(10)}",
            "edn": f"EDN{random.randint(10000, 99999)}",
            "dateReceived": generate_date(-random.randint(30, 60)),
            "dateAccepted": generate_date(-random.randint(10, 20))
        })

    # Данные авторов
    authors = []
    if include_authors and num_authors > 0:
        for i in range(num_authors):
            # Для базового теста №1: у первого автора - 3 аффилиации, второго - 2, третьего - 1
            if num_authors == 3:
                num_affiliations = [3, 2, 1][i] if i < 3 else 1
            else:
                num_affiliations = 1

            authors.append(generate_author(i, num_affiliations))

    return {
        "basic": basic_data,
        "authors": authors
    }

# Фабричные функции для конкретных тестовых сценариев
def data_basic_test_1():
    """Данные для базового теста №1: все поля заполнены, 3 автора"""
    return generate_publication_data(
        num_authors=3,
        include_all_fields=True,
        include_authors=True,
        valid_doi=True
    )

def data_basic_test_2():
    """Данные для базового теста №2: только обязательные поля, 1 автор"""
    data = generate_publication_data(
        num_authors=1,
        include_all_fields=False,
        include_authors=True,
        valid_doi=True
    )
    # Убираем все необязательные поля из basic
    optional_fields = [
        "abstract_rus", "keyword_rus", "refs_ru", "volume", "number",
        "copyright_year", "copyright_statement_rus", "copyright_statement_eng",
        "elocation_id", "url", "edn", "dateReceived", "dateAccepted"
    ]
    for field in optional_fields:
        data["basic"].pop(field, None)

    return data

def data_positive_test_3():
    """Данные для позитивного теста №3: без лицензионной информации, тома, идентификаторов"""
    data = generate_publication_data(
        num_authors=3,
        include_all_fields=True,
        include_authors=True,
        valid_doi=True
    )

    # Убираем указанные поля
    fields_to_remove = [
        "copyright_statement_rus", "copyright_statement_eng", "copyright_year",
        "volume", "elocation_id", "url", "edn"
    ]
    for field in fields_to_remove:
        data["basic"].pop(field, None)

    return data

def data_negative_test_4():
    """Данные для негативного теста №4: без авторов"""
    data = generate_publication_data(
        num_authors=0,
        include_all_fields=False,
        include_authors=False,
        valid_doi=True
    )
    return data

def data_negative_test_5():
    """Данные для негативного теста №5: с неправильным DOI"""
    data = generate_publication_data(
        num_authors=3,
        include_all_fields=True,
        include_authors=True,
        valid_doi=False  # Неправильный DOI!
    )
    return data