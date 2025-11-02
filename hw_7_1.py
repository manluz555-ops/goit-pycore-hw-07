import re
from datetime import datetime, timedelta
from collections import UserDict

# Декоратор для обробки помилок
def input_error(func):
    def wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except KeyError:
            return "Контакт не знайдено."
        except ValueError as e:
            return f"Помилка: {e}"
        except IndexError:
            return "Недостатньо аргументів. Спробуйте ще раз."
    return wrapper

# Базове поле
class Field:
    def __init__(self, value):
        self.value = value

    def __str__(self):
        return str(self.value)

class Name(Field):
    pass

class Phone(Field):
    def __init__(self, value):
        digits = re.sub(r"\D", "", value)
        if digits.startswith("380") and len(digits) == 12:
            digits = digits[-10:]
        if len(digits) != 10:
            raise ValueError("Номер телефону має містити рівно 10 цифр.")
        self.raw = digits
        super().__init__(self.format())

    def format(self):
        return f"{self.raw[:3]}-{self.raw[3:6]}-{self.raw[6:]}"

class Birthday(Field):
    def __init__(self, value):
        try:
            self.date = datetime.strptime(value, "%d.%m.%Y")
            super().__init__(self.date.strftime("%d.%m.%Y"))
        except ValueError:
            raise ValueError("Невірний формат дати. Використовуйте DD.MM.YYYY.")

class Record:
    def __init__(self, name):
        self.name = Name(name)
        self.phones = []
        self.birthday = None

    def add_phone(self, phone):
        self.phones.append(Phone(phone))

    def change_phone(self, old, new):
        for i, p in enumerate(self.phones):
            if p.raw == re.sub(r"\D", "", old)[-10:]:
                self.phones[i] = Phone(new)
                return "Номер оновлено."
        return "Старий номер не знайдено."

    def add_birthday(self, date):
        self.birthday = Birthday(date)
        return "День народження додано."

    def __str__(self):
        phones = ", ".join(str(p) for p in self.phones)
        bday = f", День народження: {self.birthday}" if self.birthday else ""
        return f"{self.name.value}: {phones}{bday}"

class AddressBook(UserDict):
    def add_record(self, record):
        self.data[record.name.value] = record
        return "Контакт додано."

    def find(self, name):
        return self.data.get(name)

    def get_upcoming_birthdays(self):
        today = datetime.today().date()
        next_week = today + timedelta(days=7)
        result = []

        for record in self.data.values():
            if record.birthday:
                bday = record.birthday.date.date().replace(year=today.year)
                if today <= bday <= next_week:
                    result.append(f"{record.name.value}: {bday.strftime('%d.%m.%Y')}")
        return result

# Парсинг вводу
def parse_input(user_input):
    parts = user_input.strip().split()
    command = parts[0].lower()
    args = parts[1:]
    return command, args

# Команди
@input_error
def add_contact(args, book):
    name, phone = args
    record = book.find(name)
    if not record:
        record = Record(name)
        book.add_record(record)
    record.add_phone(phone)
    return "Контакт додано або оновлено."

@input_error
def change_contact(args, book):
    name, old, new = args
    record = book.find(name)
    return record.change_phone(old, new)

@input_error
def show_phone(args, book):
    name = args[0]
    record = book.find(name)
    return str(record)

@input_error
def add_birthday(args, book):
    name, date = args
    record = book.find(name)
    return record.add_birthday(date)

@input_error
def show_birthday(args, book):
    name = args[0]
    record = book.find(name)
    if record and record.birthday:
        return f"{name}: {record.birthday}"
    return "День народження не вказано."

def show_all(book):
    if not book.data:
        return "Адресна книга порожня."
    return "\n".join(str(record) for record in book.data.values())

def birthdays(book):
    upcoming = book.get_upcoming_birthdays()
    return "\n".join(upcoming) if upcoming else "Немає днів народження цього тижня."

# Основна функція
def main():
    book = AddressBook()
    print("✨ Вітаю! Це ваша адресна книга ✨")
    print("Вводьте команду та аргументи одним рядком. Наприклад: add Kirill 0671234567")
    print("\n📋 Доступні команди:")
    print("  add [ім'я] [телефон] — додати новий контакт або номер до існуючого")
    print("  change [ім'я] [старий] [новий] — змінити номер телефону")
    print("  phone [ім'я] — показати телефони контакту")
    print("  add-birthday [ім'я] [DD.MM.YYYY] — додати день народження")
    print("  show-birthday [ім'я] — показати день народження")
    print("  birthdays — показати, кого привітати цього тижня")
    print("  all — показати всі контакти")
    print("  hello — привітатись з ботом")
    print("  exit або close — завершити роботу\n")

    while True:
        user_input = input("🔹 Введіть команду: ").strip()
        if not user_input:
            continue

        command, args = parse_input(user_input)

        if command in ["exit", "close"]:
            print("👋 До зустрічі! Гарного дня!")
            break
        elif command == "hello":
            print("😊 Привіт! Чим можу допомогти? Оберіть команду зі списку вище.")
        elif command == "add":
            print(add_contact(args, book))
        elif command == "change":
            print(change_contact(args, book))
        elif command == "phone":
            print(show_phone(args, book))
        elif command == "add-birthday":
            print(add_birthday(args, book))
        elif command == "show-birthday":
            print(show_birthday(args, book))
        elif command == "birthdays":
            print(birthdays(book))
        elif command == "all":
            print(show_all(book))
        else:
            print("⚠️ Невідома команда. Введіть 'hello' для підказки або скористайтесь списком вище.")

if __name__ == "__main__":
    main()
