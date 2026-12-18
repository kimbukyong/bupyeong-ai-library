
import pandas as pd
import requests
import re
import os

from pathlib import Path


# =====================================
# 기본 설정
# =====================================

# FILE_NAME = Path(__file__).with_name("library.xlsx")
FILE_NAME = Path(__file__).resolve().parent.parent / "library.xlsx"



API_URL = "https://www.nl.go.kr/NL/search/openApi/search.do"

API_KEY = os.getenv("NL_API_KEY", "")


# =====================================
# 공통 함수 1. 학교 장부 읽기
# =====================================

def load_library():

    return pd.read_excel(
        FILE_NAME,
        dtype=str
    ).fillna("")


# =====================================
# 공통 함수 2. HTML 태그 제거
# =====================================

def clean_text(text):

    return re.sub(r"<[^>]+>", "", str(text or ""))


# =====================================
# 공통 함수 3. ISBN 정규화
# =====================================

def normalize_isbn(isbn):

    isbn = re.sub(r"[\s-]", "", str(isbn))

    if len(isbn) == 13 and isbn.isdigit():
        return isbn

    if len(isbn) == 10 and isbn[:9].isdigit():

        number = "978" + isbn[:9]

        total = 0

        for i in range(12):

            if i % 2 == 0:
                total += int(number[i])
            else:
                total += int(number[i]) * 3

        check = (10 - total % 10) % 10

        return number + str(check)

    return ""


# =====================================
# 공통 함수 4. 국립중앙도서관 API 호출
# =====================================

def call_library_api(search_params):

    if not API_KEY:
        return {
            "ok": False,
            "error": "API 인증키가 없습니다."
        }

    params = {
        "key": API_KEY,
        "apiType": "json",
        "pageNum": 1,
        "pageSize": 20,
        "category": "도서"
    }

    params.update(search_params)

    try:

        response = requests.get(
            API_URL,
            params=params,
            timeout=15
        )

        response.raise_for_status()

        data = response.json()

        if "result" not in data:
            return {
                "ok": False,
                "error": "API 응답 확인 필요"
            }

        books = data.get("result", [])

        result = []

        for book in books:

            result.append({
                "title": clean_text(book.get("titleInfo")),
                "author": clean_text(book.get("authorInfo")),
                "isbn": book.get("isbn", ""),
                "publisher": book.get("pubInfo", ""),
                "year": book.get("pubYearInfo", ""),
                "category": book.get("kdcName1s", ""),
                "kdc": book.get("kdcCode1s", ""),
                "link": book.get("detailLink", ""),
                "cover": book.get("imageUrl", "")
            })

        return {
            "ok": True,
            "total": data.get("total", 0),
            "books": result
        }

    except requests.RequestException:

        return {
            "ok": False,
            "error": "API 연결 실패"
        }

    except (ValueError, TypeError):

        return {
            "ok": False,
            "error": "JSON 데이터 처리 실패"
        }


# =====================================
# 도구 1. 학교 도서관 검색
# =====================================

def search_school_books(keyword: str) -> list:
    """학교 도서관에서 제목, 저자, 분류로 검색합니다."""

    print("[도구 1] 학교 도서 검색:", keyword)

    if not keyword.strip():
        return []

    df = load_library()

    title = df["서명"].str.contains(
        keyword, case=False, regex=False
    )

    author = df["저자"].str.contains(
        keyword, case=False, regex=False
    )

    category = df["주제 대분류"].str.contains(
        keyword, case=False, regex=False
    )

    result = df[title | author | category]

    return result.head(30).to_dict(orient="records")


# =====================================
# 도구 2. 외부 도서 검색
# =====================================

def search_external_books(keyword: str) -> dict:
    """국립중앙도서관에서 제목으로 도서를 검색합니다."""

    print("[도구 2] 외부 도서 검색:", keyword)

    if not keyword.strip():
        return {"ok": True, "books": []}

    return call_library_api({
        "srchTarget": "title",
        "kwd": keyword
    })


# =====================================
# 도구 3. ISBN으로 도서 정보 조회
# =====================================

def get_book_info(isbn: str) -> dict:
    """ISBN으로 도서의 서지정보를 조회합니다."""

    print("[도구 3] 도서 정보 조회:", isbn)

    isbn = normalize_isbn(isbn)

    if not isbn:
        return {
            "ok": False,
            "error": "ISBN을 확인하세요."
        }

    result = call_library_api({
        "detailSearch": "true",
        "isbnOp": "isbn",
        "isbnCode": isbn
    })

    if result["ok"]:

        result["books"] = [
            book for book in result["books"]
            if normalize_isbn(book["isbn"]) == isbn
        ]

    return result


# =====================================
# 도구 4. 학교 소장 여부 확인
# =====================================

def check_school_library(isbn: str) -> dict:
    """ISBN으로 학교 도서관 소장 여부를 확인합니다."""

    print("[도구 4] 학교 소장 확인:", isbn)

    isbn = normalize_isbn(isbn)

    if not isbn:
        return {"exists": False, "books": []}

    df = load_library()

    school_isbn = df["ISBN"].apply(normalize_isbn)

    result = df[school_isbn == isbn]

    return {
        "exists": not result.empty,
        "books": result.to_dict(orient="records")
    }


# =====================================
# 도구 실행 테스트
# =====================================

if __name__ == "__main__":

    if not API_KEY:
        API_KEY = input("API 인증키: ").strip()

    print("\n[도구 1 테스트]")
    print(search_school_books("천문학"))

    print("\n[도구 2 테스트]")
    print(search_external_books("코스모스"))

    isbn = input("\n확인할 ISBN: ")

    print("\n[도구 3 테스트]")
    print(get_book_info(isbn))

    print("\n[도구 4 테스트]")
    print(check_school_library(isbn))
