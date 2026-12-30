import argparse
import json
import unicodedata
from collections import defaultdict
from random import Random
from statistics import median, quantiles
from time import perf_counter

from backend.src.app.rag.reranking import rerank
from backend.src.app.rag.retrieval import retrieve, retrieve_hybrid
from backend.src.app.rag.schemas import SearchResult
from scripts.heliovolt_config import DEFERRED_SOURCES
from scripts.io_utils import write_json_atomic
from scripts.profile_documents import RAW_DIR


def normalize(text: str) -> str:
    text = unicodedata.normalize("NFKC", text)
    return " ".join(text.casefold().split())


def evidence_rank(
    question: dict[str, str],
    results: list[SearchResult],
) -> int | None:
    expected = normalize(question["desired_retrieved_portion"])

    if not expected:
        raise ValueError("Empty expected evidence")

    for rank, result in enumerate(results, start=1):
        if (
            result.source_path == question["source_file"]
            and expected in normalize(result.content)
        ):
            return rank

    return None


def split_dataset(
    questions: list[dict],
    seed: int = 42,
) -> tuple[list[dict], list[dict]]:
    groups = defaultdict(list)

    for question in questions:
        groups[question["source_file"]].append(question)

    rng = Random(seed)
    dev_set = []
    test_set = []

    for source in sorted(groups):
        group = sorted(groups[source], key=lambda q: q["id"])
        rng.shuffle(group)

        test_count = min(
            len(group) - 1,
            max(1, round(len(group) * 0.2)),
        )

        test_set.extend(group[:test_count])
        dev_set.extend(group[test_count:])

    return dev_set, test_set


def hit_rate(ranks: list[int | None], k: int) -> float:
    if not ranks:
        raise ValueError("No evaluation results")

    return sum(
        rank is not None and rank <= k
        for rank in ranks
    ) / len(ranks)


def mean_reciprocal_rank(
    ranks: list[int | None],
    k: int,
) -> float:
    if not ranks:
        raise ValueError("No evaluation results")

    return sum(
        1 / rank if rank is not None and rank <= k else 0
        for rank in ranks
    ) / len(ranks)


def evaluate(
    questions: list[dict],
    *,
    use_reranker: bool = False,
    use_hybrid: bool = False,
    candidate_limit: int = 20,
) -> dict:
    if not questions:
        raise ValueError("Empty evaluation dataset")

    ranks = []
    latencies = []

    retriever = retrieve_hybrid if use_hybrid else retrieve

    for index, question in enumerate(questions, start=1):
        start = perf_counter()

        results = retriever(
            question["question"],
            limit=candidate_limit,
        )

        if use_reranker:
            results = rerank(question["question"], results)

        latencies.append((perf_counter() - start) * 1000)
        ranks.append(evidence_rank(question, results))

        if index % 10 == 0 or index == len(questions):
            print(
                f"Evaluated {index}/{len(questions)}",
                flush=True,
            )

    return {
        "total_questions": len(questions),
        "hit@1": hit_rate(ranks, 1),
        "hit@3": hit_rate(ranks, 3),
        "hit@5": hit_rate(ranks, 5),
        "candidate_hit_rate": hit_rate(
            ranks, candidate_limit
        ),
        "mrr@5": mean_reciprocal_rank(ranks, 5),
        "p50_latency_ms": median(latencies),
        "p95_latency_ms": (
            quantiles(
                latencies,
                n=100,
                method="inclusive",
            )[94]
            if len(latencies) > 1
            else latencies[0]
        ),
    }


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Evaluate RAG retrieval strategies"
    )

    parser.add_argument("--hybrid", action="store_true")
    parser.add_argument("--rerank", action="store_true")

    parser.add_argument(
        "--candidates",
        type=int,
        choices=[5, 10, 15, 20],
        default=20,
    )

    parser.add_argument(
        "--split",
        choices=["dev", "test"],
        default="dev",
    )

    args = parser.parse_args()

    path = (
        RAW_DIR.parent
        / "evaluation/golden_dataset/golden_dataset_200.json"
    )

    questions = json.loads(
        path.read_text(encoding="utf-8-sig")
    )

    dev_set, test_set = split_dataset(questions)

    selected_set = (
        dev_set if args.split == "dev" else test_set
    )

    supported = [
        q for q in selected_set
        if q["source_file"] not in DEFERRED_SOURCES
        and q["type"] not in {"chart", "scanned"}
    ]

    strategy = "hybrid" if args.hybrid else "dense"

    strategy += (
        "_with_reranking"
        if args.rerank
        else "_retrieval"
    )

    print(f"Strategy: {strategy}")
    print(f"Dataset split: {args.split}")
    print(f"Candidate limit: {args.candidates}")
    print(f"Supported questions: {len(supported)}")
    print("Warming up models...", flush=True)

    retriever = retrieve_hybrid if args.hybrid else retrieve

    candidates = retriever(
        "Company overview",
        limit=args.candidates,
    )

    if args.rerank:
        rerank("Company overview", candidates)

    report = {
        "strategy": strategy,
        "split": args.split,
        "candidate_limit": args.candidates,
        "development_questions": len(dev_set),
        "held_out_questions": len(test_set),
        "split_questions": len(selected_set),
        "excluded_questions": (
            len(selected_set) - len(supported)
        ),
        **evaluate(
            supported,
            use_reranker=args.rerank,
            use_hybrid=args.hybrid,
            candidate_limit=args.candidates,
        ),
    }

    filename = (
        f"{strategy}_{args.candidates}_{args.split}.json"
    )

    output_path = RAW_DIR.parent / "evaluation" / filename

    print("\nEvaluation Report")
    print(json.dumps(report, indent=2))

    write_json_atomic(output_path, report)

    print(f"\nReport saved: {output_path}")


if __name__ == "__main__":
    main()