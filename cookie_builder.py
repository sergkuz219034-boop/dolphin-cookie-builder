"""
Cookie Builder для Dolphin Anty Browser

Нагуливает cookies на заданных сайтах, чтобы профиль выглядел как реальный пользователь.
Имитирует человеческое поведение: поиск, скроллинг, клики, ожидание.

Использование:
    python cookie_builder.py

Список сайтов читается из sites.txt (по одному URL на строку).
Настройки поведения — в cookies.json.
"""

import json
import time
import random
import sys
from urllib.parse import urlparse
from pathlib import Path
from playwright.sync_api import sync_playwright

# Настройки
SITES_FILE = "sites.txt"
CONFIG_FILE = "cookies.json"
CDP_PORT = 9222


def load_sites(filepath: str) -> list[str]:
    """Загружает список сайтов из файла (по одному URL на строку)."""
    path = Path(filepath)
    if not path.exists():
        print(f"[!] Файл сайтов не найден: {filepath}")
        print(f"    Создайте {filepath} и впишите сайты (по одному на строку)")
        sys.exit(1)

    with open(filepath, "r", encoding="utf-8") as f:
        sites = [line.strip().rstrip(",").strip() for line in f if line.strip() and not line.startswith("#")]

    sites = [s for s in sites if s]  # убираем пустые
    print(f"[OK] Загружено {len(sites)} сайтов из {filepath}")
    return sites


def load_config(filepath: str) -> dict:
    """Загружает конфигурацию поведения из JSON."""
    path = Path(filepath)
    if not path.exists():
        print(f"[!] Конфиг не найден: {filepath} — использую настройки по умолчанию")
        return {
            "settings": {
                "min_time_per_site": 30,
                "max_time_per_site": 120,
                "accept_cookies_popup": True,
                "wait_between_sites": [5, 15],
            }
        }

    with open(filepath, "r", encoding="utf-8") as f:
        return json.load(f)


def get_domain(url: str) -> str:
    """Извлекает домен из URL для фильтрации cookies."""
    parsed = urlparse(url)
    host = parsed.hostname or ""
    parts = host.split(".")
    if len(parts) >= 2:
        return "." + ".".join(parts[-2:])
    return "." + host


def get_actions_for_url(url: str) -> list[str]:
    """Определяет действия на основе домена сайта."""
    url_lower = url.lower()
    
    if "google" in url_lower or "yandex" in url_lower or "mail.ru" in url_lower:
        return ["search", "scroll"]
    elif "superjob" in url_lower or "hh.ru" in url_lower or "rabota" in url_lower:
        return ["browse", "scroll", "click_jobs"]
    elif "avito" in url_lower or "vk" in url_lower:
        return ["browse", "scroll"]
    else:
        return ["scroll"]


def check_cdp_alive(port: int) -> bool:
    """Проверяет, доступен ли CDP порт."""
    import requests
    try:
        r = requests.get(f"http://localhost:{port}/json/version", timeout=2)
        return r.ok
    except Exception:
        return False


def human_scroll(page, max_scrolls=5):
    """Имитирует человеческий скроллинг."""
    scrolls = random.randint(2, max_scrolls)
    for _ in range(scrolls):
        scroll_amount = random.randint(300, 800)
        page.mouse.wheel(0, scroll_amount)
        time.sleep(random.uniform(0.5, 2.0))
        if random.random() < 0.2:
            page.mouse.wheel(0, random.randint(-200, -100))
            time.sleep(random.uniform(0.3, 0.8))


def human_mouse_movement(page):
    """Имитирует движения мыши как у человека."""
    try:
        viewport = page.viewport_size
        if not viewport:
            return
        for _ in range(random.randint(3, 8)):
            x = random.randint(100, viewport['width'] - 100)
            y = random.randint(100, viewport['height'] - 100)
            for step in range(10):
                t = step / 10
                curr_x = x * t + random.uniform(-2, 2)
                curr_y = y * t + random.uniform(-2, 2)
                page.mouse.move(curr_x, curr_y)
                time.sleep(random.uniform(0.02, 0.05))
            time.sleep(random.uniform(0.5, 1.5))
    except Exception:
        pass


def accept_cookies_popup(page):
    """Пытается принять cookies popup."""
    try:
        selectors = [
            "button:has-text('Принять')",
            "button:has-text('Accept')",
            "button:has-text('Согласен')",
            "button:has-text('OK')",
            "button:has-text('Принимаю')",
            "button:has-text('Allow')",
            "[class*='accept']",
            "[class*='cookie-accept']",
            "[id*='accept']",
        ]
        for selector in selectors:
            try:
                btn = page.locator(selector).first
                if btn.is_visible(timeout=1000):
                    btn.click()
                    time.sleep(1)
                    print("      [✓] Принял cookies popup")
                    return True
            except Exception:
                continue
    except Exception:
        pass
    return False


def do_search(page, query=None):
    """Делает поисковый запрос."""
    try:
        search_box = page.locator('textarea[name="q"], input[name="q"], input[name="text"], input[id="text"]').first
        if search_box.is_visible(timeout=2000):
            if not query:
                query = random.choice([
                    "курсы программирования",
                    "работа удаленно",
                    "вакансии it",
                    "разработчик python",
                    "работа на дому",
                ])
            search_box.click()
            time.sleep(random.uniform(0.5, 1.5))
            for char in query:
                search_box.type(char, delay=random.randint(50, 150))
            time.sleep(random.uniform(0.5, 1.0))
            search_box.press("Enter")
            time.sleep(random.uniform(2.0, 4.0))
            print(f"      [✓] Поиск: {query}")
            return True
    except Exception:
        pass
    return False


def browse_jobs(page):
    """Просмотр вакансий на job-сайтах."""
    try:
        job_links = page.locator('a[href*="vacancy"], a[href*="resume"]').all()
        if job_links:
            num_clicks = min(random.randint(1, 3), len(job_links))
            for i in range(num_clicks):
                try:
                    job_links[i].click()
                    time.sleep(random.uniform(3.0, 8.0))
                    human_scroll(page, max_scrolls=3)
                    page.go_back()
                    time.sleep(random.uniform(1.0, 2.0))
                    print(f"      [✓] Открыл вакансию #{i+1}")
                except Exception:
                    continue
    except Exception:
        pass


def visit_site(config: dict, url: str):
    """Посещает сайт и нагуливает cookies."""
    domain = get_domain(url)
    actions = get_actions_for_url(url)

    print(f"\n  → Посещаю: {url}")
    print(f"      Домен: {domain} | Действия: {', '.join(actions)}")

    settings = config.get('settings', {})
    min_time = settings.get('min_time_per_site', 30)
    max_time = settings.get('max_time_per_site', 120)

    try:
        page = context.pages[0] if context.pages else context.new_page()
        page.goto(url, wait_until="domcontentloaded", timeout=20000)
        time.sleep(random.uniform(2.0, 4.0))

        if settings.get('accept_cookies_popup', True):
            accept_cookies_popup(page)

        human_mouse_movement(page)

        if 'search' in actions:
            do_search(page)
            human_scroll(page)

        if 'browse' in actions:
            browse_jobs(page)
            human_scroll(page)

        if 'scroll' in actions and 'search' not in actions and 'browse' not in actions:
            human_scroll(page)

        if 'click_jobs' in actions:
            browse_jobs(page)

        wait_time = random.uniform(min_time, max_time)
        print(f"      ⏱ Остаюсь на сайте {wait_time:.1f} сек...")
        time.sleep(wait_time)

        human_scroll(page, max_scrolls=2)

        cookies = context.cookies()
        site_cookies = [c for c in cookies if domain in c.get('domain', '')]
        print(f"      [✓] Нагулено {len(site_cookies)} cookies для {domain}")

    except Exception as e:
        print(f"      [!] Ошибка на сайте: {e}")


def build_cookies():
    """Основная функция - нагуливает cookies на всех сайтах."""
    print("[1/4] Загружаю список сайтов...")
    sites = load_sites(SITES_FILE)

    print("[2/4] Загружаю настройки поведения...")
    config = load_config(CONFIG_FILE)

    print("[3/4] Подключаюсь к Dolphin Anty...")

    if not check_cdp_alive(CDP_PORT):
        print(f"[!] Браузер Dolphin не отвечает на порту {CDP_PORT}")
        print("    Запустите профиль Dolphin Anty с remote-debugging-port=9222")
        sys.exit(1)

    print(f"[OK] Браузер доступен на порту {CDP_PORT}")

    print("[4/4] Нагуливаю cookies...")

    with sync_playwright() as pw:
        global context
        browser = pw.chromium.connect_over_cdp(f"http://localhost:{CDP_PORT}")
        context = browser.contexts[0] if browser.contexts else browser.new_context()

        for i, url in enumerate(sites, 1):
            print(f"\n[{i}/{len(sites)}] Сайт: {url}")
            visit_site(config, url)

            if i < len(sites):
                wait = random.uniform(*config['settings'].get('wait_between_sites', [5, 15]))
                print(f"      → Жду {wait:.1f} сек перед следующим сайтом...")
                time.sleep(wait)

        # Итог
        print("\n" + "="*50)
        print("Итог: нагуленные cookies")
        print("="*50)

        all_cookies = context.cookies()

        cookies_file = Path("collected_cookies.json")
        with open(cookies_file, "w", encoding="utf-8") as f:
            json.dump(all_cookies, f, indent=2, ensure_ascii=False)

        print(f"\n[OK] Всего нагулено {len(all_cookies)} cookies")
        print(f"[OK] Сохранено в: {cookies_file.absolute()}")

        # Статистика по доменам
        domains = {}
        for cookie in all_cookies:
            domain = cookie.get('domain', 'unknown')
            if domain not in domains:
                domains[domain] = 0
            domains[domain] += 1

        print("\nСтатистика по доменам:")
        for domain, count in sorted(domains.items(), key=lambda x: x[1], reverse=True):
            print(f"  {domain}: {count} cookies")

        print("\n[Готово] Cookies нагулены и сохранены!")


if __name__ == "__main__":
    build_cookies()
