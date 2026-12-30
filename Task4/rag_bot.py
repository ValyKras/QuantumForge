import os
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_core.prompts import ChatPromptTemplate

# --- НАСТРОЙКИ ---
INDEX_DIR = "../Task3/faiss_index"
MODEL_NAME = "BAAI/bge-small-en-v1.5"  # ИЗМЕНЕНО: совпадает с build_index.py

print(f"🔄 Загрузка модели '{MODEL_NAME}' и индекса из '{INDEX_DIR}'...")

embeddings = HuggingFaceEmbeddings(
    model_name=MODEL_NAME,
    model_kwargs={"device": "cpu"}
)

if not os.path.exists(INDEX_DIR):
    print(f"❌ Ошибка: Папка '{INDEX_DIR}' не найдена!")
    print("💡 Совет: Скопируй папку 'faiss_index' из Task3 в текущую папку (Task4).")
    exit(1)

# allow_dangerous_deserialization=True обязателен для загрузки pickle-файлов FAISS
db = FAISS.load_local(INDEX_DIR, embeddings, allow_dangerous_deserialization=True)
print("✅ Индекс успешно загружен!")

# Быстрая проверка: сколько всего чанков в индексе (просто для уверенности)
# Мы не можем сделать db.count(), но можем попробовать найти что-то простое
test_docs = db.similarity_search("король", k=1)
print(f"🧪 Тест: поиск по слову 'король' нашел чанков: {len(test_docs)}")
if len(test_docs) == 0:
    print("⚠️ Внимание: Даже общий поиск ничего не нашел. Проверь путь к индексу!")
else:
    print(f"✅ Отлично! В индексе есть данные.")

# --- ТЕХНИКИ ПРОМПТИНГА ---
FEW_SHOT_EXAMPLES = """
Q: Кто такой Аркон Вейл?
A: Аркон Вейл — наследник рода Вейлов. Согласно документу arkon_veil.md, он обладает способностями к управлению стихиями.

Q: Из чего сделан Трон Вечной Стали?
A: Трон Вечной Стали сделан из редкого металла, добываемого в северных землях. Источник: chronicles.md
"""

COT_INSTRUCTION = """
System: Ты помощник, который сначала размышляет, а потом отвечает. Всегда пиши свои шаги нумерованным списком.
Отвечай строго на основе предоставленного контекста. Если информации нет — скажи: «В базе знаний нет информации по этому вопросу».

ПРИМЕРЫ ПРАВИЛЬНОГО ОТВЕТОВ (Few-Shot):
{few_shot_examples}

Теперь ответь на вопрос пользователя, пошагово объясняя свои рассуждения:

Вопрос: {query}
Контекст: {context}
Ответ:
"""

def generate_prompt(query: str):
    docs = db.similarity_search(query, k=3) 
    
    # Если документов нет
    if not docs:
        return None, "В базе знаний нет информации по этому вопросу."

    # Собираем контекст
    context_texts = [doc.page_content for doc in docs]
    context_str = "\n---\n".join(context_texts)

    prompt = ChatPromptTemplate.from_template(COT_INSTRUCTION)
    final_prompt = prompt.format(
        few_shot_examples=FEW_SHOT_EXAMPLES,
        query=query,
        context=context_str
    )

    # Для отладки: выведем, какие именно куски попали в контекст
    print("\n🔍 КУСКИ, ПОПАВШИЕ В КОНТЕКСТ (для проверки):")
    for i, doc in enumerate(docs):
        source = doc.metadata.get('filename', 'unknown')
        snippet = doc.page_content[:80].replace('\n', ' ')
        print(f"  [{i+1}] Файл: {source} | Текст: {snippet}...")

    return final_prompt, docs

# --- ГЛАВНЫЙ ЦИКЛ ---
print("\n🎉 RAG-бот готов к работе! Введите вопрос (или 'exit' для выхода):")

while True:
    try:
        user_input = input("\n❓ Вопрос: ").strip()
        if user_input.lower() in ['exit', 'quit', 'q']:
            print("👋 До свидания!")
            break
        
        if not user_input:
            continue

        print("🔍 Поиск в базе знаний...")
        prompt, docs = generate_prompt(user_input)

        # ПРАВИЛЬНАЯ ОБРАБОТКА РЕЗУЛЬТАТА
        if prompt is None:
            # Если промпт None, значит, документов не найдено
            print(f"🤖 Ответ бота: {docs}") 
            # docs здесь содержит строку "В базе знаний нет информации..."
        else:
            print("\n--- СФОРМИРОВАННЫЙ ПРОМПТ (отправляется в LLM) ---")
            print(prompt)
            print("--------------------------------------------------")
            
            print("\n💡 Что делать дальше:")
            print("1. Скопируй текст выше (между линиями).")
            print("2. Вставь его в любой чат с LLM (Qwen, ChatGPT, Claude).")
            print("3. Получи ответ с объяснением шагов.")

    except KeyboardInterrupt:
        print("\n👋 До свидания!")
        break
    except Exception as e:
        print(f"❌ Произошла ошибка: {e}") 