"""공백으로 문장을 나누고 토큰마다 고유한 ID를 붙이는 실습."""


def build_vocab(tokens: list[str]) -> dict[str, int]:
    """처음 등장한 토큰에만 0부터 차례대로 ID를 부여한다."""
    vocab: dict[str, int] = {}

    for token in tokens:
        if token not in vocab:
            # 삭제 없이 사전을 채우므로 현재 항목 수가 다음 ID가 된다.
            vocab[token] = len(vocab)

    return vocab


def main() -> None:
    sentence = "나는 정지윤을 좋아해 나는 파이썬을 좋아해"

    # 인자 없는 split()은 공백·탭·줄바꿈을 기준으로 나눈다.
    tokens = sentence.split()
    vocab = build_vocab(tokens)

    # 같은 토큰은 사전에 있는 같은 ID로 변환한다.
    token_ids = [vocab[token] for token in tokens]

    print("원문:", sentence)
    print("토큰:", tokens)
    print("사전:", vocab)
    print("토큰 ID:", token_ids)


if __name__ == "__main__":
    main()
