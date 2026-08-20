import streamlit as st
import pandas as pd

st.set_page_config(page_title="시간표 작성기", page_icon="📅", layout="wide")

# 세션 상태 초기화
if "schedule" not in st.session_state:
    st.session_state.schedule = []

st.title("📅 주간 시간표 작성기")

# 시간 및 요일 설정
days = ["월", "화", "수", "목", "금"]
times = [f"{hour:02d}:00" for hour in range(9, 18)]  # 09:00 ~ 17:00

# 사이드바 - 수업 추가 폼
st.sidebar.header("➕ 수업 추가")
with st.sidebar.form("add_course_form", clear_on_submit=True):
    subject = st.text_input("과목명")
    day = st.selectbox("요일", days)
    start_time = st.selectbox("시작 시간", times[:-1])
    
    # 시작 시간 이후만 종료 시간 선택지로 제공
    start_idx = times.index(start_time)
    end_time = st.selectbox("종료 시간", times[start_idx + 1:])
    location = st.text_input("강의실 (선택)")
    
    submitted = st.form_submit_button("시간표에 추가")
    
    if submitted:
        if not subject.strip():
            st.sidebar.error("과목명을 입력해 주세요.")
        else:
            st.session_state.schedule.append({
                "과목명": subject,
                "요일": day,
                "시작": start_time,
                "종료": end_time,
                "강의실": location
            })
            st.sidebar.success(f"'{subject}' 수업이 추가되었습니다.")
            st.rerun()

# 시간표 데이터프레임 생성 함수
def create_timetable_df():
    time_slots = times[:-1]
    df = pd.DataFrame("", index=time_slots, columns=days)
    
    for item in st.session_state.schedule:
        s_idx = times.index(item["시작"])
        e_idx = times.index(item["종료"])
        day_col = item["요일"]
        
        info = item["과목명"]
        if item["강의실"]:
            info += f"\n({item['강의실']})"
            
        for i in range(s_idx, e_idx):
            if i < len(time_slots):
                df.at[time_slots[i], day_col] = info
    return df

# 메인 화면 레이아웃
col_main, col_list = st.columns([3, 1])

with col_main:
    st.subheader("📋 시간표")
    timetable_df = create_timetable_df()
    st.dataframe(timetable_df, use_container_width=True, height=360)

with col_list:
    st.subheader("⚙️ 관리")
    if st.button("전체 초기화", type="primary"):
        st.session_state.schedule = []
        st.rerun()
        
    st.divider()
    st.markdown("**등록된 과목 목록**")
    
    if not st.session_state.schedule:
        st.caption("등록된 수업이 없습니다.")
    else:
        for idx, item in enumerate(st.session_state.schedule):
            loc_text = f" ({item['강의실']})" if item['강의실'] else ""
            st.text(f"{item['과목명']}{loc_text}\n{item['요일']} {item['시작']}~{item['종료']}")
            if st.button("삭제", key=f"del_{idx}"):
                st.session_state.schedule.pop(idx)
                st.rerun()
            st.divider()
