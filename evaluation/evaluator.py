import csv
import json
import time
from pathlib import Path

from backend.dataset.spider_loader import SpiderDatasetLoader
from backend.repair.repair_pipeline import RepairPipeline


class Evaluator:
    def __init__(self):
        self.loader = SpiderDatasetLoader()
        self.pipeline = RepairPipeline()

    def evaluate(self, limit=100):
        examples = self.loader.load_dev()[:limit]
        results = []

        for index, example in enumerate(examples, start=1):
            question = example["question"]
            database_id = example["db_id"]

            print(f"\n[{index}/{len(examples)}] {question}")
            start = time.perf_counter()

            try:
                output = self.pipeline.run(
                    question=question,
                    database_id=database_id,
                    max_retries=2,
                )

                elapsed = time.perf_counter() - start
                history = output.get("history", [])

                validation_events = [
                    item for item in history
                    if item["stage"] == "validation"
                ]
                execution_events = [
                    item for item in history
                    if item["stage"] == "execution"
                ]
                repair_events = [
                    item for item in history
                    if item["stage"] == "repair"
                ]

                initial_valid = bool(history) and (
                    bool(validation_events)
                    and validation_events[0]["success"]
                    or bool(execution_events)
                    and execution_events[0]["attempt"] == 1
                )
                initial_execution_success = (
                    bool(execution_events)
                    and execution_events[0]["attempt"] == 1
                    and execution_events[0]["success"]
                )
                repair_rescued = output["success"] and not initial_execution_success

                results.append({
                    "question": question,
                    "database_id": database_id,
                    "success": output["success"],
                    "initial_validation_success": initial_valid,
                    "initial_execution_success": initial_execution_success,
                    "validation_failures": sum(
                        not item["success"] for item in validation_events
                    ),
                    "execution_failures": sum(
                        not item["success"] for item in execution_events
                    ),
                    "repair_attempts": len(repair_events),
                    "successful_repairs": sum(
                        item["success"] for item in repair_events
                    ),
                    "repair_rescued_execution": repair_rescued,
                    "attempts": output["attempts"],
                    "latency_seconds": round(elapsed, 3),
                    "generated_mql": json.dumps(
                        output.get("mql"),
                        ensure_ascii=False,
                    ),
                    "history": json.dumps(history, ensure_ascii=False),
                })

                print(
                    f"Success: {output['success']} | "
                    f"Attempts: {output['attempts']} | "
                    f"Time: {elapsed:.2f}s"
                )

            except Exception as error:
                elapsed = time.perf_counter() - start

                results.append({
                    "question": question,
                    "database_id": database_id,
                    "success": False,
                    "initial_validation_success": False,
                    "initial_execution_success": False,
                    "validation_failures": 0,
                    "execution_failures": 0,
                    "repair_attempts": 0,
                    "successful_repairs": 0,
                    "repair_rescued_execution": False,
                    "attempts": 0,
                    "latency_seconds": round(elapsed, 3),
                    "generated_mql": "",
                    "history": str(error),
                })

                print("ERROR:", error)

        self.save_results(results)
        self.print_summary(results)

    def save_results(self, results):
        output_dir = Path("evaluation/results")
        output_dir.mkdir(parents=True, exist_ok=True)

        output_file = output_dir / "evaluation_results.csv"

        if results:
            with output_file.open("w", newline="", encoding="utf-8") as file:
                writer = csv.DictWriter(file, fieldnames=results[0].keys())
                writer.writeheader()
                writer.writerows(results)

        print(f"\nResults saved to: {output_file}")

    def print_summary(self, results):
        total = len(results)

        if total == 0:
            print("No evaluation examples found.")
            return

        successful = sum(1 for result in results if result["success"])
        initial_valid = sum(
            1 for result in results if result["initial_validation_success"]
        )
        initial_execution = sum(
            1 for result in results if result["initial_execution_success"]
        )
        validation_failures = sum(
            result["validation_failures"] for result in results
        )
        execution_failures = sum(
            result["execution_failures"] for result in results
        )
        repair_attempts = sum(
            result["repair_attempts"] for result in results
        )
        successful_repairs = sum(
            result["successful_repairs"] for result in results
        )
        rescued = sum(
            1 for result in results if result["repair_rescued_execution"]
        )

        average_latency = sum(
            result["latency_seconds"] for result in results
        ) / total
        average_attempts = sum(
            result["attempts"] for result in results
        ) / total

        print("\n========== EVALUATION SUMMARY ==========")
        print("Total examples:", total)
        print("Initial validation success:", initial_valid)
        print("Initial execution success:", initial_execution)
        print("Validation failures:", validation_failures)
        print("Execution failures:", execution_failures)
        print("Repair attempts:", repair_attempts)
        print("Successful repairs:", successful_repairs)
        print("Repair-rescued executions:", rescued)
        print("Final successful executions:", successful)
        print(
            "Final execution success rate:",
            round(successful / total * 100, 2), "%"
        )
        print(
            "Initial execution success rate:",
            round(initial_execution / total * 100, 2), "%"
        )
        print("Average latency:", round(average_latency, 3), "seconds")
        print("Average attempts:", round(average_attempts, 2))


if __name__ == "__main__":
    evaluator = Evaluator()

    try:
        evaluator.evaluate(limit=100)
    finally:
        evaluator.pipeline.close()
