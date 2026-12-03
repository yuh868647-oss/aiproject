
import streamlit as st
from google import genai
from google.genai import types

# ==========================================
# 1. 기본 설정
# ==========================================

st.set_page_config(
    page_title="AI 소감문 작성 도우미",
    page_icon="✍️",
    layout="wide"
)

MODEL_NAME = "gemini-3.8-flash"

st.title("✍️ AI 소감문 작성 도우미")
st.caption("교육 내용을 떠올리며 나만의 소감문을 만들어 보세요!")

st.divider()

# ==========================================
# 2. 소감문 핵심 단어 30개
# ==========================================

word_categories = {
    "🌱 1. 배움과 성장": {
        "깨달음": "몰랐던 사실이나 이치를 새롭게 알게 된 경험",
        "성장": "활동 전후로 내면이나 실력이 발전한 경험",
        "전환점": "생각이나 태도가 긍정적으로 바뀐 계기",
        "통찰": "사물이나 현상의 본질을 깊이 이해하는 시선",
        "성찰": "자신의 행동이나 마음을 깊이 되돌아보는 태도",
        "자양분": "앞으로 나아가는 데 밑거름이 되는 소중한 경험"
    },

    "🤝 2. 감사와 협력": {
        "감사함": "도움을 주거나 함께해 준 사람들에게 느끼는 고마움",
        "배려": "서로를 아끼고 존중하는 따뜻한 마음",
        "소통": "마음을 열고 의견을 나누며 이해하는 과정",
        "연대": "공동의 목표를 위해 서로 힘을 모으는 경험",
        "시너지": "함께 협력하여 더 큰 결과를 만드는 것",
        "응원": "주변의 지지와 격려에서 얻는 힘"
    },

    "🔥 3. 도전과 극복": {
        "열정": "목표를 향해 뜨겁게 몰입하는 에너지",
        "인내": "힘든 순간에도 포기하지 않고 견디는 태도",
        "도전": "낯설고 어려운 일에 용기 있게 뛰어드는 시도",
        "성취감": "목표를 달성했을 때 느끼는 뿌듯한 감정",
        "시행착오": "실수를 통해 더 나은 방법을 찾아가는 과정",
        "원동력": "계속 나아가게 만드는 핵심적인 힘"
    },

    "💗 4. 긍정적 감정과 여운": {
        "벅차오름": "감동이나 기쁨이 가슴 가득 차오르는 느낌",
        "뿌듯함": "자신의 노력이나 결과에 대한 만족스러운 마음",
        "설렘": "새로운 시작이나 배움을 앞둔 두근거림",
        "감동": "마음속 깊이 울림을 받았던 순간",
        "여운": "활동이 끝난 뒤에도 오랫동안 남는 느낌",
        "소중함": "함께한 시간과 인연의 가치를 되새기는 마음"
    },

    "🚀 5. 다짐과 미래": {
        "발판": "이번 경험을 토대로 더 높이 도약하는 기반",
        "밑거름": "미래의 성장을 돕는 튼튼한 기초",
        "다짐": "앞으로 어떤 태도로 살아갈지 스스로 약속하는 것",
        "실천": "배운 내용을 실제 행동으로 옮기는 것",
        "나침반": "앞으로 나아갈 방향을 잡아주는 기준",
        "도약": "한 단계 더 높이 성장하려는 미래지향적인 포부"
    }
}

# ==========================================
# 3. Gemini API 연결
# ==========================================

@st.cache_resource
def get_gemini_client(api_key):
    return genai.Client(api_key=api_key)


def generate_review(
    client,
    education_name,
    target_length,
    selected_words,
    personal_review
):
    word_text = ", ".join(selected_words)

    prompt = f"""
당신은 학생들의 교육 활동 소감문 작성을 도와주는 글쓰기 전문가입니다.

다음 조건에 맞춰 교육 소감문을 작성하세요.

[교육 정보]
교육명: {education_name}

[작성 조건]
1. 목표 글자 수는 공백 포함 {target_length}자입니다.
2. 학생다운 친근하고 자연스러운 문체를 사용하세요.
3. 문장 끝은 '~했습니다', '~느꼈습니다', '~하고 싶습니다' 등을 사용하세요.
4. 지나치게 어려운 표현이나 과장된 표현은 사용하지 마세요.
5. 교육에서 배운 점과 느낀 점, 앞으로의 실천 계획이 자연스럽게 연결되도록 작성하세요.
6. 선택된 핵심 단어를 모두 빠짐없이 자연스럽게 포함하세요.
7. 단어를 억지로 나열하지 말고 문맥에 맞게 활용하세요.
8. 실제 학생이 쓴 것처럼 진솔하게 작성하세요.
9. 제목, 인사말, 해설 없이 소감문 본문만 출력하세요.
10. 공백 포함 글자 수가 목표 글자 수에 최대한 정확하게 맞도록 작성하세요.

[반드시 활용할 핵심 단어]
{word_text}

[사용자가 입력한 간단한 소감]
{personal_review if personal_review.strip() else "별도의 소감 없음. 교육명과 선택 단어를 바탕으로 자연스럽게 작성하세요."}

위 조건을 모두 반영하여 소감문을 작성하세요.
"""

    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=prompt,
        config=types.GenerateContentConfig(
            temperature=0.7,
            max_output_tokens=3000
        )
    )

    result = (response.text or "").strip()

    if not result:
        raise ValueError("AI가 소감문을 생성하지 못했습니다.")

    # 글자 수 보정 요청
    if len(result) != target_length:
        correction_prompt = f"""
다음 소감문을 수정하세요.

목표 글자 수: 공백 포함 정확히 {target_length}자

조건:
- 학생다운 친근하고 진솔한 문체 유지
- 기존의 핵심 내용과 의미 유지
- 선택 단어를 모두 유지
- 문장을 자연스럽게 연결
- 불필요한 제목이나 설명은 출력하지 않기
- 글자 수는 공백 포함 정확히 {target_length}자로 맞추기

기존 소감문:
{result}

수정된 소감문 본문만 출력하세요.
"""
        correction = client.models.generate_content(
            model=MODEL_NAME,
            contents=correction_prompt,
            config=types.GenerateContentConfig(
                temperature=0.4,
                max_output_tokens=3000
            )
        )

        if correction.text and correction.text.strip():
            result = correction.text.strip()

    return result


# ==========================================
# 4. API 키 확인
# ==========================================

try:
    api_key = st.secrets["gemini_api"]
    client = get_gemini_client(api_key)

except Exception:
    st.error(
        "Gemini API 키를 찾을 수 없습니다. "
        "Streamlit Secrets에 gemini_api가 등록되어 있는지 확인하세요."
    )
    st.stop()


# ==========================================
# 5. 교육명 및 글자 수 입력
# ==========================================

st.subheader("📝 1. 교육 정보 입력")

education_name = st.text_input(
    "교육명을 입력하세요.",
    placeholder="예: 인공지능 활용 교육"
)

target_length = st.selectbox(
    "원하는 소감문 글자 수를 선택하세요. (공백 포함)",
    [300, 500, 700, 1000],
    index=1,
    format_func=lambda x: f"{x}자"
)


# ==========================================
# 6. 간단한 소감 입력
# ==========================================

st.subheader("💬 2. 나의 간단한 소감")

personal_review = st.text_area(
    "교육을 듣고 기억에 남는 점이나 느낀 점을 입력하세요. (선택)",
    placeholder="예: 평소 어렵게 느껴졌던 인공지능을 직접 체험할 수 있어서 재미있었습니다.",
    height=120
)

st.caption(
    "간단한 소감을 입력하지 않아도 AI가 자동으로 소감문을 작성합니다."
)


# ==========================================
# 7. 핵심 단어 선택
# ==========================================

st.divider()
st.subheader("🔑 3. 소감문에 넣을 핵심 단어 선택")

st.info(
    "아래 5개 주제에서 핵심 단어를 최소 5개, 최대 20개 선택하세요."
)

selected_words = []

for category, words in word_categories.items():

    with st.expander(category, expanded=True):

        for word, description in words.items():

            checked = st.checkbox(
                f"**{word}** — {description}",
                key=f"keyword_{word}"
            )

            if checked:
                selected_words.append(word)


# ==========================================
# 8. 선택 단어 개수 확인
# ==========================================

word_count = len(selected_words)

col1, col2 = st.columns(2)

with col1:
    st.metric(
        "선택한 핵심 단어",
        f"{word_count}개"
    )

with col2:
    st.metric(
        "선택 가능한 개수",
        "5~20개"
    )

if word_count < 5:
    st.warning(f"핵심 단어를 {5 - word_count}개 더 선택하세요.")

elif word_count > 20:
    st.error(f"핵심 단어를 {word_count - 20}개 줄여주세요.")

else:
    st.success("핵심 단어 선택이 완료되었습니다! 🎉")


# ==========================================
# 9. 소감문 생성
# ==========================================

st.divider()
st.subheader("✨ 4. AI 소감문 만들기")

if st.button(
    "✨ 소감문 생성하기",
    type="primary",
    use_container_width=True
):

    if not education_name.strip():
        st.error("교육명을 입력해주세요.")

    elif word_count < 5 or word_count > 20:
        st.error("핵심 단어를 5개 이상 20개 이하로 선택해주세요.")

    else:
        try:
            with st.spinner("AI가 소감문을 작성하고 있습니다... ✍️"):

                result = generate_review(
                    client,
                    education_name,
                    target_length,
                    selected_words,
                    personal_review
                )

                st.session_state["generated_review"] = result

            st.success("소감문 작성이 완료되었습니다! 🎉")

        except Exception as e:
            st.error(f"소감문 생성 중 오류가 발생했습니다: {e}")


# ==========================================
# 10. 생성 결과 표시 및 수정
# ==========================================

if "generated_review" in st.session_state:

    st.divider()
    st.subheader("📖 5. 완성된 소감문")

    st.write(
        "아래 내용을 직접 수정하거나 필요한 부분을 다듬어 보세요."
    )

    # 직접 수정할 수 있는 입력창
    edited_review = st.text_area(
        "소감문 수정하기",
        value=st.session_state["generated_review"],
        height=350,
        key="edited_review"
    )

    # 실시간 글자 수
    current_length = len(edited_review)

    st.metric(
        "현재 소감문 글자 수 (공백 포함)",
        f"{current_length}자",
        delta=f"{current_length - target_length:+}자"
    )

    if current_length == target_length:
        st.success("목표 글자 수와 정확히 일치합니다! 🎯")
    else:
        st.caption(
            f"목표 글자 수: {target_length}자 / "
            f"현재 글자 수: {current_length}자"
        )

    # 복사 기능
    st.markdown("### 📋 소감문 복사하기")

    st.code(
        edited_review,
        language=None
    )

    # TXT 다운로드
    st.download_button(
        label="📥 소감문 TXT 다운로드",
        data=edited_review,
        file_name="소감문.txt",
        mime="text/plain",
        use_container_width=True
    )

    # 다시 작성
    if st.button(
        "🔄 같은 조건으로 다시 작성하기",
        use_container_width=True
    ):

        try:
            with st.spinner("새로운 소감문을 작성하고 있습니다..."):

                new_result = generate_review(
                    client,
                    education_name,
                    target_length,
                    selected_words,
                    personal_review
                )

                st.session_state["generated_review"] = new_result
                st.session_state["edited_review"] = new_result

            st.rerun()

        except Exception as e:
            st.error(f"다시 작성하는 중 오류가 발생했습니다: {e}")


# ==========================================
# 11. 하단 안내
# ==========================================

st.divider()

st.caption(
    "💡 AI가 작성한 소감문은 실제 경험과 다른 내용이 포함될 수 있으므로 "
    "생성 결과를 확인하고 자신의 경험에 맞게 수정해 주세요."
)

st.caption("Powered by Google Gemini AI ✨")

