from backend.database.connection import mongo
from backend.schema.sampler import SchemaSampler


def main():
    print("\n------ BD-48 SCHEMA SAMPLER ------\n")

    success, message = mongo.connect()
    if not success:
        print("MongoDB connection failed:", message)
        return

    try:
        database = mongo.get_database()
        print("Database:", database.name)

        sampler = SchemaSampler(
            database=database,
            sample_size=100,
            max_depth=5,
        )
        schema = sampler.sample_database()

        print("\nCollections discovered:")
        for name, details in schema["collections"].items():
            print(f"\nCollection: {name}")
            print("Documents sampled:", details["sampled_documents"])
            print("Fields discovered:", len(details["fields"]))

            for field, info in details["fields"].items():
                types = ", ".join(info["types"])
                print(f"  {field}: {types}")

        sampler.save_schema(schema)
        print("\nSCHEMA SAMPLING COMPLETED!")

    except Exception as error:
        print("Schema sampling failed:", error)

    finally:
        mongo.close()


if __name__ == "__main__":
    main()
