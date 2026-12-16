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


def main() -> None:
    sentence = "나는 정지윤을 좋아해 나는 파이썬을 좋아해"
    word_tokens: list[list[str]] = []
    pair_counts: dict[tuple[str, str], int] = {}

    # 단어 경계를 유지해 문자와 쌍별 횟수만 준비한다.
    for word in sentence.split():
        tokens = tokenize(word)
        word_tokens.append(tokens)
        for pair, count in count_pairs(tokens).items():
            pair_counts[pair] = pair_counts.get(pair, 0) + count

    best_pair = select_pair(pair_counts)
    merged_tokens: list[str] = []
    for tokens in word_tokens:
        if best_pair is None:
            merged_tokens.extend(tokens)
        else:
            merged_tokens.extend(merge_pair(tokens, best_pair))

    # 최종 병합 결과의 사전과 ID만 한 번 만든다.
    vocab = build_vocab(merged_tokens)
    token_ids = encode(merged_tokens, vocab)

    print("병합 결과:", merged_tokens)
    print("사전:", vocab)
    print("토큰 ID:", token_ids)


if __name__ == "__main__":
    main()
