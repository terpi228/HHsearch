from db_utils import DBManager

def menu():
    
    menu_ferst_text = '''
    выбирите нужный пункт
    1. количества вокансий от компании
    2. список вакансий с данными
    3. средние зарплаты
    4. список высокооплачиваемых вакансий
    5. список переданный по данному слову
    '''
    print(menu_ferst_text)

    user_input = input(int())
    
if __name__ == '__main__':
    menu()
