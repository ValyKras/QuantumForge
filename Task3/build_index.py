import os
from langchain_community.document_loaders import TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS

# --- НАСТРОЙКИ ---
INPUT_DIR = "../Task2/knowledge_base_obfuscated"
OUTPUT_INDEX_DIR = "faiss_index"
FILE_PATTERN = "*.md"  # или "*.txt", если у вас txt-файлы

# Проверка пути
abs_path = os.path.abspath(INPUT_DIR)
if not os.path.exists(abs_path):
    print(f"❌ КРИТИЧЕСКАЯ ОШИБКА: Папка не найдена!")
    print(f"   Искомый путь: {abs_path}")
    print("💡 Проверь:")
    print("   1. Правильно ли названа папка (регистр букв важен!).")
    print("   2. Лежит ли она действительно в Task2.")
    print("   3. Есть ли внутри файлы .md")
    exit(1)

print(f"✅ Папка найдена: {abs_path}")

# --- 1. МОДЕЛЬ ЭМБЕДДИНГОВ ---
model_name = "BAAI/bge-small-en-v1.5"

embeddings = HuggingFaceEmbeddings(
    model_name=model_name,
    model_kwargs={"device": "cpu"}  # Убрали normalize_images
)

print(f"✅ Модель '{model_name}' загружена. Размер вектора: 384")

# --- 2. ЗАГРУЗКА ДОКУМЕНТОВ ---
documents = []
files = [f for f in os.listdir(INPUT_DIR) if f.endswith(".md") or f.endswith(".txt")]

if not files:
    print(f"❌ В папке {INPUT_DIR} не найдено файлов .md или .txt!")
    exit(1)

print(f"📂 Найдено файлов: {len(files)}. Начинаем загрузку...")

for filename in files:
    file_path = os.path.join(INPUT_DIR, filename)
    loader = TextLoader(file_path, encoding="utf-8")
    doc = loader.load()[0]
    
    # Сохраняем метаданные для будущего цитирования
    doc.metadata["source"] = file_path
    doc.metadata["filename"] = filename
    
    documents.append(doc)

print(f"✅ Загружено документов: {len(documents)}")

# --- 3. ЧАНКИНГ ---
text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=500,
    chunk_overlap=50,
    length_function=len
)
chunks = text_splitter.split_documents(documents)
print(f"🧩 Получено чанков: {len(chunks)}")

# Проверка метаданных
if chunks:
    print("🏷 Пример метаданных первого чанка:")
    print(f"   Источник: {chunks[0].metadata.get('source')}")
    print(f"   Файл: {chunks[0].metadata.get('filename')}")
    print("-" * 30)

# --- 4. СОЗДАНИЕ ИНДЕКСА FAISS ---
print("🔄 Создаём векторный индекс (это может занять минуту)...")
db = FAISS.from_documents(chunks, embeddings)

# Сохранение
os.makedirs(OUTPUT_INDEX_DIR, exist_ok=True)
db.save_local(OUTPUT_INDEX_DIR)

print(f"✅ Индекс успешно создан и сохранён в папку '{OUTPUT_INDEX_DIR}'!")
print("🎉 Готово! Задание 3 выполнено.")