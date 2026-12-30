from backend.database.connection import mongo
from backend.generator.ollama_client import llm


def main():
    print("\n------ BD-48 CONNECTION TEST ------\n")

    # mongodb test
    print("[1] Testing MongoDB...")
    success, message = mongo.connect()

    if success:
        print("SUCCESS:", message)
        print("Database:", mongo.database.name)
    else:
        print("FAILED:", message)

    # ollama test
    print("\n[2] Testing Ollama...")
    success, result = llm.check_connection()

    if success:
        print("SUCCESS: Ollama is responding")
        print("Available models:")
        for model in result:
            print("-", model)
    else:
        print("FAILED:", result)

    print("\n------ TEST COMPLETE ------\n")
    mongo.close()


if __name__ == "__main__":
    main()
