import json
import re


class MQLValidator:
    ALLOWED_OPERATIONS = {"find", "aggregate"}

    def validate(self, generated_text, retrieved_schema):
        try:
            match = re.search(r"\{.*\}", generated_text, re.DOTALL)

            if not match:
                return False, "No JSON object found", None

            query = json.loads(match.group())

            if not isinstance(query, dict):
                return False, "MQL must be a JSON object", None

            required = {"collection", "operation", "query"}

            if not required.issubset(query):
                return False, "Missing required fields", None

            operation = query["operation"]
            collection = query["collection"]
            mongo_query = query["query"]

            if operation not in self.ALLOWED_OPERATIONS:
                return False, "Unsupported operation", None

            matching = [
                item for item in retrieved_schema
                if item["table"] == collection
            ]

            if not matching:
                return False, f"Unknown collection: {collection}", None

            if operation == "find":
                if not isinstance(mongo_query, dict):
                    return False, "find query must be an object", None

            if operation == "aggregate":
                if not isinstance(mongo_query, list):
                    return False, "aggregate query must be a pipeline array", None

                if not all(isinstance(stage, dict) for stage in mongo_query):
                    return False, "Invalid aggregation stage", None

            return True, "Query passed validation", query

        except (json.JSONDecodeError, TypeError, AttributeError) as error:
            return False, f"Invalid MQL: {error}", None


if __name__ == "__main__":
    validator = MQLValidator()

    schema = [{
        "table": "airports",
        "columns": [
            {"column": "AirportCode", "type": "text"},
            {"column": "AirportName", "type": "text"},
            {"column": "City", "type": "text"},
        ],
    }]

    invalid = {
        "collection": "airports",
        "operation": "find",
        "query": {"wrong_field": "India"},
    }

    valid, message, parsed = validator.validate(
        json.dumps(invalid),
        schema,
    )

    print("Valid:", valid)
    print("Message:", message)
