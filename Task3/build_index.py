import os
from langchain_community.document_loaders import TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS

# --- НАСТРОЙКИ ---
INPUT_DIR = "../Task2/knowledge_base_obfuscated"
OUTPUT_INDEX_DIR = "faiss_index"
MODEL_NAME = "BAAI/bge-small-en-v1.5"

# Параметры чанкинга (для английского текста 1 слово ≈ 1 токен)
TARGET_TOKENS_PER_CHUNK = 200  # Цель: 200 слов (токенов)
OVERLAP_TOKENS = 50             # Перекрытие: 50 слов (чтобы не терять связь) 

print(f"📂 Настройка путей: Источник={os.path.abspath(INPUT_DIR)}, Индекс={os.path.abspath(OUTPUT_INDEX_DIR)}")

# 1. ПРОВЕРКА ПАПКИ
abs_path = os.path.abspath(INPUT_DIR)
if not os.path.exists(abs_path):
    print(f"❌ Ошибка: Папка не найдена: {abs_path}")
    exit(1)
print(f"✅ Папка найдена.")

# 2. ЗАГРУЗКА МОДЕЛИ
print(f"🔄 Загрузка модели '{MODEL_NAME}'...")
embeddings = HuggingFaceEmbeddings(model_name=MODEL_NAME, model_kwargs={"device": "cpu"})
print(f"✅ Модель загружена.")

# 3. ЗАГРУЗКА ДОКУМЕНТОВ
documents = []
files = [f for f in os.listdir(INPUT_DIR) if f.endswith(".md") or f.endswith(".txt")]

if not files:
    print(f"❌ В папке нет файлов .md или .txt")
    exit(1)

print(f"📂 Найдено файлов: {len(files)}")

for filename in files:
    file_path = os.path.join(INPUT_DIR, filename)
    loader = TextLoader(file_path, encoding="utf-8")
    doc = loader.load()[0]
    
    # Сохраняем источник
    doc.metadata["source"] = file_path
    doc.metadata["filename"] = filename
    
    documents.append(doc)

print(f"✅ Загружено документов: {len(documents)}")

# 4. ЧАНКИНГ С ПОДСЧЕТОМ ТОКЕНОВ (СЛОВА)
# Для английского языка количество слов очень близко к количеству токенов.
def estimate_tokens(text):
    # Разбиваем по пробелам и считаем непустые слова
    words = text.split()
    return len(words)

text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=TARGET_TOKENS_PER_CHUNK, 
    chunk_overlap=OVERLAP_TOKENS,
    length_function=estimate_tokens,  # Считаем слова как токены
    keep_separator=True
)

# Сначала получаем сырые чанки
raw_chunks = text_splitter.split_documents(documents)
print(f"🧩 Получено сырых чанков: {len(raw_chunks)}")

# 5. ДОБАВЛЕНИЕ ТОЧНОЙ ПОЗИЦИИ (Start/End Char)
# Нам нужно знать, где именно в исходном файле начинается каждый чанк.
final_chunks = []

for doc in documents:
    original_text = doc.page_content
    current_pos = 0
    
    # Получаем чанки, относящиеся к этому конкретному документу
    # Мы можем отфильтровать raw_chunks, но надежнее переразбить этот документ отдельно,
    # чтобы гарантировать соответствие порядка.
    doc_chunks = text_splitter.split_documents([doc])
    
    for i, chunk in enumerate(doc_chunks):
        text = chunk.page_content
        
        # Ищем позицию начала этого текста в оригинальном документе
        # start=current_pos гарантирует, что мы ищем после предыдущего чанка
        start_pos = original_text.find(text, current_pos)
        
        # Если текст дублируется и find нашел не там (крайне редко), берем текущую позицию
        if start_pos == -1:
            start_pos = current_pos
            
        end_pos = start_pos + len(text)
        
        # Обновляем метаданные чанка
        chunk.metadata["start_char"] = start_pos
        chunk.metadata["end_char"] = end_pos
        chunk.metadata["source"] = doc.metadata["source"]
        chunk.metadata["filename"] = doc.metadata["filename"]
        chunk.metadata["chunk_index"] = i  # Порядковый номер чанка в файле
        chunk.metadata["tokens_count"] = estimate_tokens(text) # Для отчета
        
        final_chunks.append(chunk)
        
        # Сдвигаем курсор для следующего поиска
        current_pos = end_pos

print(f"✅ Обработано с сохранением позиций: {len(final_chunks)} чанков.")

# Проверка примера (чтобы ты видел, что позиция сохранилась)
if final_chunks:
    print("\n🏷 Пример метаданных первого чанка (для проверки позиции):")
    c = final_chunks[0]
    print(f"   Файл: {c.metadata['filename']}")
    print(f"   Позиция в файле: [{c.metadata['start_char']}:{c.metadata['end_char']}]")
    print(f"   Количество токенов: {c.metadata['tokens_count']}")
    print(f"   Текст (первые 60 символов): '{c.page_content[:60]}...'")

# 6. СОЗДАНИЕ ИНДЕКСА
print("🔄 Создаём векторный индекс в FAISS...")
db = FAISS.from_documents(final_chunks, embeddings)

os.makedirs(OUTPUT_INDEX_DIR, exist_ok=True)
db.save_local(OUTPUT_INDEX_DIR)

print(f"✅ Индекс успешно создан в '{OUTPUT_INDEX_DIR}'!")
print("🎉 Задание 3 выполнено: чанкинг по токенам, позиции сохранены.")