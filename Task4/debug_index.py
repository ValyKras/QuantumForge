import os

search_term = "ледяные стражи"
folder = "../Task2/knowledge_base_obfuscated" # Путь к твоим файлам

found = False
for filename in os.listdir(folder):
    if filename.endswith(".md"):
        with open(os.path.join(folder, filename), 'r', encoding='utf-8') as f:
            content = f.read()
            if search_term in content:
                print(f"✅ Найдено в файле: {filename}")
                found = True

if not found:
    print(f"❌ Слово '{search_term}' не найдено ни в одном файле!")
    print("👉 Исправь файлы и ПЕРЕСОЗДАЙ индекс (rm -rf faiss_index && python build_index.py)") 