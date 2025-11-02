import re
from datetime import datetime, timedelta
from collections import UserDict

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

class Field:
    def __init__(self, value):
        self.value = value

    def __str__(self):
        return str(self.value)

class Name(Field):
    pass

class Phone(Field):
    def __init__(self, value):
        digits_only = re.sub(r"\D", "", value)
        if digits_only.startswith("380") and len(digits_only) == 12:
            digits_only = digits_only[-10:]
        if len(digits_only) != 10:
            raise ValueError("Номер телефону має містити рівно 10 цифр.")
        self.raw = digits_only
        super().__init__(self.format_number())

    def format_number(self):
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

    @input_error
    def add_phones(self, phone_list):
        for number in phone_list:
            self.phones.append(Phone(number))
        return "Телефони додано."

    @input_error
    def edit_phone(self, old, new):
        for i, phone in enumerate(self.phones):
            if phone.raw == re.sub(r"\D", "", old)[-10:]:
                self.phones[i] = Phone(new)
                return "Номер оновлено."
        raise KeyError("Старий номер не знайдено.")

    @input_error
    def add_birthday(self, date_str):
        self.birthday = Birthday(date_str)
        return "День народження додано."

    def __str__(self):
        phones = "; ".join(str(p) for p in self.phones)
        bday = f", День народження: {self.birthday}" if self.birthday else ""
        return f"{self.name.value}: {phones}{bday}"

class AddressBook(UserDict):
    @input_error
    def add_record(self, record):
        self.data[record.name.value] = record
        return "Контакт додано."

    @input_error
    def find(self, name):
        return self.data[name]

    @input_error
    def delete(self, name):
        del self.data[name]
        return "Контакт видалено."

    def get_upcoming_birthdays(self):
        today = datetime.today().date()
        next_week = today + timedelta(days=7)
        result = []

        for record in self.data.values():
            if record.birthday:
                bday = record.birthday.date.date().replace(year=today.year)
                if today <= bday <= next_week:
                    result.append(f"{record.name.value} ({bday.strftime('%d.%m.%Y')})")
        return result
