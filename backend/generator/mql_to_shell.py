import json


def to_mongo_shell(mql: dict) -> str:
    collection = mql.get("collection")
    operation = mql.get("operation")
    query = mql.get("query", {})

    if not collection or not isinstance(collection, str):
        raise ValueError("Invalid or missing collection")

    collection_ref = f"db.getCollection({json.dumps(collection)})"

    if operation == "find":
        if not isinstance(query, dict):
            raise ValueError("Find query must be a dictionary")

        projection = mql.get("projection")
        args = json.dumps(query)

        if projection is not None:
            args += ", " + json.dumps(projection)

        command = f"{collection_ref}.find({args})"

        sort = mql.get("sort")
        if sort:
            command += f".sort({json.dumps(sort)})"

        limit = mql.get("limit")
        if limit:
            command += f".limit({int(limit)})"

        skip = mql.get("skip")
        if skip:
            command += f".skip({int(skip)})"

        return command

    if operation == "aggregate":
        if not isinstance(query, list):
            raise ValueError("Aggregate query must be a list")

        return f"{collection_ref}.aggregate({json.dumps(query)})"

    raise ValueError(f"Unsupported operation: {operation}")
