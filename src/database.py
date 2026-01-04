import psycopg2
from config import DB_NAME, DB_USER, DB_PASSWORD, DB_HOST, DB_PORT

def create_database():
    """
    Создание базы данных и таблиц для проекта.
    """
    conn = psycopg2.connect(
        host=DB_HOST,
        port=DB_PORT,
        user=DB_USER,
        password=DB_PASSWORD,
        database="database_1"
    )
    conn.autocommit = True

    conn = psycopg2.connect(
        host=DB_HOST,
        port=DB_PORT,
        user=DB_USER,
        password=DB_PASSWORD,
        database=DB_NAME
    )
    conn.autocommit = True
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS employers (
            employer_id INTEGER PRIMARY KEY,
            employer_name VARCHAR(255) NOT NULL,
            employer_url VARCHAR(255),
            description TEXT
        )
    """)


    cur.execute("""
        CREATE TABLE IF NOT EXISTS vacancies (
            vacancy_id INTEGER PRIMARY KEY,
            employer_id INTEGER REFERENCES employers(employer_id) ON DELETE CASCADE,
            vacancy_name VARCHAR(255) NOT NULL,
            salary_from INTEGER,
            salary_to INTEGER,
            currency VARCHAR(10),
            vacancy_url VARCHAR(255),
            requirement TEXT
        )
    """)

    cur.close()
    conn.close()

    print(f"База данных {DB_NAME} проверка.")
