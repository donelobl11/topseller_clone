from functions.create_shop import create_shop
from functions.select_shop import select_shop
from functions.show_actions import show_actions
def main():
    while True:
        print("\nВыберите действие:")
        print("1 - Создать магазин")
        print("2 - Выбрать магазин для совершения действий")
        print("3 - Закрыть программу")

        choice = input("Введите цифру: ")

        if choice == "1":
            create_shop()
        elif choice == "2":
            num_select_shop = select_shop()
            show_actions(num_select_shop)
        elif choice == "3":
            print("Программа закрыта")
            break
        else:
            print("Неверный ввод")

main()