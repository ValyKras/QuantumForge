import os
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_core.prompts import ChatPromptTemplate

# --- НАСТРОЙКИ ---
INDEX_DIR = "../Task3/faiss_index"
MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"

# 1. Инициализация эмбеддингов
embeddings = HuggingFaceEmbeddings(
    model_name=MODEL_NAME,
    model_kwargs={"device": "cpu"}
)

# 2. Проверка наличия индекса
if not os.path.exists(INDEX_DIR):
    print(f"❌ Ошибка: Папка с индексом '{INDEX_DIR}' не найдена!")
    print("💡 Сначала выполни: python build_index.py")
    exit(1)

print(f"✅ Папка индекса найдена: {os.path.abspath(INDEX_DIR)}")

# 3. Загрузка векторного индекса
# ВАЖНО: allow_dangerous_deserialization=True нужен, чтобы FAISS разрешил загрузку своего собственного файла
db = FAISS.load_local(INDEX_DIR, embeddings, allow_dangerous_deserialization=True)
print("✅ Индекс успешно загружен!")

# 4. Вопрос пользователя
query = input("Введите вопрос (или нажмите Enter для теста): ").strip()
if not query:
    query = "Кто такой Аркон Вейл и какими способностями он обладает?"

print(f"\n🔍 Запрос пользователя: '{query}'")

# 5. Поиск в индексе (берем 3 самых релевантных чанка)
docs = db.similarity_search(query, k=3)

if not docs:
    print("❌ В базе знаний не найдено подходящих фрагментов для этого вопроса.")
else:
    print("\n=== НАЙДЕННЫЕ ЧАНКИ (Контекст) ===")
    for i, doc in enumerate(docs, 1):
        source_file = doc.metadata.get('filename', 'unknown')
        print(f"[Фрагмент {i}] Источник: {source_file}")
        print(f"Текст: {doc.page_content[:200]}...\n")

    # 6. Сборка промпта
    prompt_template = """
Ты — ассистент, который отвечает на вопросы строго на основе предоставленного контекста. 
Если в контексте нет информации для ответа, скажи: «В базе знаний нет информации по этому вопросу».
Не выдумывай факты.

Вопрос пользователя: {query}

Контекст (найденные фрагменты):
{context}

Ответ:
"""

    prompt = ChatPromptTemplate.from_template(prompt_template)
    
    # Склеиваем чанки через разделитель
    context_texts = [doc.page_content for doc in docs]
    context_str = "\n---\n".join(context_texts)
    
    final_prompt = prompt.format(query=query, context=context_str)

    print("="*60)
    print("📄 ГОТОВЫЙ ПРОМПТ (скопируй и вставь в LLM):")
    print("="*60)
    print(final_prompt)
    print("="*60)
    
    print("\n✅ RAG-пайплайн работает! Чанки найдены, промпт сформирован.")
    print("💡 Для получения реального ответа скопируй текст выше и вставь его в чат с Qwen или другой LLM.")