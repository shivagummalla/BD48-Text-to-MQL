from backend.generator.mql_to_shell import to_mongo_shell

m = {
    "collection": "singer",
    "operation": "aggregate",
    "query": [
        {"$match": {"Country": "France"}},
        {"$group": {
            "_id": None,
            "avgAge": {"$avg": "$Age"}
        }}
    ]
}

print(to_mongo_shell(m))
