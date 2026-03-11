import time
from langsmith import traceable
from langsmith.run_helpers import get_current_run_tree


def start_timer():
    return time.perf_counter()


def end_timer(start):
    return round((time.perf_counter() - start) * 1000, 2)


def record_metrics(answer, businesses, usage, latency):
    run = get_current_run_tree()

    if not run:
        return

    grounding = grounding_score(answer, businesses)

    run.metadata = {
        **(run.metadata or {}),
        "latency_ms": latency,
        "tokens": usage.get("total_tokens", 0),
        "cost_estimate": usage.get("cost", 0),
        "grounding_score": grounding,
    }


def grounding_score(answer, businesses):
    """
    simple grounding score
    checks if business names appear in answer
    """

    if not businesses:
        return 0.0

    names = [b["name"].lower() for b in businesses if "name" in b]

    hits = 0
    for name in names:
        if name in answer.lower():
            hits += 1

    return round(hits / max(len(names), 1), 3)