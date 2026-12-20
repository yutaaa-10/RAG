from pathlib import Path
from .file_loader import load_index
from .indexer import tokenize
from math import log1p
from .models import MinimalSource, MinimalSearchResults, StudentSearchResults
from typing import Any


def search_bm25(
    query: str,
    index_data: dict[str, Any],
    k: int,
) -> list[int]:

    query_tokens = tokenize(query)
    if not query_tokens:
        raise SystemExit("Query contains no searchable tokens.")

    chunk_lengths = index_data["chunk_lengths"]
    total_chunks = len(chunk_lengths)
    if total_chunks == 0:
        raise SystemExit("The index contains no chunks.")

    average_chunk_length = sum(chunk_lengths) / total_chunks
    postings = index_data["postings"]
    scores: dict[int, float] = {}

    k1 = 1.2
    b = 0.75

    # queryの書くtokenを見ていく
    for token in dict.fromkeys(query_tokens):
        token_postings = postings.get(token, {})
        document_frequency = len(token_postings)
        if document_frequency == 0:
            continue

        # そのtokenが全チャンクの中でどのくらい珍しいか、その点数ずつにスコアを保存する、そのチャンクに何個あるかは関係ない
        idf = log1p(
            (total_chunks - document_frequency + 0.5)
            / (document_frequency + 0.5)
        )

        # tokenがあるチャンクを一つづつ見ていって、そのチャンクの合計値を出す
        for chunk_id, term_frequency in token_postings.items():
            index_id = int(chunk_id)
            chunk_length = chunk_lengths[index_id]
            # このチャンクが平均と比べてtoken数が多いかどうか。長いチャンクほど多くの語が入るため調整用。
            length_factor = 1 - b + b * chunk_length / average_chunk_length

            # 1tokenが今のチャンクに何点与えるか
            # idf(その単語の珍しさ) / term_frequency(このチャンクでの出現回数)
            term_score = idf * (
                term_frequency * (k1 + 1)
                / (term_frequency + k1 * length_factor)
            )
            scores[index_id] = scores.get(index_id, 0.0) + term_score

    # 候補になったチャンクの中で一番スコアが高いチャンクが選ばれる
    top_ids = sorted(
        scores,
        key=lambda index_id: (-scores[index_id], index_id),
    )[:k]

    return top_ids


def model_validation(
    question_id: str,
    query: str,
    top_ids: list[int],
    index_data: dict[str, Any],
) -> MinimalSearchResults:
    sources = index_data["sources"]
    # k個分のsourceをモデル検証してまとめる　
    retrieved_sources: list[MinimalSource] = []
    for index_id in top_ids:
        source = MinimalSource.model_validate(sources[index_id])
        retrieved_sources.append(source)

    # MinimalSearchResultsの形に検証してまとめる
    result = MinimalSearchResults(
        question_id=question_id,
        question=query,
        retrieved_sources=retrieved_sources,
    )
    return result


def search_index(
    query: str = "",
    k: int = 5,
    save_path: str = "data/output/search_results/single_query.json"
) -> None:

    index_path = Path("data/processed/index.json")
    index_data = load_index(index_path)

    top_ids = search_bm25(query, index_data, k)
    result = model_validation("q1", query, top_ids, index_data)

    # StudentSearchResultsの形にしてまとめて、最後にjson形式にdumpする
    output = StudentSearchResults(search_results=[result], k=k)
    data = output.model_dump_json(indent=4)
    output_path = Path(save_path)

    try:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        with output_path.open("w", encoding="utf-8") as file:
            file.write(data)
    except FileNotFoundError:
        raise SystemExit("File is not open")
