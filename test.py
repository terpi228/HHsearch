import requests
import sys

def get_hh_vacancies():
    url = 'https://api.hh.ru/vacancies'
    
    headers = {
        'User-Agent': 'HHParserBot/1.0 (your-email@example.com)'
    }
    
    params = {
        'text': 'Python',
        'area': 1,      # Москва
        'per_page': 5, # Количество вакансий на страницу
        'page': 0       # Номер страницы
    }
    
    try:
        response = requests.get(
            url,
            headers=headers,
            params=params,
            timeout=15
        )
        
        print(f"Статус-код: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"Найдено вакансий: {data.get('found', 0)}")
            
            for vacancy in data.get('items', [])[:2]:  # Первые 2 вакансии
                print(f"- {vacancy['name']} в {vacancy['employer']['name']}")
            return True
            
        elif response.status_code == 403:
            print("Ошибка 403: Доступ запрещён")
            print("Проверьте заголовки User-Agent и параметры запроса")
            return False
            
        else:
            print(f"Ошибка сервера: {response.status_code}")
            print(f"Ответ сервера: {response.text}")
            return False
            
    except requests.exceptions.Timeout:
        print("Таймаут: сервер не ответил в течение 15 секунд")
        return False
    except requests.exceptions.ConnectionError as e:
        print(f"Ошибка соединения: {e}")
        return False
    except Exception as e:
        print(f"Неизвестная ошибка: {e}")
        return False

if __name__ == '__main__':
    success = get_hh_vacancies()
    print(f"Результат: {success}")
