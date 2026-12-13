"""문장을 문자 단위로 나누고 토큰마다 고유한 ID를 붙이는 실습."""


def build_vocab(tokens: list[str]) -> dict[str, int]:
    """처음 등장한 토큰에만 0부터 차례대로 ID를 부여한다."""
    vocab: dict[str, int] = {}

    for token in tokens:
        if token not in vocab:
            vocab[token] = len(vocab)

    return vocab


def count_pairs(tokens: list[str]) -> dict[tuple[str, str], int]:
    """이웃한 두 토큰을 튜플로 묶고 등장 횟수를 센다. 공백도 포함한다."""
    pair_counts: dict[tuple[str, str], int] = {}

    # 마지막 토큰은 오른쪽 이웃이 없으므로 바로 앞까지만 순회한다.
    for i in range(len(tokens) - 1):
        pair = (tokens[i], tokens[i + 1])
        pair_counts[pair] = pair_counts.get(pair, 0) + 1

    return pair_counts


def main() -> None:
    sentence = "나는 정지윤을 좋아해 나는 파이썬을 좋아해"

    tokens = list(sentence)
    pair_counts = count_pairs(tokens)
    vocab = build_vocab(tokens)

    token_ids = [vocab[token] for token in tokens]

    print("원문:", sentence)
    print("토큰:", tokens)
    print("사전:", vocab)
    print("토큰 ID:", token_ids)
    print("인접 쌍 빈도:", pair_counts)


if __name__ == "__main__":
    main()
