import json

from backend.database.mql_executor import MQLExecutor
from backend.generator.mql_generator import MQLGenerator
from backend.repair.mql_repair import MQLRepair
from backend.retrieval.schema_retriever import SchemaRetriever
from backend.validator.mql_validator import MQLValidator


class RepairPipeline:
    def __init__(self):
        self.retriever = SchemaRetriever()
        self.generator = MQLGenerator(self.retriever)
        self.validator = MQLValidator()
        self.executor = MQLExecutor()
        self.repairer = MQLRepair()

    def run(self, question, database_id, max_retries=2):
        schema = self.retriever.retrieve(
            question, database_id, top_k=8
        )
        generated = self.generator.generate(question, database_id)

        history = []
        current_mql = None
        error_message = None

        for attempt in range(1, max_retries + 2):
            candidate = (
                generated
                if current_mql is None
                else json.dumps(current_mql)
            )

            valid, message, parsed = self.validator.validate(
                candidate, schema
            )

            if not valid:
                error_message = message
                history.append({
                    "attempt": attempt,
                    "stage": "validation",
                    "success": False,
                    "error": message,
                })
            else:
                current_mql = parsed
                result = self.executor.execute(
                    database_id, current_mql
                )

                history.append({
                    "attempt": attempt,
                    "stage": "execution",
                    "success": result["success"],
                    "error": result["error"],
                })

                if result["success"]:
                    return {
                        "success": True,
                        "mql": current_mql,
                        "results": result["results"],
                        "attempts": attempt,
                        "history": history,
                    }

                error_message = result["error"]

            if attempt > max_retries:
                break

            try:
                repaired = self.repairer.repair(
                    question=question,
                    failed_mql=current_mql or generated,
                    error_message=error_message,
                    schema=schema,
                )

                current_mql = repaired

                history.append({
                    "attempt": attempt,
                    "stage": "repair",
                    "success": True,
                    "error": None,
                })

            except Exception as error:
                history.append({
                    "attempt": attempt,
                    "stage": "repair",
                    "success": False,
                    "error": str(error),
                })
                break

        return {
            "success": False,
            "mql": current_mql,
            "attempts": min(max_retries + 1, len([
                item for item in history
                if item["stage"] in ("validation", "execution")
            ])),
            "history": history,
        }

    def close(self):
        self.executor.close()
        self.retriever.close()


if __name__ == "__main__":
    pipeline = RepairPipeline()

    try:
        result = pipeline.run(
            question="Show all airports",
            database_id="flight_2",
            max_retries=2,
        )

        print("\n========== BD-48 REPAIR RESULT ==========")
        print("Success:", result["success"])
        print("Attempts:", result["attempts"])
        print("MQL:", result["mql"])
        print("Result count:", len(result.get("results", [])))

        print("\nHistory:")
        for item in result["history"]:
            print(item)

    finally:
        pipeline.close()
