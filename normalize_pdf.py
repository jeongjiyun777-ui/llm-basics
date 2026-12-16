"""PDF의 상품 행을 re로 정리하고, 사전으로 품목을 분류하는 실습."""
import json
import re
from decimal import Decimal

from read_pdf import read_pdf
from tokenizer import tokenize, count_pairs


# 왼쪽은 검색 표기, 오른쪽은 표준 상품명이다. 띄어쓰기는 검색 전에 제거한다.
WATER_NAMES = {
    "삼다수": "제주삼다수", "samdasoo": "제주삼다수",
    "백산수": "백산수", "아이시스": "아이시스", "icis": "아이시스",
    "동원샘물": "동원샘물", "스파클": "스파클", "풀무원샘물": "풀무원샘물",
    "평창수": "평창수", "몽베스트": "몽베스트", "에비앙": "에비앙", "evian": "에비앙",
    "볼빅": "볼빅", "volvic": "볼빅", "피지워터": "피지워터",
    "vossstill": "VOSS STILL", "아쿠아파나": "아쿠아파나",
    "제주용암수": "제주 용암수", "가상브랜드맑은샘": "가상브랜드 맑은샘",
    "가상샘물리필": "가상 샘물 리필",
}
CARBONATED_NAMES = {
    "트레비": "트레비", "trevi": "트레비", "씨그램": "씨그램",
    "초정탄산수": "초정 탄산수", "페리에": "페리에", "perrier": "페리에",
    "산펠레그리노": "산펠레그리노", "싱하소다워터": "싱하 소다워터",
}


def collect_rows(text: str) -> list[tuple[str, str]]:
    """행번호로 상품을 구분하고, 다음 줄의 '규격:'을 해당 상품에 붙인다."""
    rows: list[tuple[str, str]] = []
    for line in text.splitlines():
        match = re.match(r"^\s*(\d{3})\s+(.+)$", line)
        if match:
            rows.append((match.group(1), match.group(2)))
        elif rows and re.match(r"^\s*규격\s*:", line):
            number, previous = rows[-1]
            rows[-1] = (number, previous + " " + line.strip())
    return rows


def normalize_product(row_number: str, raw: str) -> dict:
    cleaned = re.sub(r"\s+", " ", raw).strip()
    cleaned = cleaned.replace("㎖", "ml").replace("ℓ", "L")

    # 포장·수량 정보가 시작하기 전까지만 상품명·규격으로 다룬다.
    product_part = re.split(
        r"\s+(?=\d+\s*병/BOX\b|\d+\s*(?:개|입|EA)\b|낱개\b|묶음\b|미기재\b)",
        cleaned, maxsplit=1, flags=re.IGNORECASE,
    )[0]
    # 규격이 다음 줄에 있으면 raw 뒤에 연결돼 있으므로 따로 가져온다.
    following_size = re.search(r"규격\s*:\s*(.+)$", cleaned)
    size_source = following_size.group(1) if following_size else product_part
    size = re.search(r"(\d[\d,]*(?:\.\d+)?)\s*(ml|l)\b", size_source, re.IGNORECASE)
    volume_ml = None
    if size:
        amount = Decimal(size.group(1).replace(",", ""))
        volume_ml = int(amount * (1000 if size.group(2).lower() == "l" else 1))

    name = re.split(r"\s*/\s*", product_part, maxsplit=1)[0].strip()
    search_name = re.sub(r"\s+", "", name).casefold()
    standard_name = name
    category = "확인 필요"
    subcategory = "미분류"

    # '물' 글자만 보고 분류하면 물티슈나 공병까지 물로 잡히므로 먼저 구분한다.
    if re.search(r"물티슈|공병|보관박스", search_name):
        category, subcategory = "비음료", "용기·포장·생활용품"
    elif re.search(r"증류수|정제수", search_name):
        category, subcategory = "물", "용도 확인 필요"
    elif re.search(r"토닉워터|혼합음료|복숭아향워터", search_name):
        category, subcategory = "음료", "향·혼합음료"
    elif re.search(r"보리차|옥수수수염차", search_name):
        category, subcategory = "음료", "차"
    else:
        for alias, canonical in CARBONATED_NAMES.items():
            if alias in search_name:
                standard_name, category, subcategory = canonical, "물", "탄산수"
                break
        else:
            if "탄산수" in search_name:
                category, subcategory = "물", "탄산수"
            else:
                for alias, canonical in WATER_NAMES.items():
                    if alias in search_name:
                        standard_name, category, subcategory = canonical, "물", "생수"
                        break

    return {
        "행번호": row_number,
        "원문": raw,
        "상품명": name,
        "표준상품명": standard_name,
        "대분류": category,
        "소분류": subcategory,
        "용량_ml": volume_ml,
        "확인필요": category == "확인 필요" or subcategory == "용도 확인 필요" or volume_ml is None,
    }


def count_review_terms(name: str) -> tuple[dict[str, int], dict[tuple[str, str], int]]:
    """상품명 안의 단어와 문자 인접 쌍 횟수를 센다. 단어 경계는 유지한다."""
    word_counts: dict[str, int] = {}
    pair_counts: dict[tuple[str, str], int] = {}
    # 기호는 구분자로 처리하고 한글·영문·숫자 표현만 모은다.
    for word in re.findall(r"[가-힣a-zA-Z0-9]+", name.casefold()):
        word_counts[word] = word_counts.get(word, 0) + 1
        for pair, count in count_pairs(tokenize(word)).items():
            pair_counts[pair] = pair_counts.get(pair, 0) + count
    return word_counts, pair_counts


def count_classified_product(product: dict, counts: dict) -> None:
    """분류별 표준상품명 등장 행수를 누적한다. 입고 수량은 세지 않는다."""
    category = (product["대분류"], product["소분류"])
    if category not in counts:
        counts[category] = {}
    name = product["표준상품명"]
    counts[category][name] = counts[category].get(name, 0) + 1


def main() -> None:
    category_counts: dict[tuple[str, str], dict[str, int]] = {}
    review_count = 0
    word_counts: dict[str, int] = {}
    pair_counts: dict[tuple[str, str], int] = {}

    for page_number, text in enumerate(read_pdf(), start=1):
        if not text:
            print(f"{page_number}페이지: 추출 가능한 텍스트 없음")
            continue
        for row_number, raw in collect_rows(text):
            product = normalize_product(row_number, raw)
            product["페이지"] = page_number
            count_classified_product(product, category_counts)
            print(json.dumps(product, ensure_ascii=False))

            if product["확인필요"]:
                review_count += 1
                words, pairs = count_review_terms(product["상품명"])
                for word, count in words.items():
                    word_counts[word] = word_counts.get(word, 0) + count
                for pair, count in pairs.items():
                    pair_counts[pair] = pair_counts.get(pair, 0) + count

    print("\n카테고리별 표준상품명 빈도 (용량·맛 통합, 확인 필요 행 포함):")
    for category, names in sorted(category_counts.items()):
        print(f"{category[0]} / {category[1]}: {sum(names.values())}행")
        for name, count in sorted(names.items(), key=lambda item: (-item[1], item[0]))[:10]:
            print(f"  {name}: {count}회")

    # 빈도 내림차순, 동률이면 글자순으로 최대 10개를 보여준다.
    top_words = sorted(word_counts.items(), key=lambda item: (-item[1], item[0]))[:10]
    top_pairs = sorted(pair_counts.items(), key=lambda item: (-item[1], item[0]))[:10]
    print(f"\n확인 필요 상품: {review_count}행")
    print("단어 빈도 TOP 10:", json.dumps(dict(top_words), ensure_ascii=False))
    print("문자 인접 쌍 TOP 10:", json.dumps(
        [{"쌍": list(pair), "횟수": count} for pair, count in top_pairs], ensure_ascii=False
    ))


if __name__ == "__main__":
    main()
