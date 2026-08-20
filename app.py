import math
import time
import streamlit as st

# 1. 페이지 기본 설정 (웹 브라우저 탭 제목 및 레이아웃 설정)
st.set_page_config(
    page_title="⏱️ 나만의 반응형 타이머",
    page_icon="⏱️",
    layout="centered"
)

# 2. 반응형 디자인을 위한 커스텀 CSS 적용
st.markdown("""
<style>
    /* 카운트다운 타이머 숫자 크기를 화면에 따라 자동 조절 (clamp) */
    .timer-display {
        font-size: clamp(3rem, 12vw, 5.5rem);
        font-weight: 800;
        color: #1E293B;
        font-family: 'Courier New', Courier, monospace;
        text-align: center;
        letter-spacing: 2px;
        margin: 15px 0;
        padding: 10px;
        background-color: #F8FAFC;
        border-radius: 12px;
        border: 2px solid #E2E8F0;
    }

    /* 반응형 버튼 배치 스타일링 */
    div[data-testid="stHorizontalBlock"] {
        align-items: center;
        gap: 8px;
    }

    /* 카드 형태 메인 컨테이너 스타일 */
    .stApp > header {
        background-color: transparent;
    }
</style>
""", unsafe_allow_html=True)

# 3. 세션 상태(st.session_state) 초기화 - 앱 리런 시에도 값이 유지됨
if "running" not in st.session_state:
    st.session_state.running = False  # 타이머 실행 여부
if "paused" not in st.session_state:
    st.session_state.paused = False   # 타이머 일시정지 여부
if "end_time" not in st.session_state:
    st.session_state.end_time = 0.0   # 종료 목표 시간 (monotonic 시간 기준)
if "total_duration" not in st.session_state:
    st.session_state.total_duration = 0.0  # 총 설정 시간 (초 단위)
if "remaining_sec" not in st.session_state:
    st.session_state.remaining_sec = 0.0   # 남은 시간 (초 단위)
if "mins_input" not in st.session_state:
    st.session_state.mins_input = 0  # 입력받을 분
if "secs_input" not in st.session_state:
    st.session_state.secs_input = 0  # 입력받을 초

# 4. 이벤트 콜백 함수 정의

# 빠른 설정 버튼 클릭 시 분/초 세팅
def set_preset(mins):
    st.session_state.mins_input = mins
    st.session_state.secs_input = 0

# 타이머 시작
def start_timer():
    total = st.session_state.mins_input * 60 + st.session_state.secs_input
    # 오류 처리: 0초 이하 입력 방지
    if total <= 0:
        st.toast("⚠️ 1초 이상의 시간을 설정해 주세요!", icon="⚠️")
        return
    
    st.session_state.total_duration = float(total)
    st.session_state.remaining_sec = float(total)
    st.session_state.end_time = time.monotonic() + float(total)  # 정확한 목표 시간 계산
    st.session_state.running = True
    st.session_state.paused = False

# 타이머 일시정지
def pause_timer():
    if st.session_state.running and not st.session_state.paused:
        # 일시정지한 시점의 정확한 남은 시간 기록
        st.session_state.remaining_sec = max(0.0, st.session_state.end_time - time.monotonic())
        st.session_state.paused = True

# 타이머 계속 진행
def resume_timer():
    if st.session_state.running and st.session_state.paused:
        # 현재 시간 기준으로 남은 시간을 다시 더해 end_time 재설정
        st.session_state.end_time = time.monotonic() + st.session_state.remaining_sec
        st.session_state.paused = False

# 타이머 초기화
def reset_timer():
    st.session_state.running = False
    st.session_state.paused = False
    st.session_state.remaining_sec = 0.0
    st.session_state.total_duration = 0.0

# 5. 화면 UI 레이아웃 구성
st.title("⏱️ 나만의 반응형 타이머")

# 타이머 동작 중에는 입력 창과 빠른 설정 버튼을 비활성화
is_active = st.session_state.running

st.caption("⚡ 빠른시간 설정")
# 5개의 컬럼으로 분할하여 30분 버튼 추가
p_col1, p_col2, p_col3, p_col4, p_col5 = st.columns(5)
with p_col1:
    st.button("1분", on_click=set_preset, args=(1,), disabled=is_active, use_container_width=True)
with p_col2:
    st.button("3분", on_click=set_preset, args=(3,), disabled=is_active, use_container_width=True)
with p_col3:
    st.button("5분", on_click=set_preset, args=(5,), disabled=is_active, use_container_width=True)
with p_col4:
    st.button("10분", on_click=set_preset, args=(10,), disabled=is_active, use_container_width=True)
with p_col5:
    st.button("30분", on_click=set_preset, args=(30,), disabled=is_active, use_container_width=True)

# 분/초 입력창
col_m, col_s = st.columns(2)
with col_m:
    st.number_input(
        "분 (Minutes)",
        min_value=0,
        max_value=180,
        key="mins_input",
        disabled=is_active
    )
with col_s:
    st.number_input(
        "초 (Seconds)",
        min_value=0,
        max_value=59,
        key="secs_input",
        disabled=is_active
    )

st.divider()

# 6. st.fragment를 사용하여 타이머 부분만 주기적으로 화면 업데이트 (전체 페이지 새로고침 방지)
@st.fragment(run_every=1.0 if (st.session_state.running and not st.session_state.paused) else None)
def timer_display_fragment():
    # 실행 중일 때 남은 시간 실시간 계산
    if st.session_state.running and not st.session_state.paused:
        current_remaining = st.session_state.end_time - time.monotonic()
        
        # 타이머 종료 처리
        if current_remaining <= 0:
            st.session_state.remaining_sec = 0.0
            st.session_state.running = False
            st.session_state.paused = False
            st.balloons()  # 풍선 효과
            st.success("🎉 시간이 다 되었습니다!")
        else:
            st.session_state.remaining_sec = current_remaining

    # 화면에 표시할 초 계산 (올림 처리하여 0.1초 남았을 때도 1초로 표시)
    display_total_sec = math.ceil(st.session_state.remaining_sec)
    mins = display_total_sec // 60
    secs = display_total_sec % 60
    
    # MM:SS 형식 출력
    st.markdown(f'<div class="timer-display">{mins:02d}:{secs:02d}</div>', unsafe_allow_html=True)
    
    # 진행률 막대(Progress Bar) 계산 (0.0 ~ 1.0)
    if st.session_state.total_duration > 0:
        progress_val = min(1.0, max(0.0, st.session_state.remaining_sec / st.session_state.total_duration))
    else:
        progress_val = 0.0
    st.progress(progress_val)

# Fragment 실행
timer_display_fragment()

# 7. 타이머 제어 버튼 영역
btn_col1, btn_col2 = st.columns(2)

with btn_col1:
    if not st.session_state.running:
        st.button("▶️ 시작", on_click=start_timer, use_container_width=True, type="primary")
    elif st.session_state.paused:
        st.button("▶️ 계속", on_click=resume_timer, use_container_width=True, type="primary")
    else:
        st.button("⏸️ 일시정지", on_click=pause_timer, use_container_width=True)

with btn_col2:
    st.button("🔄 초기화", on_click=reset_timer, use_container_width=True)
