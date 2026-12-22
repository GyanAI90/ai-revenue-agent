from sqlalchemy import text

from app.database.connection import engine


def test_connection():
    with engine.connect() as connection:
        result = connection.execute(text("SELECT version()"))
        version = result.fetchone()

        print("\nPostgreSQL connection successful!")
        print("Database version:")
        print(version[0])


if __name__ == "__main__":
    test_connection()