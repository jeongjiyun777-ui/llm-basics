"""공백 분리 → 단어별 문자 분리 → 쌍 합산 → 한 번 병합 실습."""


def tokenize(word: str) -> list[str]:
    tokens = list(word)
    return tokens


def build_vocab(tokens: list[str]) -> dict[str, int]:
    vocab: dict[str, int] = {}
    for token in tokens:
        if token not in vocab:
            vocab[token] = len(vocab)
    return vocab


def count_pairs(tokens: list[str]) -> dict[tuple[str, str], int]:
    pair_counts: dict[tuple[str, str], int] = {}
    for i in range(len(tokens) - 1):
        pair = (tokens[i], tokens[i + 1])
        pair_counts[pair] = pair_counts.get(pair, 0) + 1
    return pair_counts


def select_pair(pair_counts: dict[tuple[str, str], int]):
    if not pair_counts:
        return None
    best_pair = max(pair_counts, key=pair_counts.get)
    return best_pair


def check_content(original: list[str], merged: list[str]) -> None:
    """병합 전후의 글자와 순서를 전체 비교 한 번으로 확인한다."""
    assert "".join(original) == "".join(merged), "문자가 누락되거나 중복됐습니다."
    # 검사 함수는 결과를 바꾸지 않는다. 조건 위반 시 AssertionError가 발생한다.
    return None


def merge_pair(tokens: list[str], pair: tuple[str, str]) -> list[str]:
    """선택한 쌍을 병합한 뒤 전체 내용을 한 번 검사한다.

    토큰 길이가 일정하면 병합 O(n) + 전체 검사 O(n) = O(n)이다.
    내용 보존 검사는 병합 경계 전체의 정확성을 보장하지는 않는다.
    """
    merged: list[str] = []
    i = 0

    while i < len(tokens):
        previous_i = i
        if i + 1 < len(tokens) and (tokens[i], tokens[i + 1]) == pair:
            merged.append(tokens[i] + tokens[i + 1])
            i += 2
        else:
            merged.append(tokens[i])
            i += 1

        # 반복 중에는 위치와 진행 여부만 가볍게 검사한다.
        assert 0 <= i <= len(tokens), "처리 위치가 범위를 벗어났습니다."
        assert i > previous_i, "처리 위치가 앞으로 이동하지 않았습니다."

    assert i == len(tokens), "처리하지 않은 토큰이 남았습니다."
    # 전체 비교는 while 밖에서 딱 한 번 수행한다.
    check_content(tokens, merged)
    return merged


def encode(tokens: list[str], vocab: dict[str, int]) -> list[int]:
    token_ids: list[int] = []
    for token in tokens:
        token_ids.append(vocab[token])
    return token_ids


def find_and_print_token(tokens: list[str], target: str) -> int:
    """첫 번째 일치 위치를 한 번 찾고, 저장한 위치로 토큰을 출력한다."""
    position = -1

    # 처음 위치를 찾는 검색: 최악 O(n).
    for i, token in enumerate(tokens):
        if token == target:
            position = i
            break

    if position == -1:
        print("찾는 토큰이 없습니다:", target)
        return position

    # 저장된 위치로 원소를 꺼내는 접근: O(1). 출력 비용은 별개다.
    found_token = tokens[position]
    print("찾은 위치:", position)
    print("찾은 토큰:", found_token)
    return position


def main() -> None:
    sentence = "나는 정지윤을 좋아해 나는 파이썬을 좋아해"
    words = sentence.split()

    word_tokens: list[list[str]] = []
    pair_counts: dict[tuple[str, str], int] = {}
    tokens: list[str] = []

    for word in words:
        current_tokens = tokenize(word)
        word_tokens.append(current_tokens)
        tokens.extend(current_tokens)

        current_counts = count_pairs(current_tokens)
        for pair, count in current_counts.items():
            pair_counts[pair] = pair_counts.get(pair, 0) + count

    vocab = build_vocab(tokens)
    token_ids = encode(tokens, vocab)
    best_pair = select_pair(pair_counts)

    merged_words: list[list[str]] = []
    merged_tokens: list[str] = []
    for current_tokens in word_tokens:
        if best_pair is None:
            merged = current_tokens.copy()
        else:
            merged = merge_pair(current_tokens, best_pair)
        merged_words.append(merged)
        merged_tokens.extend(merged)

    merged_vocab = build_vocab(merged_tokens)
    merged_ids = encode(merged_tokens, merged_vocab)

    print("원문:", sentence)
    print("공백 기준 단어:", words)
    print("단어별 문자 토큰:", word_tokens)
    print("사전:", vocab)
    print("토큰 ID:", token_ids)
    print("단어 내부 인접 쌍 빈도 합계:", pair_counts)
    print("선택한 쌍:", best_pair)
    print("한 번 병합한 단어별 토큰:", merged_words)
    print("병합 후 사전:", merged_vocab)
    print("병합 후 ID:", merged_ids)

    # 병합이 끝난 뒤 검색한다. 리스트가 바뀌면 이 위치는 다시 찾아야 한다.
    position = find_and_print_token(merged_tokens, "정")
    return None


if __name__ == "__main__":
    main()
