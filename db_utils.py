import psycopg2
from dotenv import load_dotenv 
import os
from json import load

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
        '''Загрузка временного JSON файл'''
        with open('data/fake_data.json', 'r', encoding='UTF-8') as f:
            data = load(f)
        return data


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
                print(f'Успешно обработано {len(companies)} компаний')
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
        vacancies = data['vacancies']
        
        self.clear_tables()
        self.insert_companies(companies)
        self.insert_vacancies(vacancies)




#====================Работа с таблицей==============================
    def get_companies_and_vacancies_count(self):
        pass
    def get_all_vacancies(self):
        pass
    def get_avg_salary(self):
        pass
    def get_vacancies_with_higher_salary(self):
        pass
    def get_vacancies_with_keyword(self):
        pass

if __name__ == '__main__':
    db = DBManager()
    db.create_db()           # создаём таблицы, если их нет
    db.seed_fake_data()      # заливаем тестовые данные
    
    # Теперь можно вызывать методы аналитики
    result = db.get_companies_and_vacancies_count()
    print(result)