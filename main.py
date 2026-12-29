import requests
from bs4 import BeautifulSoup
import re
import os
import time
import random

# Список URL для Википедии (русский язык)
urls = [
    "https://ru.wikipedia.org/wiki/Джон_Сноу_(Игра_престолов)",
    "https://ru.wikipedia.org/wiki/Дейенерис_Таргариен",
    "https://ru.wikipedia.org/wiki/Тирион_Ланнистер",
    "https://ru.wikipedia.org/wiki/Винтерфелл",
    "https://ru.wikipedia.org/wiki/Железный_трон_(Игра_престолов)",
    "https://ru.wikipedia.org/wiki/Белые_ходоки",
    "https://ru.wikipedia.org/wiki/Старки",
    "https://ru.wikipedia.org/wiki/Ланнистеры",
    "https://ru.wikipedia.org/wiki/Дотракийцы",
    "https://ru.wikipedia.org/wiki/Валирийская_сталь",
]

def load_page(url, max_retries=3):
    """
    Загружает HTML-код страницы.
    Корректно обрабатывает 429 (Too Many Requests) и делает паузы.
    """
    headers = {
        "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
    }

    for attempt in range(max_retries):
        try:
            # Таймаут 30 секунд на соединение
            response = requests.get(url, headers=headers, timeout=30)
            
            if response.status_code == 200:
                return response.text
            
            elif response.status_code == 429:
                # Сервер говорит: "Слишком много запросов"
                retry_after = response.headers.get('Retry-After')
                wait_time = 60  # По умолчанию ждём 60 секунд
                
                if retry_after:
                    try:
                        wait_time = int(retry_after)
                    except ValueError:
                        pass # Если Retry-After в формате даты, оставим 60 сек
                
                print(f"⚠️ Получен статус 429. Сервер просит подождать {wait_time} секунд.")
                print(f"   Попытка {attempt + 1}/{max_retries}. Страница: {url}")
                time.sleep(wait_time)
                continue # Пробуем снова в следующем цикле
            
            else:
                print(f"❌ Статус {response.status_code} для {url}. Пропускаем.")
                return None

        except requests.exceptions.ConnectTimeout:
            print(f"⏳ Таймаут соединения для {url}. Попытка {attempt + 1}/{max_retries}")
        except requests.RequestException as e:
            print(f"💥 Ошибка запроса {url}: {e}")

        # Если ошибка не 429, делаем небольшую паузу перед следующей попыткой
        time.sleep(random.uniform(5, 10))

    print(f"❌ Все попытки для {url} исчерпаны. Страница пропущена.")
    return None

def extract_and_clean_text(html_content):
    """
    Извлекает текст из HTML и очищает его.
    """
    soup = BeautifulSoup(html_content, "html.parser")

    # Удаляем ненужные блоки
    for element in soup(["script", "style", "nav", "footer", "aside", "table", "head"]):
        element.decompose()

    # Получаем текст
    text = soup.get_text(separator="\n")

    # Убираем лишние переносы и пробелы
    lines = [line.strip() for line in text.splitlines()]
    text = "\n".join(line for line in lines if line)

    # Удаляем типичные служебные фразы Википедии
    patterns = [
        r"Категории:",
        r"Ссылки",
        r"Обсуждение",
        r"Навигация",
        r"См\. также",
        r"\[\[Категория:",
        r"\[\[Файл:",
        r"Материал из Википедии",
    ]
    for pattern in patterns:
        text = re.sub(pattern, "", text, flags=re.IGNORECASE)

    # Убираем множественные переносы строк
    text = re.sub(r"\n\s*\n", "\n\n", text)

    return text.strip()

def save_to_file(entity_name, text, base_dir="knowledge_base"):
    """
    Сохраняет текст в файл. Имя файла делает безопасным.
    """
    if not os.path.exists(base_dir):
        os.makedirs(base_dir)

    # Заменяем все спецсимволы (скобки, пробелы) на подчеркивания для имени файла
    # Оставляем только буквы, цифры и подчеркивания
    safe_name = re.sub(r"[^a-zA-Z0-9_-]", "_", entity_name)[:50]
    filename = f"{safe_name}.txt"
    filepath = os.path.join(base_dir, filename)

    with open(filepath, "w", encoding="utf-8") as f:
        f.write(text)

    print(f"✅ Сохранён файл: {filepath}")

def process_all_pages(urls):
    """
    Обрабатывает все URL.
    ВАЖНО: Между запросами стоит большая задержка, чтобы избежать 429.
    """
    for i, url in enumerate(urls):
        print(f"📄 Обрабатываем [{i+1}/{len(urls)}]: {url}")

        html_content = load_page(url)
        
        if not html_content:
            print(f"⚠️ Пропускаем страницу: {url}\n")
            continue

        text = extract_and_clean_text(html_content)

        # Получаем имя сущности из URL
        entity_name = url.split("/")[-1]

        save_to_file(entity_name, text)
        
        # КРИТИЧЕСКИ ВАЖНО: Длинная пауза между запросами к Википедии
        # Это предотвращает ошибку 429.
        wait_time = random.uniform(15, 25)
        print(f"⏳ Пауза {wait_time:.1f} сек перед следующим запросом...\n")
        time.sleep(wait_time)

if __name__ == "__main__":
    print("🚀 Запуск сбора базы знаний...")
    process_all_pages(urls)
    print("🎉 Все страницы обработаны (или пропущены)!")