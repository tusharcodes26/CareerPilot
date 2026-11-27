import json
from pathlib import Path

from app.core.database import SessionLocal
from app.services.search_service import semantic_job_search


DATASET_PATH = (
    Path(__file__).parent / "search_cases.json"
)

TOP_K = 3


def precision_at_k(
    retrieved: list[int],
    relevant: set[int],
    k: int
) -> float:

    top_k = retrieved[:k]

    if not top_k:
        return 0.0

    relevant_found = sum(
        job_id in relevant
        for job_id in top_k
    )

    return relevant_found / k


def recall_at_k(
    retrieved: list[int],
    relevant: set[int],
    k: int
) -> float:

    if not relevant:
        return 0.0

    top_k = retrieved[:k]

    relevant_found = sum(
        job_id in relevant
        for job_id in top_k
    )

    return relevant_found / len(relevant)


def hit_rate_at_k(
    retrieved: list[int],
    relevant: set[int],
    k: int
) -> float:

    top_k = retrieved[:k]

    return float(
        any(
            job_id in relevant
            for job_id in top_k
        )
    )


def reciprocal_rank(
    retrieved: list[int],
    relevant: set[int]
) -> float:

    for rank, job_id in enumerate(
        retrieved,
        start=1
    ):
        if job_id in relevant:
            return 1 / rank

    return 0.0


def run_evaluation():

    with open(
        DATASET_PATH,
        "r",
        encoding="utf-8"
    ) as file:
        cases = json.load(file)

    db = SessionLocal()

    precision_scores = []
    recall_scores = []
    hit_scores = []
    reciprocal_scores = []

    try:

        print("\n=== CAREERPILOT SEARCH EVALUATION ===\n")

        for case in cases:

            results = semantic_job_search(
                db=db,
                search_query=case["query"],
                limit=TOP_K
            )

            retrieved = [
                result["id"]
                for result in results
            ]

            relevant = set(
                case["relevant_job_ids"]
            )

            precision = precision_at_k(
                retrieved,
                relevant,
                TOP_K
            )

            recall = recall_at_k(
                retrieved,
                relevant,
                TOP_K
            )

            hit_rate = hit_rate_at_k(
                retrieved,
                relevant,
                TOP_K
            )

            rr = reciprocal_rank(
                retrieved,
                relevant
            )

            precision_scores.append(precision)
            recall_scores.append(recall)
            hit_scores.append(hit_rate)
            reciprocal_scores.append(rr)

            print(f"Query: {case['query']}")
            print(f"Expected: {sorted(relevant)}")
            print(f"Retrieved: {retrieved}")

            print(
                f"Precision@{TOP_K}: "
                f"{precision:.2f}"
            )

            print(
                f"Recall@{TOP_K}: "
                f"{recall:.2f}"
            )

            print(
                f"Hit Rate@{TOP_K}: "
                f"{hit_rate:.2f}"
            )

            print(
                f"Reciprocal Rank: "
                f"{rr:.2f}"
            )

            print("-" * 60)

        total = len(cases)

        print("\n=== FINAL METRICS ===")

        print(
            f"Mean Precision@{TOP_K}: "
            f"{sum(precision_scores) / total:.3f}"
        )

        print(
            f"Mean Recall@{TOP_K}: "
            f"{sum(recall_scores) / total:.3f}"
        )

        print(
            f"Hit Rate@{TOP_K}: "
            f"{sum(hit_scores) / total:.3f}"
        )

        print(
            "MRR: "
            f"{sum(reciprocal_scores) / total:.3f}"
        )

    finally:
        db.close()


if __name__ == "__main__":
    run_evaluation()