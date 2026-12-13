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


def merge_pair(tokens: list[str], pair: tuple[str, str]) -> list[str]:
    merged: list[str] = []
    i = 0

    while i < len(tokens):
        if i + 1 < len(tokens) and (tokens[i], tokens[i + 1]) == pair:
            merged.append(tokens[i] + tokens[i + 1])
            i += 2
        else:
            merged.append(tokens[i])
            i += 1

    return merged


def encode(tokens: list[str], vocab: dict[str, int]) -> list[int]:
    token_ids: list[int] = []
    for token in tokens:
        token_ids.append(vocab[token])
    return token_ids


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
    return None


if __name__ == "__main__":
    main()
