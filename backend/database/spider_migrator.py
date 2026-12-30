import sqlite3

from pymongo import MongoClient
from pymongo.errors import PyMongoError

from backend.config import MONGODB_URI
from backend.dataset.spider_loader import SPIDER_DIR


SPIDER_DATABASES = SPIDER_DIR / "database"


class SpiderMigrator:
    def __init__(self):
        self.client = MongoClient(
            MONGODB_URI,
            serverSelectionTimeoutMS=5000,
        )

    def migrate_database(self, database_folder):
        db_id = database_folder.name
        sqlite_file = database_folder / f"{db_id}.sqlite"

        if not sqlite_file.exists():
            print(f"SKIPPED: SQLite file missing for {db_id}")
            return

        mongo_name = f"spider_{db_id}"

        if mongo_name in self.client.list_database_names():
            print(f"SKIPPED: {mongo_name} already exists")
            return

        sqlite_connection = sqlite3.connect(
            f"file:{sqlite_file.as_posix()}?mode=ro",
            uri=True,
        )
        sqlite_connection.row_factory = sqlite3.Row
        sqlite_connection.text_factory = lambda value: (
            value.decode("utf-8", "replace")
            if isinstance(value, bytes)
            else value
        )

        try:
            mongo_db = self.client[mongo_name]

            tables = sqlite_connection.execute(
                "SELECT name FROM sqlite_master "
                "WHERE type='table' AND name NOT LIKE 'sqlite_%'"
            ).fetchall()

            for table_row in tables:
                table_name = table_row["name"]
                escaped_table_name = table_name.replace('"', '""')

                rows = sqlite_connection.execute(
                    f'SELECT * FROM "{escaped_table_name}"'
                ).fetchall()

                collection = mongo_db[table_name]
                documents = [dict(row) for row in rows]

                if documents:
                    collection.insert_many(documents)
                elif table_name not in mongo_db.list_collection_names():
                    mongo_db.create_collection(table_name)

                print(f"  {table_name}: {len(documents)} documents")

            print(f"IMPORTED: {mongo_name}")

        finally:
            sqlite_connection.close()

    def migrate_all(self):
        self.client.admin.command("ping")

        folders = sorted(
            folder for folder in SPIDER_DATABASES.iterdir()
            if folder.is_dir()
        )

        for folder in folders:
            try:
                self.migrate_database(folder)
            except (PyMongoError, sqlite3.Error, OSError, ValueError) as error:
                print(f"ERROR: {folder.name}: {error}")

        print("Migration process finished.")

    def close(self):
        self.client.close()


if __name__ == "__main__":
    migrator = SpiderMigrator()

    try:
        migrator.migrate_all()
    finally:
        migrator.close()
