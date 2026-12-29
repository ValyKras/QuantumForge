import os
import re
import json

# 1. Словарь замен: "Оригинал" → "Новое имя"
replacements = {
    "Джон": "Аркон",
    "Сноу": "Вейл",
    "Дейнерис": "Лира",
    "Таргариен": "Ксандра",
    "Тирион": "Торн",
    "Ланнистер": "Краг",
    "Джон Сноу": "Аркон Вейл",
    "Дейнерис Таргариен": "Лира Ксандра",
    "Тирион Ланнистер": "Торн Краг",
    "Винтерфелл": "Крепость Стального Ветра",
    "Винтерфелла" :"Крепость Стального Ветра",
    "Железный трон": "Трон Вечной Стали",
    "белые ходоки": "ледяные стражи",
    "дотракийцы": "степные всадники",
    "валирийская сталь": "кристаллический сплав",
    "Дом Старков": "Клан Вейлов",
    "Старк":"Вейл",
    "Ланнистер" : "Краг",
    "Дом Ланнистеров": "Клан Крагов",
    "Ланнистеров" : "Крагов",
    "Арья Старк" : "Мана Вейл",
    "Арья": "Мана",
    "Бран" : "Томи",
    "Брана": "Томи",
    "Брандон Старк" : "Томи Вейл",
    "Чёрный замок" : "мрачный дом",
    "Серсея Ланнистер" : "Белобрысая Краг",
    "Серсея": "Белобрысая",
    "Серсею": "Белобрысую",
    "Дракон" : "крылатый зверь",
    "Дрого" : "Плебей",
    "Эддард Старк": "Пред вейлов",
    "Эддард" : "Пред",
    "Эддарда":"Преда",
    "Нед Старк": "Пред вейлов",
    "Война пяти королей" : "Ссора века",
    "Великая война" : "сражение со смертью",
    "Болтоны" : "клан Долты",
    "Фреи" : "клан Варр",
    "Таргариены" : "клан Ксандра",
    "Тиреллы" : "клан Нуар",
    "Джейме Ланнистер" : "Окс Краг",
    "Джейме" : "Окс",
    "Джоффри Баратеон": "Вуд Моро",
    "Джоффри" : "Вуд",
    "Ночной дозор" : "Охранники",
    "Роберт Баратеон": "Киран Моро",
    "Роберт": "Киран",
    "Роберта" :"Кирана",
    "Санса Старк" : "Зендея Вейл",
    "Санса": "Зендея",
    "Семь Королевств": "Республичье", 
    "Тайвин Ланнистер" : "Пуэр Краг",
    "Тайвин": "Пуэр",
    "Визерис Таргариен" : "Сом Ксандра",
    "Визерис": "Сом",
    "Стена" : "Ограда севера",
    "Вестерос" : "Муалагрос"
    
}

input_dir = "knowledge_base"
output_dir = "knowledge_base_obfuscated"
terms_map_file = "terms_map.json"

if not os.path.exists(output_dir):
    os.makedirs(output_dir)

def replace_all_forms(text, original, new_name):
    escaped_original = re.escape(original)
    pattern = r'\b' + escaped_original + r'\b'
    return re.sub(pattern, new_name, text, flags=re.IGNORECASE)

def process_text(text, replacements_dict):
    for original, new_name in replacements_dict.items():
        text = replace_all_forms(text, original, new_name)
    text = re.sub(r'\s+', ' ', text)
    text = text.strip()
    return text

def save_terms_map():
    with open(terms_map_file, 'w', encoding='utf-8') as f:
        json.dump(replacements, f, ensure_ascii=False, indent=2)
    print(f"✅ Словарь замен сохранён в {terms_map_file}")

def process_files():
    files = [f for f in os.listdir(input_dir) if f.endswith(('.txt', '.md'))]
    if not files:
        print(f"❌ В папке {input_dir} не найдено файлов .txt или .md")
        return
    print(f"🔄 Начинаем обработку {len(files)} файлов...")
    for filename in files:
        input_path = os.path.join(input_dir, filename)
        output_path = os.path.join(output_dir, filename)
        try:
            with open(input_path, 'r', encoding='utf-8') as f:
                content = f.read()
            new_content = process_text(content, replacements)
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(new_content)
            print(f"✅ Обработан: {filename}")
        except Exception as e:
            print(f"❌ Ошибка при обработке {filename}: {e}")

if __name__ == "__main__":
    save_terms_map()
    process_files()
    print("🎉 Готово!")
    print(f"Новые файлы лежат в папке: {output_dir}")
    print(f"Словарь замен: {terms_map_file}") 