from db_utils import DBManager


db = DBManager()
db.create_db()
db.seed_fake_data()


print("=== Количество вакансий по компаниям ===")
for row in db.get_companies_and_vacancies_count():
    print(row)

print("\n=== Все вакансии ===")
for row in db.get_all_vacancies():
    print(row)

print("\n=== Средняя зарплата ===")
print(db.get_avg_salary())

print("\n=== Вакансии с зарплатой выше средней ===")
for row in db.get_vacancies_with_higher_salary():
    print(row)

print("\n=== Поиск по ключевому слову 'Python' ===")
for row in db.get_vacancies_with_keyword("Python"):
    print(row)