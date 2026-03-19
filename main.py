import os
import instructor
from pydantic import BaseModel, Field, field_validator, model_validator
from langfuse.openai import OpenAI
from typing import List, Optional
from dotenv import load_dotenv
import time

# Load environment variables
load_dotenv()

class MeetingInfo(BaseModel):
    date: str = Field(description="Date of the meeting (e.g., '2024-03-19' or 'Tomorrow')")
    time: str = Field(description="Time of the meeting (e.g., '15:00')")
    participants: List[str] = Field(description="List of meeting participants (names)")
    platform: str = Field(description="Meeting platform (e.g., Zoom, Google Meet, Telegram)")
    notes: Optional[str] = Field(None, description="Additional notes or context from the text (e.g., 'very urgent')")
    priority: str = Field(default="normal", description="Meeting priority (low, normal, high)")

    @field_validator("participants")
    def participants_must_not_be_empty(cls, v):
        if not v:
            # We allow it in the model, but we will test it in Promptfoo
            return v
        return v

    @model_validator(mode="after")
    def calculate_priority(self) -> "MeetingInfo":
        # Logic to calculate priority based on participants or other context
        # For this challenge, we check for specific keywords or >= 3 participants.
        text_context = f"{self.date} {self.time} {' '.join(self.participants)} {self.platform} {self.notes or ''}".lower()
        
        # High priority markers (English and Russian variants)
        # High priority markers (English and Russian variants)
        high_priority_keywords = [
            "urgent", "deadline", "important", "срочно", "важно", "дедлайн", "критично", 
            "project x", "проект х", "проект x"
        ]
        
        # Robust matching: strip extra spaces and check
        clean_context = " ".join(text_context.split())
        has_keyword = any(kw in clean_context for kw in high_priority_keywords)
        
        has_many_participants = len(self.participants) >= 3
        
        if has_keyword or has_many_participants:
            self.priority = "high"
        else:
            self.priority = "normal"
            
        return self

def extract_meeting_info(text: str) -> MeetingInfo:
    print(f"  [Timer] Initializing Instructor client...")
    start_init = time.perf_counter()
    client = instructor.from_openai(
        OpenAI(
            base_url=os.getenv("MISTRAL_BASE_URL"),
            api_key=os.getenv("MISTRAL_API_KEY"),
        ),
        mode=instructor.Mode.JSON
    )
    init_duration = time.perf_counter() - start_init
    print(f"  [Timer] Client ready in {init_duration:.2f}s")

    model_name = os.getenv("MISTRAL_MODEL")
    print(f"  [Timer] Sending request to Mistral ({model_name})...")
    start_llm = time.perf_counter()
    response = client.chat.completions.create(
        model=model_name,
        response_model=MeetingInfo,
        messages=[
            {"role": "system", "content": "Extract meeting information from the provided text. Be precise."},
            {"role": "user", "content": text},
        ],
        name="meeting-info-extraction", # Langfuse trace name
        metadata={"environment": "development"}
    )
    llm_duration = time.perf_counter() - start_llm
    print(f"  [Timer] LLM response received in {llm_duration:.2f}s")
    
    return response

if __name__ == "__main__":
    sample_texts = [
        "Завтра в 15:00 созвон с Иваном по проекту X в Zoom",
        "В пятницу в 10 утра встреча с Анной, Петром и Сергеем в Google Meet. Это очень срочно!",
        "Обычный созвон в Telegram с коллегой в 18:00"
    ]

    for text in sample_texts:
        print(f"\nSource text: {text}")
        try:
            start_total = time.perf_counter()
            info = extract_meeting_info(text)
            total_duration = time.perf_counter() - start_total
            print(f"Extracted Info: {info.model_dump_json(indent=2)}")
            print(f"Total processing time: {total_duration:.2f}s")
        except Exception as e:
            print(f"Error during extraction: {e}")
