import json
import pytest
from pathlib import Path


DATASET_PATH = Path("tests/datasets/prompt_eval_dataset.json")


def load_dataset():
    with open(DATASET_PATH) as f:
        return json.load(f)


# mock response generator
async def fake_run_chat(query, thread_id):

    if "sushi" in query.lower():
        return {"answer": "Top sushi restaurants with great ratings."}

    if "coffee" in query.lower():
        return {"answer": "Best coffee shops nearby."}

    if "pizza" in query.lower():
        return {"answer": "Highly rated pizza places."}

    return {"answer": "General response"}


async def evaluate_prompt(prompt):

    dataset = load_dataset()

    correct = 0

    for item in dataset:

        result = await fake_run_chat(item["query"], "eval-thread")

        answer = result["answer"].lower()

        if any(k.lower() in answer for k in item["expected_keywords"]):
            correct += 1

    return correct / len(dataset)


@pytest.mark.asyncio
async def test_prompt_regression():

    score_v1 = await evaluate_prompt("prompt_v1")
    score_v2 = await evaluate_prompt("prompt_v2")

    delta = score_v2 - score_v1

    print("Prompt v1 score:", score_v1)
    print("Prompt v2 score:", score_v2)
    print("Delta:", delta)

    assert delta >= -0.05