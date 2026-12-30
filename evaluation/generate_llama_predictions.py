import csv
import json
import sys
import time
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
ROOT = PROJECT.parent
sys.path.insert(0, str(PROJECT))

import os
os.environ["OLLAMA_MODEL"] = "llama3.2:3b"

from backend.repair.repair_pipeline import RepairPipeline
from backend.generator.mql_to_shell import to_mongo_shell

DATASET = ROOT / "docspider" / "docspider_ground_truth_dataset" / "dev.json"
OUTPUT = PROJECT / "evaluation" / "results" / "docspider_llama_predictions.tsv"


def save_predictions(predictions):
    with OUTPUT.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=["query_id", "pred_nosql"],
            delimiter="\t",
        )
        writer.writeheader()
        writer.writerows(predictions)


def main():
    with DATASET.open("r", encoding="utf-8") as file:
        questions = json.load(file)

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)

    predictions = []
    completed_ids = set()

    if OUTPUT.exists():
        with OUTPUT.open("r", newline="", encoding="utf-8") as file:
            for row in csv.DictReader(file, delimiter="\t"):
                predictions.append(row)
                completed_ids.add(int(row["query_id"]))

    print(f"Already saved: {len(completed_ids)}")
    print(f"Total questions: {len(questions)}")

    pipeline = RepairPipeline()
    failures = []

    start_time = time.time()

    try:
        for index, item in enumerate(questions, start=1):
            query_id = item["question_id"]

            if query_id in completed_ids:
                continue

            try:
                started = time.perf_counter()
                result = pipeline.run(
                    item["question"],
                    item["db_id"],
                    max_retries=1,
                )
                elapsed = time.perf_counter() - started

                mql = result.get("mql")

                if isinstance(mql, str):
                    mql = json.loads(mql)

                if not isinstance(mql, dict):
                    raise ValueError("Invalid MQL")

                shell_query = to_mongo_shell(mql)

                predictions.append({
                    "query_id": query_id,
                    "pred_nosql": shell_query,
                })

                completed_ids.add(query_id)
                save_predictions(predictions)

                elapsed_time = time.time() - start_time
                print(
                    f"[{index}/{len(questions)}] OK: {query_id} "
                    f"| {elapsed:.1f}s | Saved: {len(predictions)}",
                    flush=True,
                )

            except Exception as error:
                failures.append((query_id, str(error)))
                print(
                    f"[{index}/{len(questions)}] FAILED: {query_id} - {error}",
                    flush=True,
                )

    except KeyboardInterrupt:
        print("\nInterrupted. Saved predictions are preserved.")

    finally:
        save_predictions(predictions)
        pipeline.close()

    print(f"\nPredictions saved: {OUTPUT}")
    print(f"Successful: {len(predictions)}")
    print(f"Failed this run: {len(failures)}")


if __name__ == "__main__":
    main()
