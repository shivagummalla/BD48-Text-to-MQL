from collections import Counter, defaultdict
from datetime import datetime
from decimal import Decimal
import json
from pathlib import Path

from bson import ObjectId


class SchemaSampler:
    def __init__(self, database, sample_size=100, max_depth=5):
        self.database = database
        self.sample_size = sample_size
        self.max_depth = max_depth

    def get_type(self, value):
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

    def safe_value(self, value):
        if isinstance(value, (ObjectId, datetime, Decimal)):
            return str(value)
        if isinstance(value, dict):
            return {
                str(key): self.safe_value(item)
                for key, item in list(value.items())[:10]
            }
        if isinstance(value, list):
            return [self.safe_value(item) for item in value[:5]]
        if isinstance(value, (str, int, float, bool)) or value is None:
            return value
        return str(value)

    def inspect_document(self, document, prefix="", depth=0):
        if depth > self.max_depth:
            return []

        fields = []
        for key, value in document.items():
            path = f"{prefix}.{key}" if prefix else key
            fields.append((path, self.get_type(value), value))

            if isinstance(value, dict):
                fields.extend(self.inspect_document(value, path, depth + 1))

            elif isinstance(value, list):
                element_types = set()
                for item in value[:5]:
                    if isinstance(item, dict):
                        fields.extend(
                            self.inspect_document(item, f"{path}[]", depth + 1)
                        )
                    else:
                        element_path = f"{path}[]"
                        item_type = self.get_type(item)
                        if item_type not in element_types:
                            fields.append((element_path, item_type, item))
                            element_types.add(item_type)

        return fields

    def sample_collection(self, collection_name):
        collection = self.database[collection_name]
        documents = list(collection.find({}).limit(self.sample_size))

        field_types = defaultdict(Counter)
        field_samples = defaultdict(list)
        field_occurrences = Counter()

        for document in documents:
            paths_in_document = set()
            for path, field_type, value in self.inspect_document(document):
                field_types[path][field_type] += 1
                paths_in_document.add(path)

                sample = self.safe_value(value)
                if sample not in field_samples[path] and len(field_samples[path]) < 5:
                    field_samples[path].append(sample)

            field_occurrences.update(paths_in_document)

        schema = {}
        document_count = len(documents)
        for path in sorted(field_types):
            present = field_occurrences[path]
            schema[path] = {
                "types": dict(field_types[path]),
                "samples": field_samples[path],
                "present_in_sample": present,
                "missing_in_sample": document_count - present,
                "sampled_documents": document_count,
            }

        return {
            "collection": collection_name,
            "sampled_documents": document_count,
            "estimated_total_documents": collection.estimated_document_count(),
            "fields": schema,
        }

    def sample_database(self):
        results = {}
        for collection_name in self.database.list_collection_names():
            results[collection_name] = self.sample_collection(collection_name)

        return {
            "database": self.database.name,
            "collections": results,
        }

    def save_schema(self, schema, output_path="data/schema.json"):
        path = Path(output_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("w", encoding="utf-8") as file:
            json.dump(schema, file, indent=4, ensure_ascii=False)

        print(f"Schema saved to {path}")
