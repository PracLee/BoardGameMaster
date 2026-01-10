import streamlit as st
import time
from model.connector import OpenAIConnector
from model.prompts import SYSTEM_PROMPT

# 1. 페이지 기본 설정
st.set_page_config(
    page_title="보드게임 카페 사장님",
    page_icon="🎲",
    layout="centered"
)

# 2. OpenAI 커넥터 연결 (캐싱 적용)
# 매번 리로드될 때마다 객체가 새로 생성되는 것을 방지합니다.
@st.cache_resource
def get_connector():
    return OpenAIConnector()

try:
    connector = get_connector()
except ValueError as e:
    st.error(str(e))
    st.stop()

# 3. 헤더 섹션
st.title("🎲 보드게임 카페 '주사위'")
st.subheader("허허, 어서오게. 무슨 게임 찾나?")
st.markdown("---")

# ==========================================
# [에러 해결 부분] 4. 세션 상태 초기화
# ==========================================
# 이 부분이 없으면 'AttributeError'가 발생합니다.
if "messages" not in st.session_state:
    st.session_state.messages = []
    # 사장님의 첫 인사 (기본 메시지)
    st.session_state.messages.append({
        "role": "assistant",
        "content": "어서오게! 몇 명이서 왔나? 아니면 뭐... 머리 쓰는 거 좋아하나, 몸 쓰는 거 좋아하나?"
    })

# 5. 기존 대화 내용 화면에 표시 (말풍선 그리기)
for message in st.session_state.messages:
    if message["role"] == "assistant":
        avatar = "🧔"
    else:
        avatar = "🙂"
        
    with st.chat_message(message["role"], avatar=avatar):
        st.markdown(message["content"])

# 6. 사용자 입력창 처리
if prompt := st.chat_input("사장님에게 물어보세요..."):
    # 6-1. 사용자 메시지 화면에 표시 및 저장
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user", avatar="🙂"):
        st.markdown(prompt)
# 6-2. AI(사장님) 답변 생성 및 표시
    with st.chat_message("assistant", avatar="🧔"):
        message_placeholder = st.empty()
        full_response = ""
        
        try:
            response_text = connector.get_chat_response(
                system_prompt=SYSTEM_PROMPT, 
                user_messages=st.session_state.messages
            )
            
            # [수정된 부분] split()을 제거하고 글자 단위로 처리합니다.
            for chunk in response_text:
                full_response += chunk
                time.sleep(0.02) # 글자 단위라 속도를 조금 더 빠르게(0.05 -> 0.02) 조절
                
                # 커서(▌) 추가해서 타이핑 느낌 내기
                message_placeholder.markdown(full_response + "▌")
            
            # 루프가 끝나면 커서 없이 최종 본문 출력
            message_placeholder.markdown(full_response)
            
        except Exception as e:
            st.error(f"에러가 발생했구만: {e}")
            full_response = "아이고, 미안하네. 다시 한 번 말해주겠나?"
            message_placeholder.markdown(full_response)
            
    # 6-3. 사장님 답변 저장
    st.session_state.messages.append({"role": "assistant", "content": full_response})