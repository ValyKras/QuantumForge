import os
import re
import json

# 1. Словарь замен: "Оригинал" → "Новое имя"
replacements = {
    "Jon Snow": "Arkon Veil",
    "Aegon Targaryen": "Kol Ksandra",
    "Snow" : "Veil",
    "Daenerys": "Lira",
    "Targaryen": "Ksandra",
    "Tyrion": "Торн",
    "Lannister": "Krag",
    "Daenerys Targaryen": "Lira Ksandra",
    "Tyrion Lannister": "Thorn Krag",
    "Iron Throne": "Throne of Eternal Steel",
    "Others": "ice guardians",
    "White Walkers": "ice guardians",
    "House Stark": "Wolves",
    "Stark":"Wolves",
    "Lannister" : "Krag",
    "Arya Stark" : "Mana Wolves",
    "Arya": "Mana",
    "Bran" : "Tommi",
    "Brandon Stark" : "Tommi Wolves",
    "Castle Black" : "Dead house",
    "Cersei Lannister" : "Whaite Krag",
    "Cersei": "Whaite",
    "Dragons" : "Winged beasts",
    "Drogo" : "Plebeian",
    "Eddard Stark": "Pred Wolves",
    "Eddard" : "Pred",
    "Ned Stark": "Pred Wolves",
    "War of Five Kings" : "Argument of the Century",
    "Great War" : "battle with death",
    "Bolton" : "Dolt",
    "Frey" : "Varr",
    "Targaryen" : "Ksandra",
    "Tyrell" : "Nuar",
    "Jaime Lannister" : "Oks Krag",
    "Jaime" : "Oks",
    "Joffrey I Baratheon": "Wud Moro",
    "Joffrey" : "Wud",
    "Baratheon": "Moro",
    "Night's Watch" : "Secuirsecurity",
    "Robert I Baratheon": "Kiran Moro",
    "Robert": "Kiran",
    "Sansa Stark" : "Zendeya Wolves",
    "Sansa": "Zendeya",
    "Seven Kingdoms": "Respublichie", 
    "Tywin Lannister" : "Puer Krag",
    "Tywin": "Puer",
    "Viserys Targaryen" : "Som Ksandra",
    "Viserys": "Som",
    "Wall" : "Northside",
    "Westeros" : "Myalgros",
    "Winterfell": "Snow Castl",
    "Game of Thrones": "Tank clash"
    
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