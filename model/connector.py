# model/connector.py
import os
from openai import OpenAI
from dotenv import load_dotenv

# .env 파일 로드 (로컬 개발 환경용)
load_dotenv()

class OpenAIConnector:
    def __init__(self):
        # 환경변수에서 키를 가져옴
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise ValueError("API Key가 없습니다. .env 파일을 확인해주세요.")
        
        self.client = OpenAI(api_key=api_key)

    def get_chat_response(self, system_prompt, user_messages):
        """
        user_messages: Streamlit의 session_state["messages"] 형태의 리스트
        """
        # 시스템 프롬프트를 대화 맨 앞에 끼워넣기 (페르소나 주입)
        messages = [{"role": "system", "content": system_prompt}] + user_messages

        response = self.client.chat.completions.create(
            model="gpt-4o-mini", # 혹은 gpt-3.5-turbo (가성비)
            messages=messages,
            temperature=0.7 # 창의성 조절 (사장님의 입담을 위해 약간 높게)
        )
        
        return response.choices[0].message.content