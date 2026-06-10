import os
import json
import psycopg2
from dotenv import load_dotenv 

class DBManager:
    

#====================Загрузка\Создание таблицы==============================
    def connect_db(self):    
        '''Подключение к базе данных'''
        
        try:
            load_dotenv()
            conn = psycopg2.connect(
                port = os.getenv('DB_PORT')
                , user = os.getenv('DB_USERNAME')
                , password = os.getenv('DB_PASSWORD')
                , database = os.getenv('DB_NAME') 
                , host  = os.getenv('DB_HOST')
            )
            return conn
        except psycopg2.OperationalError as e:
            print(f'Ошибка подключения: {e}')
            return None

    

    def create_db(self):
        '''Создание необходимых таблиц(Если их нет)'''

        conn = self.connect_db()
        if not conn:
            return
        try:
            with conn.cursor() as cur:
                cur.execute('''
                CREATE TABLE IF NOT EXISTS companies(
                company_id INTEGER PRIMARY KEY,
                name VARCHAR(255) NOT NULL,
                url TEXT,
                description TEXT                                
                );
                ''')
                cur.execute('''
                CREATE TABLE IF NOT EXISTS vacancies(
                vacancies_id INTEGER PRIMARY KEY,
                company_id INTEGER REFERENCES companies(company_id),
                title VARCHAR(255) NOT NULL,
                salary_from INTEGER,                              
                salary_to INTEGER,
                url TEXT
                );
                ''')
                conn.commit()       
                print("Таблицы созданы")
        except psycopg2.Error as e:
            print(f"Ошибка при создании таблиц: {e}")
            conn.rollback()
        finally:
            conn.close()
    

    def load_fake_data_from_json(self):
        # Поднимаемся из src в корень, затем заходим в data
        base_dir = os.path.dirname(os.path.dirname(__file__))  # корень HHsearch
        file_path = os.path.join(base_dir, 'data', 'fake_data.json')
        with open(file_path, 'r', encoding='UTF-8') as f:
            return json.load(f)
  

    def insert_companies(self, companies):
        conn = self.connect_db()
        if not conn:
            print('Нет соединения с бд')
            return
        try:
            with conn.cursor() as cur:
                for comp in companies:
                    cur.execute("""
                        INSERT INTO companies (company_id, name, url, description)
                        VALUES (%s, %s, %s, %s)
                        ON CONFLICT (company_id) DO NOTHING;
                    """, (comp['id'], comp['name'], comp.get('url', ''), comp.get('description', '')))
                conn.commit()
        except psycopg2.Error as e:
            print(f'Ошибка {e} в insert_companies')
            conn.rollback()
        finally:
            conn.close()


    def insert_vacancies(self, vacancies):
        '''Вставляет список вакансий в базу данных'''

        conn = self.connect_db()
        if not conn:
                print('Нет соединения с бд')
                return
        try:
            with conn.cursor() as cur:
                for vac in vacancies:
                    cur.execute("""
                        INSERT INTO vacancies (vacancies_id, company_id, title, salary_from, salary_to, url)
                        VALUES (%s, %s, %s, %s, %s, %s)
                        ON CONFLICT (vacancies_id) DO NOTHING;
                    """, (vac['id'], vac['company_id'], vac['title'],
                        vac.get('salary_from'), vac.get('salary_to'), vac.get('url', '')))
                conn.commit()
                print(f"Успешно вставлено {len(vacancies)} вакансий")
        except psycopg2.Error as e:
                print(f'Ошибка {e} В insert_vacancies')
                conn.rollback() 
        finally:
                conn.close()



    def clear_tables(self):            
            conn = self.connect_db()
            if not conn:
                print('Нет соединения с бд')
                return
            try:
                with conn.cursor() as cur:
                    cur.execute("TRUNCATE companies, vacancies RESTART IDENTITY CASCADE;")
                    conn.commit()                   
                    print('Таблицы очищены')
            except psycopg2.Error as e:
                print(f"Ошибка: {e}")
            finally:
                conn.close()      
            

    def seed_fake_data(self):
        """Полностью заполняет БД фейковыми данными."""
        data = self.load_fake_data_from_json()
        companies = data['companies']
        
        # Преобразуем вакансии из формата API в формат для вставки
        vacancies_list = []
        for item in data['vacancies_response']['items']:
            salary = item.get('salary')
            salary_from = salary.get('from') if salary else None
            salary_to = salary.get('to') if salary else None
            vacancies_list.append({
                'id': int(item['id']),
                'company_id': int(item['employer']['id']),
                'title': item['name'],
                'salary_from': salary_from,
                'salary_to': salary_to,
                'url': item.get('alternate_url', '')
            })
        
        self.clear_tables()
        self.insert_companies(companies)
        self.insert_vacancies(vacancies_list)



#====================Работа с таблицей==============================
    def get_companies_and_vacancies_count(self):
        """Количество вакансий по каждой компании"""
        conn = self.connect_db()
        if not conn:
            return []
        try:
            with conn.cursor() as cur:
                cur.execute("""
                    SELECT c.name, COUNT(v.vacancies_id)
                    FROM companies c
                    LEFT JOIN vacancies v USING(company_id)
                    GROUP BY c.company_id
                    ORDER BY 2 DESC
                """)
                return cur.fetchall()
        finally:
            conn.close()

    def get_all_vacancies(self):
        """Все вакансии с названием компании, зарплатой и ссылкой"""
        conn = self.connect_db()
        if not conn:
            return []
        try:
            with conn.cursor() as cur:
                cur.execute("""
                    SELECT v.title, c.name, v.salary_from, v.salary_to, v.url
                    FROM vacancies v
                    JOIN companies c USING(company_id)
                """)
                return cur.fetchall()
        finally:
            conn.close()

    def get_avg_salary(self):
        """Средняя зарплата (среднее между from и to) по всем вакансиям"""
        conn = self.connect_db()
        if not conn:
            return 0
        try:
            with conn.cursor() as cur:
                cur.execute("""
                    SELECT AVG((COALESCE(salary_from, 0) + COALESCE(salary_to, 0)) / 2.0)
                    FROM vacancies
                    WHERE salary_from IS NOT NULL OR salary_to IS NOT NULL
                """)
                return cur.fetchone()[0] or 0
        finally:
            conn.close()

    def get_vacancies_with_higher_salary(self):
        """Вакансии с зарплатой выше средней"""
        avg = self.get_avg_salary()
        conn = self.connect_db()
        if not conn:
            return []
        try:
            with conn.cursor() as cur:
                cur.execute("""
                    SELECT v.title, c.name, v.salary_from, v.salary_to, v.url
                    FROM vacancies v
                    JOIN companies c USING(company_id)
                    WHERE (COALESCE(salary_from, 0) + COALESCE(salary_to, 0)) / 2.0 > %s
                """, (avg,))
                return cur.fetchall()
        finally:
            conn.close()

    def get_vacancies_with_keyword(self, keyword):
        """Вакансии, содержащие ключевое слово в названии"""
        conn = self.connect_db()
        if not conn:
            return []
        try:
            with conn.cursor() as cur:
                cur.execute("""
                    SELECT v.title, c.name, v.salary_from, v.salary_to, v.url
                    FROM vacancies v
                    JOIN companies c USING(company_id)
                    WHERE v.title ILIKE %s
                """, (f'%{keyword}%',))
                return cur.fetchall()
        finally:
            conn.close()

if __name__ == '__main__':
    db = DBManager()
    db.create_db()
    db.seed_fake_data()
    print(db.get_all_vacancies())
    print(db.get_avg_salary())
    print(db.get_companies_and_vacancies_count())
    print(db.get_vacancies_with_keyword("разработчик"))