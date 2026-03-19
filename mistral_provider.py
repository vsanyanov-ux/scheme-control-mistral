import os
import json
from main import extract_meeting_info
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def call_api(prompt, options, context):
    # Используем ту же самую функцию, что и в основном приложении
    # Это гарантирует, что тесты проверяют реальную логику (Pydantic + Validator)
    try:
        # promptfoo passes the vars as a prompt if we don't specify context
        # But we use the context to get the raw variable if needed
        text = context.get('vars', {}).get('text', prompt)
        
        meeting_info = extract_meeting_info(text)
        
        # Превращаем Pydantic-объект в JSON строку для Promptfoo
        return {
            "output": meeting_info.model_dump_json()
        }
    except Exception as e:
        return {
            "error": str(e)
        }
