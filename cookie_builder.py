"""
Cookie Builder для Dolphin Anty Browser

Нагуливает cookies на заданных сайтах, чтобы профиль выглядел как реальный пользователь.
Имитирует человеческое поведение: поиск, скроллинг, клики, ожидание.

Использование:
    python cookie_builder.py
    
Настройки в cookies.json - список сайтов и поведение.
"""

import json
import time
import random
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

# Настройки
CONFIG_FILE = "cookies.json"
CDP_PORT = 9222


def load_config(filepath: str) -> dict:
    """Загружает конфигурацию из JSON."""
    path = Path(filepath)
    if not path.exists():
        print(f"[!] Конфиг не найден: {filepath}")
        sys.exit(1)

    with open(filepath, "r", encoding="utf-8") as f:
        config = json.load(f)

    print(f"[OK] Загружен конфиг: {len(config['sites'])} сайтов")
    return config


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
        
        # Иногда скроллим обратно вверх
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
            
            # Плавное движение с микро-вибрацией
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
        # Google
        search_box = page.locator('textarea[name="q"], input[name="q"]').first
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
            
            # Печатаем как человек - с задержками
            for char in query:
                search_box.type(char, delay=random.randint(50, 150))
            
            time.sleep(random.uniform(0.5, 1.0))
            search_box.press("Enter")
            time.sleep(random.uniform(2.0, 4.0))
            print(f"      [✓] Поиск: {query}")
            return True
    except Exception:
        pass
    
    try:
        # Yandex
        search_box = page.locator('input[name="text"], input[id="text"]').first
        if search_box.is_visible(timeout=2000):
            if not query:
                query = random.choice([
                    "вакансии разработчик",
                    "работа python москва",
                    "удаленная работа it",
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
        # Кликаем по первым 2-3 вакансиям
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


def visit_site(config: dict, site: dict):
    """Посещает сайт и нагуливает cookies."""
    url = site['url']
    actions = site.get('actions', ['scroll'])
    
    print(f"\n  → Посещаю: {url}")
    
    settings = config.get('settings', {})
    min_time = settings.get('min_time_per_site', 30)
    max_time = settings.get('max_time_per_site', 180)
    
    try:
        page = context.pages[0] if context.pages else context.new_page()
        page.goto(url, wait_until="domcontentloaded", timeout=20000)
        time.sleep(random.uniform(2.0, 4.0))
        
        # Принимаем cookies popup
        if settings.get('accept_cookies_popup', True):
            accept_cookies_popup(page)
        
        # Движения мыши
        human_mouse_movement(page)
        
        # Действия по сайту
        if 'search' in actions:
            do_search(page)
            human_scroll(page)
        
        if 'browse' in actions or 'browse_jobs' in actions:
            browse_jobs(page)
            human_scroll(page)
        
        if 'scroll' in actions:
            human_scroll(page)
        
        if 'click_jobs' in actions:
            browse_jobs(page)
        
        # Ждём на сайте случайное время
        wait_time = random.uniform(min_time, max_time)
        print(f"      ⏱ Остаюсь на сайте {wait_time:.1f} сек...")
        time.sleep(wait_time)
        
        # Ещё скроллим перед уходом
        human_scroll(page, max_scrolls=2)
        
        # Получаем cookies
        cookies = context.cookies()
        site_cookies = [c for c in cookies if site['domain'] in c.get('domain', '')]
        print(f"      [✓] Нагулено {len(site_cookies)} cookies для {site['domain']}")
        
    except Exception as e:
        print(f"      [!] Ошибка на сайте: {e}")


def build_cookies():
    """Основная функция - нагуливает cookies на всех сайтах."""
    print("[1/4] Загружаю конфигурацию...")
    config = load_config(CONFIG_FILE)
    
    print("[2/4] Подключаюсь к Dolphin Anty...")
    
    if not check_cdp_alive(CDP_PORT):
        print(f"[!] Браузер Dolphin не отвечает на порту {CDP_PORT}")
        print("    Запустите профиль Dolphin Anty с remote-debugging-port=9222")
        sys.exit(1)
    
    print(f"[OK] Браузер доступен на порту {CDP_PORT}")
    
    print("[3/4] Нагуливаю cookies...")
    
    with sync_playwright() as pw:
        global context
        browser = pw.chromium.connect_over_cdp(f"http://localhost:{CDP_PORT}")
        context = browser.contexts[0] if browser.contexts else browser.new_context()
        
        sites = config['sites']
        
        for i, site in enumerate(sites, 1):
            print(f"\n[{i}/{len(sites)}] Сайт: {site['url']}")
            visit_site(config, site)
            
            # Ждём между сайтами
            if i < len(sites):
                wait = random.uniform(*config['settings'].get('wait_between_sites', [5, 15]))
                print(f"      → Жду {wait:.1f} сек перед следующим сайтом...")
                time.sleep(wait)
        
        # Показываем все нагуленные cookies
        print("\n[4/4] Итог: нагуленные cookies")
        all_cookies = context.cookies()
        
        # Сохраняем в файл
        cookies_file = Path("collected_cookies.json")
        with open(cookies_file, "w", encoding="utf-8") as f:
            json.dump(all_cookies, f, indent=2, ensure_ascii=False)
        
        print(f"[OK] Всего нагулено {len(all_cookies)} cookies")
        print(f"[OK] Сохранено в: {cookies_file.absolute()}")
        
        # Показываем статистику по доменам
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
