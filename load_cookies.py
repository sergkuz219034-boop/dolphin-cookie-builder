"""
Загрузка cookies в Dolphin Anty Browser

Этот скрипт автоматически загружает cookies из файла cookies.json
в запущенный браузер Dolphin Anty через CDP (Chrome DevTools Protocol).

Использование:
    python load_cookies.py
"""

import json
import time
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

# Настройки
COOKIES_FILE = "collected_cookies.json"
CDP_PORT = 9222


def load_cookies_from_file(filepath: str) -> list[dict]:
    """Загружает cookies из JSON файла."""
    path = Path(filepath)
    if not path.exists():
        print(f"[!] Файл cookies не найден: {filepath}")
        print("    Сначала экспортируйте cookies и сохраните их в этом файле.")
        sys.exit(1)

    with open(filepath, "r", encoding="utf-8") as f:
        cookies = json.load(f)

    print(f"[OK] Загружено {len(cookies)} cookies из {filepath}")
    return cookies


def check_cdp_alive(port: int) -> bool:
    """Проверяет, доступен ли CDP порт."""
    import requests
    try:
        r = requests.get(f"http://localhost:{port}/json/version", timeout=2)
        return r.ok
    except Exception:
        return False


def inject_cookies():
    """Загружает cookies в запущенный браузер Dolphin через CDP."""
    print("[1/3] Проверяю подключение к Dolphin Anty...")

    if not check_cdp_alive(CDP_PORT):
        print(f"[!] Браузер Dolphin не отвечает на порту {CDP_PORT}")
        print("    Убедитесь что:")
        print("    1. Dolphin Anty запущен")
        print("    2. Профиль открыт с флагом --remote-debugging-port=9222")
        print("    3. Или запустите: СОБРАТЬ_ВСЕ_ЛИДЫ.bat (он сам настроит CDP)")
        sys.exit(1)

    print(f"[OK] Браузер доступен на порту {CDP_PORT}")

    print("[2/3] Загружаю cookies...")
    cookies = load_cookies_from_file(COOKIES_FILE)

    print("[3/3] Подключаюсь к браузеру и загружаю cookies...")

    with sync_playwright() as pw:
        try:
            browser = pw.chromium.connect_over_cdp(f"http://localhost:{CDP_PORT}")
        except Exception as e:
            print(f"[!] Не удалось подключиться к браузеру: {e}")
            sys.exit(1)

        # Получаем первый контекст и страницу
        context = browser.contexts[0] if browser.contexts else browser.new_context()
        page = context.pages[0] if context.pages else context.new_page()

        # Загружаем cookies
        context.add_cookies(cookies)

        # Проверяем что cookies загрузились - открываем SuperJob
        print("    Проверяю cookies на superjob.ru...")
        page.goto("https://www.superjob.ru", wait_until="domcontentloaded", timeout=15000)
        time.sleep(2)

        # Проверяем авторизацию
        current_url = page.url
        if "login" in current_url.lower() or "signin" in current_url.lower():
            print("[!] Cookies не работают - вы не авторизованы на SuperJob")
            print("    Попробуйте:")
            print("    1. Зайти вручную в браузер Dolphin")
            print("    2. Авторизоваться на superjob.ru")
            print("    3. Экспортировать свежие cookies")
        else:
            print("[OK] Cookies загружены успешно! Вы авторизованы на SuperJob ✓")

        print("\n[Готово] Cookies загружены в Dolphin Anty браузер")


if __name__ == "__main__":
    inject_cookies()
