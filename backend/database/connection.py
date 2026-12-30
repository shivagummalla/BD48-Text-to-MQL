from pymongo import MongoClient
from pymongo.errors import PyMongoError

from backend.config import DATABASE_NAME, MONGODB_URI


class MongoDBConnection:
    def __init__(self):
        self.client = MongoClient(
            MONGODB_URI,
            serverSelectionTimeoutMS=3000,
        )
        self.database = self.client[DATABASE_NAME]

    def connect(self):
        try:
            self.client.admin.command("ping")
            return True, "MongoDB connection successful"
        except PyMongoError as error:
            return False, str(error)

    def get_database(self):
        return self.database

    def close(self):
        self.client.close()


mongo = MongoDBConnection()
