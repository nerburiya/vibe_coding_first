import requests
import json
import logging
from flask import Flask, render_template, request, jsonify

app = Flask(__name__, template_folder="../templates", static_folder="../static")
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

API_KEY = "3fbc67e750c34c5593bc07498c76bc64"
SCHOOL_INFO_URL = "https://open.neis.go.kr/hub/schoolInfo"
MEAL_INFO_URL = "https://open.neis.go.kr/hub/mealServiceDietInfo"


def get_school_info(school_name: str, location: str) -> tuple[str, str] | None:
    """학교 이름과 지역으로 시도교육청코드와 행정표준코드를 조회한다."""
    params = {
        "KEY": API_KEY,
        "Type": "json",
        "pIndex": 1,
        "pSize": 100,
        "SCHUL_NM": school_name,
        "LCTN_SC_NM": location,
    }
    try:
        response = requests.get(SCHOOL_INFO_URL, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()

        if "schoolInfo" not in data:
            logger.warning("학교 정보를 찾을 수 없습니다: %s %s", location, school_name)
            return None

        row = data["schoolInfo"][1]["row"][0]
        office_code = row["ATPT_OFCDC_SC_CODE"]
        school_code = row["SD_SCHUL_CODE"]
        return office_code, school_code

    except (KeyError, IndexError):
        logger.warning("학교 데이터 파싱 실패: %s %s", location, school_name)
        return None
    except requests.RequestException as e:
        logger.error("학교 정보 API 요청 실패: %s", e)
        return None


def get_meal_menu(office_code: str, school_code: str, date: str) -> list[str] | None:
    """시도교육청코드, 행정표준코드, 날짜로 급식 메뉴를 조회한다."""
    params = {
        "KEY": API_KEY,
        "Type": "json",
        "pIndex": 1,
        "pSize": 100,
        "ATPT_OFCDC_SC_CODE": office_code,
        "SD_SCHUL_CODE": school_code,
        "MLSV_YMD": date,
    }
    try:
        response = requests.get(MEAL_INFO_URL, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()

        if "mealServiceDietInfo" not in data:
            logger.info("해당 날짜의 급식 정보가 없습니다: %s", date)
            return None

        menu_raw = data["mealServiceDietInfo"][1]["row"][0]["DDISH_NM"]
        menu_items = menu_raw.split("<br/>")
        # 알레르기 번호 제거 (예: "쌀밥 (1.2.5.6)")
        cleaned = [item.strip().split(" (")[0].strip() for item in menu_items if item.strip()]
        return cleaned

    except (KeyError, IndexError):
        logger.info("급식 데이터 파싱 실패 (해당 날짜 데이터 없음): %s", date)
        return None
    except requests.RequestException as e:
        logger.error("급식 정보 API 요청 실패: %s", e)
        return None


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/meal", methods=["GET"])
def meal():
    school_name = request.args.get("school_name", "").strip()
    location = request.args.get("location", "").strip()
    date = request.args.get("date", "").strip().replace("-", "")

    if not school_name or not location or not date:
        return jsonify({"error": "학교명, 지역, 날짜를 모두 입력해주세요."}), 400

    school_info = get_school_info(school_name, location)
    if school_info is None:
        return jsonify({"error": f"'{location}' 지역에서 '{school_name}'을(를) 찾을 수 없습니다."}), 404

    office_code, school_code = school_info
    menu = get_meal_menu(office_code, school_code, date)

    if menu is None:
        return jsonify({"error": "해당 날짜의 급식 정보가 없습니다."}), 404

    return jsonify({"menu": menu, "date": date, "school": school_name})


if __name__ == "__main__":
    import os
    port = int(os.environ.get("PORT", 5000))
    app.run(debug=False, host="0.0.0.0", port=port)
