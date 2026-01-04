from src.database  import create_database
from src.api_hh import HeadHunterAPI
from src.db_manager import DBManager

def fill_database(api, db):
    """
    Заполняет базу данных данными о работодателях и вакансиях.
    """
    employers_data = api.get_all_employers()
    for emp in employers_data:
        db.insert_employer(emp)
    print(f"Добавлено {len(employers_data)} работодателей.")
    vacancies_data = api.get_all_vacancies()
    for vac in vacancies_data:
        db.insert_vacancy(vac)
    print(f"Добавлено {len(vacancies_data)} вакансий.")

def user_interaction(db):
    """
    Функция для взаимодействия с пользователем.
    """
    while True:
        print("\nВыберите действие:")
        print("1. Получить список всех компаний и количество вакансий у каждой компании")
        print("2. Получить список всех вакансий с указанием названия компании, названия вакансии, зарплаты и ссылки на вакансию")
        print("3. Получить среднюю зарплату по вакансиям")
        print("4. Получить список всех вакансий, у которых зарплата выше средней по всем вакансиям")
        print("5. Получить список всех вакансий, в названии которых содержатся указанные слова")
        print("0. Выйти")

        choice = input("Введите номер действия: ")

        if choice == "1":
            companies = db.get_companies_and_vacancies_count()
            for company, count in companies:
                print(f"{company}: {count} вакансий")

        elif choice == "2":
            vacancies = db.get_all_vacancies()
            for company, title, salary_from, salary_to, currency, url in vacancies:
                salary_str = "не указана"
                if salary_from and salary_to:
                    salary_str = f"{salary_from} - {salary_to} {currency}"
                elif salary_from:
                    salary_str = f"от {salary_from} {currency}"
                elif salary_to:
                    salary_str = f"до {salary_to} {currency}"
                print(f"Компания: {company}, Вакансия: {title}, Зарплата: {salary_str}, Ссылка: {url}")

        elif choice == "3":
            avg_salary = db.get_avg_salary()
            print(f"Средняя зарплата по вакансиям (в рублях): {avg_salary}")

        elif choice == "4":
            vacancies = db.get_vacancies_with_higher_salary()
            if vacancies:
                for company, title, salary_from, salary_to, currency, url in vacancies:
                    salary_str = f"{salary_from} - {salary_to} {currency}" if salary_from and salary_to else "не указана"
                    print(f"Компания: {company}, Вакансия: {title}, Зарплата: {salary_str}, Ссылка: {url}")
            else:
                print("Нет вакансий с зарплатой выше средней.")

        elif choice == "5":
            keyword = input("Введите ключевое слово для поиска в названиях вакансий: ")
            vacancies = db.get_vacancies_with_keyword(keyword)
            if vacancies:
                for company, title, salary_from, salary_to, currency, url in vacancies:
                    salary_str = "не указана"
                    if salary_from and salary_to:
                        salary_str = f"{salary_from} - {salary_to} {currency}"
                    elif salary_from:
                        salary_str = f"от {salary_from} {currency}"
                    elif salary_to:
                        salary_str = f"до {salary_to} {currency}"
                    print(f"Компания: {company}, Вакансия: {title}, Зарплата: {salary_str}, Ссылка: {url}")
            else:
                print("Нет вакансий с таким ключевым словом.")

        elif choice == "0":
            print("Выход из программы.")
            break

        else:
            print("Неверный ввод. Пожалуйста, выберите номер из списка.")

def main():
    create_database()
    api = HeadHunterAPI()
    db = DBManager()
    fill_database(api, db)
    user_interaction(db)

if __name__ == "__main__":
    main()