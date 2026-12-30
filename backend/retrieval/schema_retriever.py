import re

from backend.dataset.spider_loader import SpiderDatasetLoader


class SchemaRetriever:
    def __init__(self):
        self.schemas = SpiderDatasetLoader().load_schemas()

    def tokenize(self, text):
        return set(re.findall(r"[a-z0-9]+", text.lower()))

    def score_name(self, question_tokens, name):
        name_tokens = self.tokenize(name)
        score = 0

        for question_token in question_tokens:
            for name_token in name_tokens:
                if question_token == name_token:
                    score += 2
                elif len(question_token) >= 4 and len(name_token) >= 4:
                    if question_token in name_token or name_token in question_token:
                        score += 1

        return score

    def retrieve(self, question, database_id, top_k=5):
        schema = next(
            (item for item in self.schemas if item["db_id"] == database_id),
            None,
        )

        if schema is None:
            raise ValueError(f"Database not found: {database_id}")

        question_tokens = self.tokenize(question)
        results = []

        for table_id, table_name in enumerate(schema["table_names_original"]):
            table_score = self.score_name(question_tokens, table_name)
            columns = []

            for column_id, (owner_id, column_name) in enumerate(
                schema["column_names_original"]
            ):
                if owner_id != table_id:
                    continue

                column_score = self.score_name(question_tokens, column_name)
                columns.append({
                    "column": column_name,
                    "score": column_score,
                    "type": schema["column_types"][column_id],
                })

            columns.sort(key=lambda item: item["score"], reverse=True)

            results.append({
                "table": table_name,
                "score": table_score + sum(
                    column["score"] for column in columns
                ),
                "columns": columns[:top_k],
            })

        results.sort(key=lambda item: item["score"], reverse=True)
        return results[:top_k]


if __name__ == "__main__":
    retriever = SchemaRetriever()
    question = "Show all students and their department names"

    for table in retriever.retrieve(question, "academic"):
        print(f"\n{table['table']} | Score: {table['score']}")
        for column in table["columns"]:
            print(f"  {column['column']} ({column['type']})")
