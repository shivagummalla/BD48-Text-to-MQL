from backend.database.connection import mongo


def main():
    success, message = mongo.connect()

    if not success:
        print("MongoDB connection failed:", message)
        return

    db = mongo.get_database()

    students = [
        {
            "student_id": 101,
            "name": "Rahul",
            "age": 22,
            "department": "CSE",
            "marks": {"python": 85, "java": 90},
            "skills": ["Python", "MongoDB"],
            "active": True,
        },
        {
            "student_id": 102,
            "name": "Priya",
            "age": 21,
            "department": "AIE",
            "marks": {"python": 92, "java": 88},
            "skills": ["AI", "Python"],
            "active": True,
        },
        {
            "student_id": 103,
            "name": "Arun",
            "age": 19,
            "department": "ECE",
            "marks": {"python": 75, "java": 70},
            "skills": ["C", "Embedded Systems"],
            "active": False,
        },
        {
            "student_id": 104,
            "name": "Sneha",
            "age": 23,
            "department": "CSE",
            "marks": {"python": 95, "java": 94},
            "skills": ["Python", "AI", "SQL"],
            "active": True,
        },
        {
            "student_id": 105,
            "name": "Kiran",
            "age": 20,
            "department": "IT",
            "marks": {"python": 80, "java": 82},
            "skills": ["Java", "SQL"],
            "active": True,
        },
    ]

    collection = db["students"]

    if collection.count_documents({}) == 0:
        collection.insert_many(students)
        print("5 student records inserted successfully!")
    else:
        print("Students collection already contains data.")

    print("Total students:", collection.count_documents({}))
    mongo.close()


if __name__ == "__main__":
    main()
