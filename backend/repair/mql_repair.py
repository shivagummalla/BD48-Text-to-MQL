import json
import re

from backend.generator.ollama_client import llm


class MQLRepair:
    def repair(self, question, failed_mql, error_message, schema):
        prompt = f"""
You are an expert MongoDB query repair assistant.

A MongoDB query generated from a natural-language question failed.

ORIGINAL QUESTION:
{question}

FAILED MQL:
{json.dumps(failed_mql, indent=2)}

EXECUTION ERROR:
{error_message}

AVAILABLE SCHEMA:
{json.dumps(schema, indent=2)}

TASK:
Repair the MongoDB query using the available schema.

RULES:
1. Use only available collections and fields.
2. Correct invalid field names and operators.
3. Preserve the original question's meaning.
4. Do not invent data or schema fields.
5. Return only valid JSON.
6. Use find query as an object, or use operation aggregate with query set to a pipeline array.
"""

        response = llm.generate(prompt)
        match = re.search(r"\{.*\}", response, re.DOTALL)

        if not match:
            raise ValueError("Repair model did not return valid JSON")

        repaired = json.loads(match.group())
        required = {"collection", "operation", "query"}

        if not required.issubset(repaired):
            raise ValueError("Repaired MQL is missing required fields")

        if repaired["operation"] not in {"find", "aggregate"}:
            raise ValueError("Unsupported repaired operation")

        if repaired["operation"] == "find":
            if not isinstance(repaired["query"], dict):
                raise ValueError("find query must be an object")

        if repaired["operation"] == "aggregate":
            if not isinstance(repaired["query"], list):
                raise ValueError("aggregate query must be a pipeline array")

        return repaired


if __name__ == "__main__":
    repairer = MQLRepair()

    failed_query = {
        "collection": "airports",
        "operation": "find",
        "query": {"wrong_field": "India"},
    }

    schema = [
        {
            "table": "airports",
            "columns": [
                {"column": "AirportCode", "type": "text"},
                {"column": "AirportName", "type": "text"},
                {"column": "City", "type": "text"},
            ],
        }
    ]

    repaired = repairer.repair(
        question="Find airports in India",
        failed_mql=failed_query,
        error_message="Incorrect field name",
        schema=schema,
    )

    print("Repaired MQL:")
    print(json.dumps(repaired, indent=2))
