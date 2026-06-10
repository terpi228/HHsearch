from src.db_utils import DBManager

class Menu:
    def __init__(self):
        self.db = DBManager()   # ← сохраняем в self

    def run(self):
        while True:
            print('''
1. Количество вакансий по компаниям
2. Все вакансии
3. Средняя зарплата
4. Вакансии с зарплатой выше средней
5. Поиск по ключевому слову
0. Выход
''')
            try:
                choice = int(input("Ваш выбор: "))
            except ValueError:
                print("Введите число!")
                continue

            if choice == 0:
                print("До свидания!")
                break
            elif choice == 1:
                result = self.db.get_companies_and_vacancies_count()
                for name, cnt in result:
                    print(f"{name}: {cnt} вакансий")
            elif choice == 2:
                result = self.db.get_all_vacancies()
                for title, company, frm, to, url in result:
                    print(f"{title} в {company} | зп: {frm}-{to} | {url}")
            elif choice == 3:
                avg = self.db.get_avg_salary()
                print(f"Средняя зарплата: {avg:.2f} руб.")
            elif choice == 4:
                result = self.db.get_vacancies_with_higher_salary()
                for title, company, frm, to, url in result:
                    print(f"{title} в {company} | зп: {frm}-{to} | {url}")
            elif choice == 5:
                keyword = input("Введите ключевое слово: ")
                result = self.db.get_vacancies_with_keyword(keyword)
                for title, company, frm, to, url in result:
                    print(f"{title} в {company} | зп: {frm}-{to} | {url}")
            else:
                print("Нет такого пункта")