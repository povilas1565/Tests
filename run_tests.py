import subprocess
import sys
import os

def run_tests(tests, markers=None, headless=True):
    """Запуск тестов с указанными параметрами"""
    cmd = [
        "pytest",
        "-v",
        f"--headless={'true' if headless else 'false'}",
        "--screenshot=only-on-failure",
        "--video=retain-on-failure",
        "--tracing=retain-on-failure"
    ]

    if markers:
        cmd.append(f"-m {markers}")

    cmd.extend(tests)

    print(f"Запускаем команду: {' '.join(cmd)}")
    result = subprocess.run(cmd)
    return result.returncode

if __name__ == "__main__":
    # Создаем директории для артефактов
    os.makedirs("screenshots", exist_ok=True)
    os.makedirs("logs", exist_ok=True)

    print("=" * 60)
    print("Запуск тестов публикаций")
    print("=" * 60)

    # Варианты запуска
    if len(sys.argv) > 1:
        option = sys.argv[1]

        if option == "all":
            # Все тесты
            run_tests(["tests/ui/test_all_publication_scenarios.py"])

        elif option == "smoke":
            # Только smoke-тесты
            run_tests(["tests/ui/test_all_publication_scenarios.py"], "smoke")

        elif option == "positive":
            # Только позитивные тесты
            run_tests(["tests/ui/test_all_publication_scenarios.py"], "positive")

        elif option == "negative":
            # Только негативные тесты
            run_tests(["tests/ui/test_all_publication_scenarios.py"], "negative")

        elif option == "basic":
            # Только базовые тесты
            run_tests(["tests/ui/test_all_publication_scenarios.py::TestPublicationScenarios::test_basic_1_all_fields",
                       "tests/ui/test_all_publication_scenarios.py::TestPublicationScenarios::test_basic_2_required_fields_only"])

        elif option == "single":
            # Один конкретный тест
            if len(sys.argv) > 2:
                test_name = sys.argv[2]
                run_tests([f"tests/ui/test_all_publication_scenarios.py::TestPublicationScenarios::{test_name}"], headless=False)

        elif option == "debug":
            # Запуск в режиме отладки (не headless)
            run_tests(["tests/ui/test_all_publication_scenarios.py"], headless=False)

        else:
            print("Неизвестная опция. Доступные опции:")
            print("  all       - все тесты")
            print("  smoke     - только smoke-тесты")
            print("  positive  - только позитивные тесты")
            print("  negative  - только негативные тесты")
            print("  basic     - только базовые тесты")
            print("  single    - один конкретный тест")
            print("  debug     - запуск в режиме отладки")
    else:
        # По умолчанию запускаем все тесты
        run_tests(["tests/ui/test_all_publication_scenarios.py"])