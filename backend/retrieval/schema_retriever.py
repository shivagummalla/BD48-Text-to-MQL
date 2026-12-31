import re
from collections import Counter, defaultdict
from datetime import datetime
from decimal import Decimal

from bson import ObjectId
from pymongo import MongoClient

from backend.config import MONGODB_URI


class SchemaRetriever:
    def __init__(self, sample_size=100):
        self.client = MongoClient(
            MONGODB_URI,
            serverSelectionTimeoutMS=5000,
        )
        self.sample_size = sample_size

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

    def _database(self, database_id):
        available = set(self.client.list_database_names())
        if database_id in available:
            return self.client[database_id]

        prefixed_name = f"spider_{database_id}"
        if prefixed_name in available:
            return self.client[prefixed_name]

        raise ValueError(f"Database not found: {database_id}")

    @staticmethod
    def _value_type(value):
        if value is None:
            return "null"
        if isinstance(value, bool):
            return "boolean"
        if isinstance(value, int):
            return "integer"
        if isinstance(value, float):
            return "float"
        if isinstance(value, Decimal):
            return "decimal"
        if isinstance(value, str):
            return "string"
        if isinstance(value, datetime):
            return "datetime"
        if isinstance(value, ObjectId):
            return "objectId"
        if isinstance(value, dict):
            return "object"
        if isinstance(value, list):
            return "array"
        return type(value).__name__

    def _inspect_document(self, document, prefix="", depth=0):
        if depth > 5:
            return []

        fields = []
        for name, value in document.items():
            path = f"{prefix}.{name}" if prefix else name
            fields.append((path, self._value_type(value), value))

            if isinstance(value, dict):
                fields.extend(self._inspect_document(value, path, depth + 1))
            elif isinstance(value, list):
                for item in value[:5]:
                    if isinstance(item, dict):
                        fields.extend(self._inspect_document(item, path, depth + 1))

        return fields

    def _sample_collection(self, collection):
        documents = list(
            collection.find({}, {"_id": 0}).limit(self.sample_size)
        )
        type_counts = defaultdict(Counter)
        samples = defaultdict(list)
        present = Counter()

        for document in documents:
            paths_in_document = set()
            for path, value_type, value in self._inspect_document(document):
                type_counts[path][value_type] += 1
                paths_in_document.add(path)

                sample = str(value) if isinstance(
                    value, (ObjectId, datetime, Decimal)
                ) else value
                if isinstance(sample, (dict, list)):
                    sample = self._safe_sample(sample)
                if sample not in samples[path] and len(samples[path]) < 3:
                    samples[path].append(sample)

            present.update(paths_in_document)

        fields = []
        count = len(documents)
        for path in sorted(type_counts):
            fields.append({
                "column": path,
                "type": " | ".join(sorted(type_counts[path])),
                "types": dict(type_counts[path]),
                "samples": samples[path],
                "present_in_sample": present[path],
                "missing_in_sample": count - present[path],
            })

        return fields

    @classmethod
    def _safe_sample(cls, value, depth=0):
        if depth > 3:
            return "..."
        if isinstance(value, dict):
            return {
                str(key): cls._safe_sample(item, depth + 1)
                for key, item in list(value.items())[:5]
            }
        if isinstance(value, list):
            return [cls._safe_sample(item, depth + 1) for item in value[:3]]
        if isinstance(value, (ObjectId, datetime, Decimal)):
            return str(value)
        if value is None or isinstance(value, (str, int, float, bool)):
            return value
        return str(value)

    def retrieve(self, question, database_id, top_k=5):
        database = self._database(database_id)
        question_tokens = self.tokenize(question)
        results = []

        for collection_name in database.list_collection_names():
            columns = self._sample_collection(database[collection_name])
            for column in columns:
                column["score"] = self.score_name(
                    question_tokens,
                    column["column"],
                )

            columns.sort(key=lambda item: item["score"], reverse=True)
            table_score = self.score_name(question_tokens, collection_name)
            results.append({
                "table": collection_name,
                "score": table_score + sum(
                    column["score"] for column in columns
                ),
                "columns": columns[:top_k],
            })

        results.sort(key=lambda item: item["score"], reverse=True)
        return results[:top_k]

    def close(self):
        self.client.close()
