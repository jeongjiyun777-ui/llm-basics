from pathlib import Path
import re

import pdfplumber


PDF_PATH = Path(__file__).resolve().parent / "samples" / "물류_물종류_비정형_연습자료.pdf"


def read_pdf(path: Path = PDF_PATH) -> list[str]:
    """모든 페이지의 원문을 반환한다. 이미지 페이지는 빈 문자열로 남긴다."""
    with pdfplumber.open(path) as pdf:
        return [page.extract_text() or "" for page in pdf.pages]


if __name__ == "__main__":
    pages = read_pdf()
    print(f"전체 페이지: {len(pages)}")

    for page_number, text in enumerate(pages, start=1):
        print(f"\n--- {page_number}페이지 ---")
        if text:
            # 화면에 출력할 때만 ml 표기를 통일한다. 원문 반환값은 유지한다.
            text = re.sub(
                r"(\d[\d,]*(?:\.\d+)?)[ \t]*(?:ml|㎖)",
                r"\1ml",
                text,
                flags=re.IGNORECASE,
            )
        print(text if text else "여기가 끝입니다.")
