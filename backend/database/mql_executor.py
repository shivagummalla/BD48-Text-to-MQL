from pymongo import MongoClient
from pymongo.errors import PyMongoError

from backend.config import MONGODB_URI


class MQLExecutor:
    def __init__(self):
        self.client = MongoClient(
            MONGODB_URI,
            serverSelectionTimeoutMS=5000,
        )

    def execute(self, database_id, mql):
        try:
            database_names = set(self.client.list_database_names())

            if database_id in database_names:
                db = self.client[database_id]
            elif f"spider_{database_id}" in database_names:
                db = self.client[f"spider_{database_id}"]
            else:
                raise ValueError(f"Database not found: {database_id}")

            collection_name = mql["collection"]
            operation = mql["operation"]
            query = mql["query"]

            if collection_name not in db.list_collection_names():
                return {
                    "success": False,
                    "error": f"Collection not found: {collection_name}",
                    "results": [],
                }

            collection = db[collection_name]

            if operation == "find":
                results = list(collection.find(query).limit(100))
            elif operation == "aggregate":
                results = list(collection.aggregate(query))
            else:
                return {
                    "success": False,
                    "error": "Unsupported operation",
                    "results": [],
                }

            return {
                "success": True,
                "error": None,
                "results": results,
            }

        except (PyMongoError, KeyError, TypeError, ValueError) as error:
            return {
                "success": False,
                "error": str(error),
                "results": [],
            }

    def close(self):
        self.client.close()


if __name__ == "__main__":
    executor = MQLExecutor()

    try:
        sample_query = {
            "collection": "author",
            "operation": "find",
            "query": {},
        }

        result = executor.execute("academic", sample_query)

        print("Success:", result["success"])
        print("Error:", result["error"])
        print("Result count:", len(result["results"]))

    finally:
        executor.close()
