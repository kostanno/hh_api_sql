import psycopg2
from config import DB_NAME, DB_USER, DB_PASSWORD, DB_HOST, DB_PORT

class DBManager:
    """
    Класс для работы с базой данных.
    """

    def __init__(self):
        self.conn = psycopg2.connect(
            host=DB_HOST,
            port=DB_PORT,
            user=DB_USER,
            password=DB_PASSWORD,
            database=DB_NAME
        )
        self.cur = self.conn.cursor()

    def __del__(self):
        self.cur.close()
        self.conn.close()

    def insert_employer(self, employer_data: dict):
        """
        Вставляет данные о работодателе в таблицу employers.
        employer_data: словарь с ключами: id, name, alternate_url, description
        """
        sql = """
            INSERT INTO employers (employer_id, employer_name, employer_url, description)
            VALUES (%s, %s, %s, %s)
            ON CONFLICT (employer_id) DO NOTHING
        """
        self.cur.execute(sql, (
            employer_data.get('id'),
            employer_data.get('name'),
            employer_data.get('alternate_url'),
            employer_data.get('description')
        ))
        self.conn.commit()

    def insert_vacancy(self, vacancy_data: dict):
        """
        Вставляет данные о вакансии в таблицу vacancies.
        vacancy_data: словарь с ключами: id, name, salary, alternate_url, snippet.requirement
        """
        # Обработка зарплаты
        salary = vacancy_data.get('salary')
        salary_from = salary.get('from') if salary else None
        salary_to = salary.get('to') if salary else None
        currency = salary.get('currency') if salary else None

        sql = """
            INSERT INTO vacancies (vacancy_id, employer_id, vacancy_name, salary_from, salary_to, currency, vacancy_url, requirement)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            ON CONFLICT (vacancy_id) DO NOTHING
        """
        self.cur.execute(sql, (
            vacancy_data.get('id'),
            vacancy_data.get('employer', {}).get('id'),
            vacancy_data.get('name'),
            salary_from,
            salary_to,
            currency,
            vacancy_data.get('alternate_url'),
            vacancy_data.get('snippet', {}).get('requirement')
        ))
        self.conn.commit()

    def get_companies_and_vacancies_count(self):
        """
        Получает список всех компаний и количество вакансий у каждой компании.
        """
        sql = """
            SELECT employers.employer_name, COUNT(vacancies.vacancy_id) as vacancies_count
            FROM employers
            LEFT JOIN vacancies ON employers.employer_id = vacancies.employer_id
            GROUP BY employers.employer_id
            ORDER BY vacancies_count DESC
        """
        self.cur.execute(sql)
        return self.cur.fetchall()

    def get_all_vacancies(self):
        """
        Получает список всех вакансий с указанием названия компании, названия вакансии, зарплаты и ссылки на вакансию.
        """
        sql = """
            SELECT employers.employer_name, vacancies.vacancy_name, vacancies.salary_from, vacancies.salary_to, vacancies.currency, vacancies.vacancy_url
            FROM vacancies
            INNER JOIN employers ON vacancies.employer_id = employers.employer_id
            ORDER BY employers.employer_name
        """
        self.cur.execute(sql)
        return self.cur.fetchall()

    def get_avg_salary(self):
        """
        Получает среднюю зарплату по вакансиям (только для вакансий с указанной зарплатой в рублях).
        """
        sql = """
            SELECT AVG((salary_from + salary_to) / 2) as avg_salary
            FROM vacancies
            WHERE currency = 'RUR' AND salary_from IS NOT NULL AND salary_to IS NOT NULL
        """
        self.cur.execute(sql)
        result = self.cur.fetchone()[0]
        return round(result, 2) if result else 0

    def get_vacancies_with_higher_salary(self):
        """
        Получает список всех вакансий, у которых зарплата выше средней по всем вакансиям.
        """
        avg_salary = self.get_avg_salary()
        sql = """
            SELECT employers.employer_name, vacancies.vacancy_name, vacancies.salary_from, vacancies.salary_to, vacancies.currency, vacancies.vacancy_url
            FROM vacancies
            INNER JOIN employers ON vacancies.employer_id = employers.employer_id
            WHERE currency = 'RUR' AND (salary_from + salary_to) / 2 > %s
            ORDER BY (salary_from + salary_to) / 2 DESC
        """
        self.cur.execute(sql, (avg_salary,))
        return self.cur.fetchall()

    def get_vacancies_with_keyword(self, keyword: str):
        """
        Получает список всех вакансий, в названии которых содержатся переданные в метод слова.
        """
        sql = """
            SELECT employers.employer_name, vacancies.vacancy_name, vacancies.salary_from, vacancies.salary_to, vacancies.currency, vacancies.vacancy_url
            FROM vacancies
            INNER JOIN employers ON vacancies.employer_id = employers.employer_id
            WHERE vacancy_name ILIKE %s
            ORDER BY employers.employer_name
        """
        self.cur.execute(sql, ('%' + keyword + '%',))
        return self.cur.fetchall()