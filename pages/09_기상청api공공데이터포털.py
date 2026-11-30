
import streamlit as st
import requests
import pandas as pd
import math
from datetime import datetime, timedelta
from urllib.parse import unquote
from zoneinfo import ZoneInfo

# ==========================================
# 1. 기본 설정
# ==========================================

st.set_page_config(
    page_title="오늘의 날씨",
    page_icon="🌤️",
    layout="wide"
)

KST = ZoneInfo("Asia/Seoul")
NOW = datetime.now(KST)

KMA_KEY = unquote(st.secrets["kma_api"])

KMA_URL = (
    "https://apis.data.go.kr/1360000/"
    "VilageFcstInfoService_2.0"
)

AIR_URL = (
    "https://apis.data.go.kr/B552584/"
    "ArpltnInforInqireSvc"
)

# ==========================================
# 2. 디자인
# ==========================================

st.markdown("""
<style>
.stApp {
    background: linear-gradient(
        135deg,
        #F5F8FF,
        #FDF5FA,
        #F4FAF8
    );
}

.main .block-container {
    max-width: 1200px;
    padding-top: 2rem;
}

.weather-card {
    background: rgba(255,255,255,0.88);
    border-radius: 22px;
    padding: 22px;
    box-shadow: 0 5px 20px rgba(100,120,160,0.08);
    border: 1px solid #E9EDF5;
    margin-bottom: 12px;
}

.weather-number {
    font-size: 48px;
    font-weight: 800;
    color: #465A83;
}

.weather-label {
    font-size: 15px;
    color: #8491A8;
}

.small-weather {
    font-size: 27px;
    font-weight: bold;
    color: #536A8C;
}

h1, h2, h3 {
    color: #536A8C !important;
}

[data-testid="stMetric"] {
    background: white;
    padding: 16px;
    border-radius: 15px;
    border: 1px solid #E9EDF5;
}

div[data-baseweb="select"] {
    border-radius: 12px;
}
</style>
""", unsafe_allow_html=True)

# ==========================================
# 3. 지역 목록
# ==========================================

REGIONS = {
    "서울특별시": [
        "종로구", "중구", "용산구", "성동구", "광진구",
        "동대문구", "중랑구", "성북구", "강북구", "도봉구",
        "노원구", "은평구", "서대문구", "마포구", "양천구",
        "강서구", "구로구", "금천구", "영등포구", "동작구",
        "관악구", "서초구", "강남구", "송파구", "강동구"
    ],
    "부산광역시": [
        "중구", "서구", "동구", "영도구", "부산진구",
        "동래구", "남구", "북구", "해운대구", "사하구",
        "금정구", "강서구", "연제구", "수영구", "사상구",
        "기장군"
    ],
    "대구광역시": [
        "중구", "동구", "서구", "남구", "북구",
        "수성구", "달서구", "달성군", "군위군"
    ],
    "인천광역시": [
        "중구", "동구", "미추홀구", "연수구", "남동구",
        "부평구", "계양구", "서구", "강화군", "옹진군"
    ],
    "광주광역시": [
        "동구", "서구", "남구", "북구", "광산구"
    ],
    "대전광역시": [
        "동구", "중구", "서구", "유성구", "대덕구"
    ],
    "울산광역시": [
        "중구", "남구", "동구", "북구", "울주군"
    ],
    "세종특별자치시": ["세종시"],
    "경기도": [
        "수원시", "성남시", "의정부시", "안양시", "부천시",
        "광명시", "평택시", "동두천시", "안산시", "고양시",
        "과천시", "구리시", "남양주시", "오산시", "시흥시",
        "군포시", "의왕시", "하남시", "용인시", "파주시",
        "이천시", "안성시", "김포시", "화성시", "광주시",
        "양주시", "포천시", "여주시", "연천군", "가평군",
        "양평군"
    ],
    "강원특별자치도": [
        "춘천시", "원주시", "강릉시", "동해시", "태백시",
        "속초시", "삼척시", "홍천군", "횡성군", "영월군",
        "평창군", "정선군", "철원군", "화천군", "양구군",
        "인제군", "고성군", "양양군"
    ],
    "충청북도": [
        "청주시", "충주시", "제천시", "보은군", "옥천군",
        "영동군", "증평군", "진천군", "괴산군", "음성군",
        "단양군"
    ],
    "충청남도": [
        "천안시", "공주시", "보령시", "아산시", "서산시",
        "논산시", "계룡시", "당진시", "금산군", "부여군",
        "서천군", "청양군", "홍성군", "예산군", "태안군"
    ],
    "전북특별자치도": [
        "전주시", "군산시", "익산시", "정읍시", "남원시",
        "김제시", "완주군", "진안군", "무주군", "장수군",
        "임실군", "순창군", "고창군", "부안군"
    ],
    "전라남도": [
        "목포시", "여수시", "순천시", "나주시", "광양시",
        "담양군", "곡성군", "구례군", "고흥군", "보성군",
        "화순군", "장흥군", "강진군", "해남군", "영암군",
        "무안군", "함평군", "영광군", "장성군", "완도군",
        "진도군", "신안군"
    ],
    "경상북도": [
        "포항시", "경주시", "김천시", "안동시", "구미시",
        "영주시", "영천시", "상주시", "문경시", "경산시",
        "의성군", "청송군", "영양군", "영덕군", "청도군",
        "고령군", "성주군", "칠곡군", "예천군", "봉화군",
        "울진군", "울릉군"
    ],
    "경상남도": [
        "창원시", "진주시", "통영시", "사천시", "김해시",
        "밀양시", "거제시", "양산시", "의령군", "함안군",
        "창녕군", "고성군", "남해군", "하동군", "산청군",
        "함양군", "거창군", "합천군"
    ],
    "제주특별자치도": [
        "제주시", "서귀포시"
    ]
}

# ==========================================
# 4. 지역 위도, 경도 검색
# ==========================================

@st.cache_data(ttl=86400)
def get_coordinates(province, district):

    query = f"{district}, {province}, South Korea"

    url = "https://nominatim.openstreetmap.org/search"

    params = {
        "q": query,
        "format": "json",
        "limit": 1,
        "countrycodes": "kr"
    }

    headers = {
        "User-Agent": "TodayWeatherStreamlitApp/1.0"
    }

    response = requests.get(
        url,
        params=params,
        headers=headers,
        timeout=15
    )

    response.raise_for_status()

    data = response.json()

    if not data:
        raise ValueError("지역 좌표를 찾을 수 없습니다.")

    return float(data[0]["lat"]), float(data[0]["lon"])


# ==========================================
# 5. 위도, 경도를 기상청 격자 좌표로 변환
# ==========================================

def convert_grid(lat, lon):

    RE = 6371.00877
    GRID = 5.0
    SLAT1 = 30.0
    SLAT2 = 60.0
    OLON = 126.0
    OLAT = 38.0
    XO = 43
    YO = 136

    DEGRAD = math.pi / 180.0

    re = RE / GRID

    slat1 = SLAT1 * DEGRAD
    slat2 = SLAT2 * DEGRAD

    olon = OLON * DEGRAD
    olat = OLAT * DEGRAD

    sn = math.log(
        math.cos(slat1) / math.cos(slat2)
    ) / math.log(
        math.tan(math.pi / 4 + slat2 / 2) /
        math.tan(math.pi / 4 + slat1 / 2)
    )

    sf = (
        math.tan(math.pi / 4 + slat1 / 2) ** sn
        * math.cos(slat1) / sn
    )

    ro = (
        re * sf /
        math.tan(math.pi / 4 + olat / 2) ** sn
    )

    ra = (
        re * sf /
        math.tan(math.pi / 4 + lat * DEGRAD / 2) ** sn
    )

    theta = lon * DEGRAD - olon

    if theta > math.pi:
        theta -= 2.0 * math.pi

    if theta < -math.pi:
        theta += 2.0 * math.pi

    theta *= sn

    nx = int(
        ra * math.sin(theta) + XO + 0.5
    )

    ny = int(
        ro - ra * math.cos(theta) + YO + 0.5
    )

    return nx, ny


# ==========================================
# 6. 기상청 API 요청
# ==========================================

def call_kma(endpoint, params):

    request_params = {
        "serviceKey": KMA_KEY,
        "pageNo": 1,
        "numOfRows": 1000,
        "dataType": "JSON",
        **params
    }

    response = requests.get(
        f"{KMA_URL}/{endpoint}",
        params=request_params,
        timeout=20
    )

    response.raise_for_status()

    result = response.json()

    header = result["response"]["header"]

    if header["resultCode"] != "00":
        raise ValueError(header["resultMsg"])

    return result["response"]["body"]["items"]["item"]


# ==========================================
# 7. 최신 예보 발표 시각 계산
# ==========================================

def get_forecast_base(now):

    hours = [2, 5, 8, 11, 14, 17, 20, 23]

    candidates = []

    for day_offset in [0, -1]:
        day = now.date() + timedelta(days=day_offset)

        for hour in hours:
            release_time = datetime(
                day.year,
                day.month,
                day.day,
                hour,
                10,
                tzinfo=KST
            )

            if release_time <= now:
                candidates.append(release_time)

    latest = max(candidates)

    return (
        latest.strftime("%Y%m%d"),
        latest.strftime("%H00")
    )


# ==========================================
# 8. 현재 실황 데이터
# ==========================================

@st.cache_data(ttl=600)
def get_current_weather(nx, ny):

    now = datetime.now(KST)

    obs_time = now.replace(
        minute=0,
        second=0,
        microsecond=0
    )

    if now.minute < 10:
        obs_time -= timedelta(hours=1)

    items = call_kma(
        "getUltraSrtNcst",
        {
            "base_date": obs_time.strftime("%Y%m%d"),
            "base_time": obs_time.strftime("%H00"),
            "nx": nx,
            "ny": ny
        }
    )

    return {
        item["category"]: float(item["obsrValue"])
        for item in items
    }


# ==========================================
# 9. 3일 예보 데이터
# ==========================================

@st.cache_data(ttl=1800)
def get_forecast(nx, ny):

    now = datetime.now(KST)

    base_date, base_time = get_forecast_base(now)

    items = call_kma(
        "getVilageFcst",
        {
            "base_date": base_date,
            "base_time": base_time,
            "nx": nx,
            "ny": ny
        }
    )

    data = {}

    for item in items:

        key = (
            item["fcstDate"],
            item["fcstTime"]
        )

        if key not in data:
            data[key] = {}

        data[key][item["category"]] = item["fcstValue"]

    return data


# ==========================================
# 10. 체감온도 계산
# ==========================================

def calculate_feels_like(temp, humidity, wind):

    # 낮은 기온에서의 체감온도 근사 계산
    if temp <= 10 and wind >= 4.8:

        feels = (
            13.12
            + 0.6215 * temp
            - 11.37 * (wind ** 0.16)
            + 0.3965 * temp * (wind ** 0.16)
        )

        return round(feels, 1)

    # 높은 기온에서의 열지수 근사 계산
    if temp >= 27:

        t = temp * 9 / 5 + 32

        hi = (
            -42.379
            + 2.04901523 * t
            + 10.14333127 * humidity
            - 0.22475541 * t * humidity
            - 0.00683783 * t * t
            - 0.05481717 * humidity * humidity
            + 0.00122874 * t * t * humidity
            + 0.00085282 * t * humidity * humidity
            - 0.00000199 * t * t * humidity * humidity
        )

        return round((hi - 32) * 5 / 9, 1)

    return round(temp, 1)


# ==========================================
# 11. 날씨 아이콘
# ==========================================

def weather_icon(sky, pty):

    if pty != "0":

        icons = {
            "1": "🌧️",
            "2": "🌨️",
            "3": "❄️",
            "4": "🌦️",
            "5": "🌧️",
            "6": "🌨️",
            "7": "❄️"
        }

        return icons.get(pty, "🌧️")

    if sky == "1":
        return "☀️"

    if sky == "3":
        return "⛅"

    if sky == "4":
        return "☁️"

    return "🌤️"


def weather_text(sky, pty):

    if pty != "0":
        return {
            "1": "비",
            "2": "비/눈",
            "3": "눈",
            "4": "소나기",
            "5": "빗방울",
            "6": "진눈깨비",
            "7": "눈날림"
        }.get(pty, "강수")

    return {
        "1": "맑음",
        "3": "구름 많음",
        "4": "흐림"
    }.get(sky, "날씨 정보")


# ==========================================
# 12. 아침, 정오, 저녁 예보 정리
# ==========================================

def get_daypart_data(forecast):

    now = datetime.now(KST)

    targets = {
        "아침": 8,
        "정오": 12,
        "저녁": 19
    }

    results = []

    for day_offset in range(3):

        day = now.date() + timedelta(days=day_offset)

        day_string = day.strftime("%Y%m%d")

        day_items = {
            hour: values
            for (date, hour), values in forecast.items()
            if date == day_string
        }

        if not day_items:
            continue

        # 오늘의 최저/최고기온
        temps = []

        for values in day_items.values():
            if "TMP" in values:
                try:
                    temps.append(float(values["TMP"]))
                except:
                    pass

        for values in day_items.values():
            for category in ["TMN", "TMX"]:
                if category in values:
                    try:
                        temps.append(float(values[category]))
                    except:
                        pass

        for part, target in targets.items():

            # 목표 시각에 가장 가까운 예보 선택
            candidates = []

            for hour, values in day_items.items():

                hour_number = int(hour[:2])

                # 이미 지난 시간은 오늘만 제외
                if day_offset == 0:
                    if datetime.strptime(
                        day_string + hour,
                        "%Y%m%d%H%M"
                    ).replace(tzinfo=KST) < now:
                        continue

                candidates.append(
                    (abs(hour_number - target), hour, values)
                )

            if not candidates:
                continue

            candidates.sort(key=lambda x: x[0])

            _, selected_hour, values = candidates[0]

            results.append({
                "날짜": day.strftime("%m월 %d일"),
                "시간": part,
                "예보시각": selected_hour,
                "기온": values.get("TMP", "-"),
                "습도": values.get("REH", "-"),
                "풍속": values.get("WSD", "-"),
                "하늘": values.get("SKY", "3"),
                "강수형태": values.get("PTY", "0"),
                "강수확률": values.get("POP", "-"),
                "강수량": values.get("PCP", "-"),
                "구름량": values.get("SKY", "-"),
                "최저기온": min(temps) if temps else None,
                "최고기온": max(temps) if temps else None
            })

    return results


# ==========================================
# 13. 에어코리아 미세먼지
# ==========================================

@st.cache_data(ttl=1800)
def get_air_quality(province, district):

    params = {
        "serviceKey": KMA_KEY,
        "returnType": "json",
        "numOfRows": 100,
        "pageNo": 1,
        "sidoName": province.replace(
            "특별자치도", ""
        ).replace(
            "특별자치시", ""
        ).replace(
            "광역시", ""
        ).replace(
            "특별시", ""
        ),
        "ver": "1.0"
    }

    response = requests.get(
        f"{AIR_URL}/getCtprvnRltmMesureDnsty",
        params=params,
        timeout=15
    )

    response.raise_for_status()

    result = response.json()

    rows = result.get("response", {}).get(
        "body", {}
    ).get("items", [])

    if not rows:
        return None

    # 해당 시군구 측정소 우선
    matched = [
        row for row in rows
        if row.get("cityName") == district
    ]

    # 해당 지역 측정소가 없으면 시도 평균으로 대체
    selected = matched if matched else rows

    def average_value(key):

        values = []

        for row in selected:
            value = row.get(key, "-")

            try:
                if value not in ["-", "", None]:
                    values.append(float(value))
            except:
                pass

        if values:
            return round(sum(values) / len(values), 1)

        return None

    return {
        "pm10": average_value("pm10Value"),
        "pm25": average_value("pm25Value"),
        "source": "시군구 측정소" if matched else "시도 측정소 평균"
    }


# ==========================================
# 14. 자외선 지수 안내
# ==========================================

def get_uv_display():

    # 기상청 단기예보 기본 API에는 자외선 지수가 없음.
    # 별도의 자외선지수 API 신청 및 연동이 필요함.

    return "별도 자외선 API 연동 필요"


# ==========================================
# 15. 메인 화면
# ==========================================

st.title("🌤️ 오늘의 날씨")
st.caption("우리 동네의 오늘 날씨와 3일 예보를 확인해 보세요!")

st.markdown("### 📍 지역 선택")

col1, col2 = st.columns(2)

with col1:
    province = st.selectbox(
        "시·도 선택",
        list(REGIONS.keys())
    )

with col2:
    district = st.selectbox(
        "시·군·구 선택",
        REGIONS[province]
    )

st.markdown("---")

# ==========================================
# 16. 날씨 정보 불러오기
# ==========================================

if st.button("🌈 날씨 확인하기", type="primary",
             use_container_width=True):

    try:

        with st.spinner("날씨 정보를 가져오는 중이에요..."):

            lat, lon = get_coordinates(
                province, district
            )

            nx, ny = convert_grid(lat, lon)

            current = get_current_weather(nx, ny)

            forecast = get_forecast(nx, ny)

            air = None

            try:
                air = get_air_quality(
                    province, district
                )
            except Exception:
                pass

            dayparts = get_daypart_data(forecast)

            st.session_state["weather_result"] = {
                "province": province,
                "district": district,
                "current": current,
                "forecast": forecast,
                "air": air,
                "dayparts": dayparts
            }

    except Exception as e:

        st.error(
            "날씨 정보를 불러오지 못했어요. "
            "API 인증키, 신청 상태, 지역 좌표 또는 "
            "기상청 API 응답을 확인해 주세요."
        )

        with st.expander("오류 상세 내용"):
            st.write(str(e))


# ==========================================
# 17. 결과 화면
# ==========================================

if "weather_result" in st.session_state:

    result = st.session_state["weather_result"]

    current = result["current"]

    dayparts = result["dayparts"]

    st.markdown("---")

    st.markdown(
        f"## 📍 {result['province']} "
        f"{result['district']}"
    )

    st.caption(
        NOW.strftime("%Y년 %m월 %d일 %H:%M 기준")
    )

    # 현재 기온
    temp = current.get("T1H", 0)
    humidity = current.get("REH", 0)
    wind = current.get("WSD", 0)

    feels = calculate_feels_like(
        temp, humidity, wind
    )

    st.markdown(
        f"""
        <div class="weather-card">
            <div class="weather-label">
                🌡️ 현재 기온
            </div>
            <div class="weather-number">
                {temp:.1f}℃
            </div>
            <div style="font-size:18px;color:#7888A0;">
                체감온도 {feels:.1f}℃
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    # 오늘 최저 / 최고 기온
    today = NOW.strftime("%Y%m%d")

    today_items = [
        values
        for (date, hour), values in result["forecast"].items()
        if date == today
    ]

    today_min = []
    today_max = []

    for item in today_items:

        if "TMN" in item:
            try:
                today_min.append(float(item["TMN"]))
            except:
                pass

        if "TMX" in item:
            try:
                today_max.append(float(item["TMX"]))
            except:
                pass

    today_temps = []

    for item in today_items:
        if "TMP" in item:
            try:
                today_temps.append(float(item["TMP"]))
            except:
                pass

    min_temp = (
        min(today_min) if today_min
        else min(today_temps) if today_temps
        else None
    )

    max_temp = (
        max(today_max) if today_max
        else max(today_temps) if today_temps
        else None
    )

    c1, c2 = st.columns(2)

    with c1:
        st.metric(
            "❄️ 오늘 최저기온",
            f"{min_temp:.1f}℃" if min_temp is not None else "-"
        )

    with c2:
        st.metric(
            "☀️ 오늘 최고기온",
            f"{max_temp:.1f}℃" if max_temp is not None else "-"
        )

    # 현재 날씨 상세
    st.markdown("### 🌿 현재 날씨 상세")

    detail1, detail2, detail3 = st.columns(3)

    with detail1:
        st.metric(
            "습도",
            f"{humidity:.0f}%"
        )

    with detail2:
        st.metric(
            "풍속",
            f"{wind:.1f} m/s"
        )

    with detail3:
        st.metric(
            "1시간 강수량",
            f"{current.get('RN1', 0)} mm"
        )

    # 미세먼지
    st.markdown("### 🍃 대기질 정보")

    air = result["air"]

    if air:

        a1, a2 = st.columns(2)

        with a1:
            st.metric(
                "미세먼지 PM10",
                f"{air['pm10']} ㎍/㎥"
                if air["pm10"] is not None else "-"
            )

        with a2:
            st.metric(
                "초미세먼지 PM2.5",
                f"{air['pm25']} ㎍/㎥"
                if air["pm25"] is not None else "-"
            )

        st.caption(
            f"자료 기준: {air['source']} "
            "(측정소 실시간 자료의 평균)"
        )

    else:
        st.info(
            "대기질 정보를 가져오지 못했어요. "
            "에어코리아 API 활용 신청 여부를 확인해 주세요."
        )

    # 자외선
    st.markdown("### ☀️ 자외선 지수")

    st.info(
        get_uv_display()
    )

    # ======================================
    # 18. 3일 예보 카드
    # ======================================

    st.markdown("---")
    st.markdown("## 🗓️ 앞으로 3일 날씨 예보")

    if dayparts:

        dates = list(dict.fromkeys(
            item["날짜"] for item in dayparts
        ))

        for date in dates:

            st.markdown(f"### 📅 {date}")

            day_data = [
                item for item in dayparts
                if item["날짜"] == date
            ]

            cols = st.columns(3)

            for index, item in enumerate(day_data):

                icon = weather_icon(
                    item["하늘"],
                    item["강수형태"]
                )

                condition = weather_text(
                    item["하늘"],
                    item["강수형태"]
                )

                with cols[index]:

                    st.markdown(
                        f"""
                        <div class="weather-card">
                            <div style="text-align:center;">
                                <div class="weather-label">
                                    {item['시간']}
                                </div>
                                <div style="font-size:42px;">
                                    {icon}
                                </div>
                                <div class="small-weather">
                                    {item['기온']}℃
                                </div>
                                <div style="color:#8491A8;">
                                    {condition}
                                </div>
                                <hr style="border-color:#EDF0F6;">
                                <div>💧 습도 {item['습도']}%</div>
                                <div>🌬️ 풍속 {item['풍속']} m/s</div>
                                <div>☔ 강수확률 {item['강수확률']}%</div>
                            </div>
                        </div>
                        """,
                        unsafe_allow_html=True
                    )

                    st.caption(
                        f"예보 기준 시각: {item['예보시각'][:2]}시"
                    )

        # ==================================
        # 19. 예보 표
        # ==================================

        st.markdown("---")
        st.markdown("## 📋 3일 상세 예보표")

        table_data = []

        for item in dayparts:

            table_data.append({
                "날짜": item["날짜"],
                "시간": item["시간"],
                "기온(℃)": item["기온"],
                "날씨": weather_text(
                    item["하늘"],
                    item["강수형태"]
                ),
                "강수확률(%)": item["강수확률"],
                "습도(%)": item["습도"],
                "풍속(m/s)": item["풍속"],
                "강수량": item["강수량"],
                "구름상태": {
                    "1": "맑음",
                    "3": "구름 많음",
                    "4": "흐림"
                }.get(item["구름량"], "-")
            })

        df = pd.DataFrame(table_data)

        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True
        )

        st.caption(
            "※ 예보는 기상청 발표 자료이며, "
            "실제 날씨와 차이가 발생할 수 있어요."
        )

    else:

        st.warning(
            "현재 조회 가능한 예보 자료가 없습니다."
        )

    st.markdown("---")

    st.caption(
        "데이터 출처: 기상청 단기예보 조회서비스 / "
        "한국환경공단 에어코리아"
    )

</>
