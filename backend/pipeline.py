from backend.generator.mql_generator import MQLGenerator
from backend.retrieval.schema_retriever import SchemaRetriever
from backend.validator.mql_validator import MQLValidator


class TextToMQLPipeline:
    def __init__(self):
        self.generator = MQLGenerator()
        self.retriever = SchemaRetriever()
        self.validator = MQLValidator()

    def run(self, question, database_id):
        print("\n[1] Retrieving schema...")
        schema = self.retriever.retrieve(
            question,
            database_id,
            top_k=8,
        )

        print("[2] Generating MQL...")
        generated = self.generator.generate(question, database_id)

        print("[3] Validating MQL...")
        valid, message, parsed = self.validator.validate(generated, schema)

        return {
            "question": question,
            "generated_mql": generated,
            "valid": valid,
            "validation_message": message,
            "parsed_query": parsed,
        }


if __name__ == "__main__":
    pipeline = TextToMQLPipeline()
    result = pipeline.run(
        question="Show all authors",
        database_id="academic",
    )

    print("\n------ BD-48 RESULT ------")
    for key, value in result.items():
        print(f"{key}: {value}")
