# Scheme Control: Извлечение данных о встречах 🗓️

[![GitHub repo](https://img.shields.io/badge/GitHub-scheme--control--mistral-blue?logo=github)](https://github.com/vanya/scheme-control-mistral)

Проект по автоматизированному извлечению структурированной информации о встречах из неструктурированного текста с использованием LLM, Pydantic и Instructor.

## 🚀 Особенности

- **Высокая скорость**: Переход с Qwen на **Mistral Nemo** снизил задержку с 80с до **~2с** (ускорение в 50 раз!).
- **Типизация**: Использование **Pydantic** для гарантии структуры данных.
- **Observability**: Полная интеграция с **Langfuse** для мониторинга латенции и качества.
- **Авто-валидация**: Автоматическое вычисление приоритета встречи на основе ключевых слов и количества участников.
- **Тестирование**: Система прогона тестов через **Promptfoo** для оценки качества экстракции.

## 🏗️ Архитектура

```mermaid
graph TD
    A[Неструктурированный текст] --> B[Mistral Nemo + Instructor]
    B --> C{Pydantic Model}
    C --> D[Валидатор приоритета]
    D --> E[Структурированный JSON]
    E --> F[Langfuse Tracing]
    
    subgraph "Тестирование"
    G[Promptfoo] -- Сценарии --> B
    E -- Проверка --> G
    end
```

## 🛠️ Установка

1. Создайте виртуальное окружение:
   ```bash
   python -m venv .venv
   source .venv/bin/activate  # Или .venv\Scripts\activate на Windows
   ```

2. Установите зависимости:
   ```bash
   pip install -r requirements.txt
   ```

3. Настройте `.env`:
   ```env
   MISTRAL_API_KEY=your_key
   MISTRAL_BASE_URL=https://api.aitunnel.ru/v1
   MISTRAL_MODEL=mistral-nemo
   
   LANGFUSE_SECRET_KEY=...
   LANGFUSE_PUBLIC_KEY=...
   LANGFUSE_HOST=https://us.cloud.langfuse.com
   ```

## 📈 Использование

Запустите основной скрипт для теста экстракции:
```bash
python main.py
```

Для запуска тестов Promptfoo:
```bash
npx promptfoo eval
```

## 📊 Результаты
- **Модель**: Mistral Nemo (Aitunnel)
- **Среднее время ответа**: ~1.7 сек
- **Точность**: 100% (по результатам Promptfoo)
