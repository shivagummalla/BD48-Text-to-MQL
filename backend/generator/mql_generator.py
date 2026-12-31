import json

from backend.generator.ollama_client import llm
from backend.retrieval.schema_retriever import SchemaRetriever


class MQLGenerator:
    def __init__(self, retriever=None):
        self.retriever = retriever or SchemaRetriever()
        self._owns_retriever = retriever is None

    def close(self):
        if self._owns_retriever:
            self.retriever.close()

    def build_prompt(self, question, database_id):
        retrieved_schema = self.retriever.retrieve(
            question=question,
            database_id=database_id,
            top_k=8,
        )

        schema_text = json.dumps(retrieved_schema, indent=2)

        prompt = f"""
You are an expert MongoDB query engineer.

Convert the natural language question into an accurate MongoDB query.

DATABASE: {database_id}

AVAILABLE COLLECTIONS AND FIELDS:
{schema_text}

QUESTION:
{question}

IMPORTANT QUERY GENERATION RULES:

1. Select the correct collection from the available schema.
2. Use only fields present in that collection.
3. Understand the complete intent of the question.
4. Never return an empty find query when the question requests
   filtering, sorting, projection, aggregation or limiting.
5. Use find for normal document retrieval.
6. Use aggregate for calculations, grouping and multi-stage operations.
7. Use projection when the question requests specific fields.
8. Use sort for ascending or descending order.
9. Use limit when the question asks for the first, youngest,
   oldest, highest, lowest or a specific number of records.
10. Use $match, $group, $project, $sort and $limit appropriately.
11. Use $lookup when a join between collections is required.
12. Do not invent collection names or field names.

OUTPUT FORMAT:

Return ONLY one valid JSON object.
Do not include Markdown or explanations.

For a find query, use:
{{
  "collection": "singer",
  "operation": "find",
  "query": {{}},
  "projection": {{
    "Name": 1,
    "Country": 1,
    "Age": 1
  }},
  "sort": {{
    "Age": -1
  }}
}}

For a filtered find query, use:
{{
  "collection": "singer",
  "operation": "find",
  "query": {{
    "Country": "France"
  }}
}}

For an aggregation query, use:
{{
  "collection": "singer",
  "operation": "aggregate",
  "query": [
    {{
      "$match": {{
        "Country": "France"
      }}
    }},
    {{
      "$group": {{
        "_id": null,
        "avgAge": {{"$avg": "$Age"}},
        "minAge": {{"$min": "$Age"}},
        "maxAge": {{"$max": "$Age"}}
      }}
    }}
  ]
}}

For a youngest singer query, use:
{{
  "collection": "singer",
  "operation": "find",
  "query": {{}},
  "projection": {{
    "Song_Name": 1,
    "Song_release_year": 1
  }},
  "sort": {{
    "Age": 1
  }},
  "limit": 1
}}

Return the query that answers the actual question.
Do not blindly copy the examples.
"""

        return prompt

    def generate(self, question, database_id):
        prompt = self.build_prompt(question, database_id)
        return llm.generate(prompt)


if __name__ == "__main__":
    generator = MQLGenerator()

    result = generator.generate(
        question="Show all students",
        database_id="academic",
    )

    print("\nGenerated MQL:")
    print(result)
