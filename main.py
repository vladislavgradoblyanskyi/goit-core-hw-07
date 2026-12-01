from collections import UserDict
from colorama import Fore
from datetime import datetime, date, timedelta



class Field:
    def __init__(self, value):
        self.value = value

    def __str__(self):
        return str(self.value)

class Name(Field):
    def __init__(self, value):
        super().__init__(value)

        if len(self.value) >2:
            self.value = value
        else:
            raise ValueError ("Number must have at least 2 letters")
        
class Birthday(Field):
    def __init__(self, value):
        try:
            super().__init__(value)
        except ValueError:
            raise ValueError("Invalid date format. Use DD.MM.YYYY")

class Phone(Field):
    def __init__(self, value):
        super().__init__(value)

        if not self.value.isdigit() or len(self.value) != 10:
            raise ValueError("Number must have 10 digits")

class Record:
    def __init__(self, name):
        self.name = Name(name)
        self.phones = []
        self.birthday = None

    def add_phone(self,number):
        return self.phones.append(Phone(number))
    
    def add_birthday(self,birthday):
        self.birthday = Birthday(birthday)
        return self.birthday
    
    def remove_phone(self,number):
        phone = self.find_phone(number)
        if not phone:
            raise ValueError("phone not found")
        else:
            self.phones.remove(phone)

    def edit_phone(self,old_number,new_number):
        if not self.find_phone(old_number):
            raise ValueError("phone not found")
        if not new_number.isdigit() or len(new_number) != 10:
            raise ValueError("Number must have 10 digits")
        else:
            self.remove_phone(old_number)
            self.add_phone(new_number)
                

    def find_phone(self,number):
        for phone in self.phones:
            if phone.value==number:
                return phone
        return None
        
    def __str__(self):
        return f"{Fore.BLUE}Contact name:{Fore.WHITE} {self.name.value},{Fore.YELLOW} phones:{Fore.WHITE} {', '.join(p.value for p in self.phones)},\n{Fore.GREEN}Birthday:{Fore.WHITE}{self.birthday}{Fore.WHITE}"
         #magic func(for controlling its behavior on lower level)
    
# contacts_string += f"{Fore.BLUE}{name}{Fore.BLACK}: {Fore.YELLOW}{phone}\n{Fore.GREEN}Birthday:{birthday}"

class AddressBook(UserDict):
    def __init__(self):
            self.data = {}

    def find(self,name):
        return self.data.get(name)
    
    def add_record(self,record):
        self.data[record.name.value] = record
    
    def delete(self,name):
        if name in self.data:
            self.data.pop(name)
        return None
    def get_upcoming_birthdays(self, days=7):
        upcoming_birthdays = []
        today = date.today()

        for record in self.data.values():
            if not record.birthday:
                continue

            birthday = datetime.strptime(record.birthday.value,"%d.%m.%Y").date()

            try:
                birthday_this_year = birthday.replace(year=today.year)
            except ValueError:
                birthday_this_year = birthday.replace(year=today.year,day=28)

            if birthday_this_year < today:
                try:
                    birthday_this_year = birthday.replace(year=today.year + 1)
                except ValueError:
                    birthday_this_year = birthday.replace(year=today.year + 1,day=28)

            if 0 <= (birthday_this_year - today).days <= days:
                congratulation_date = adjust_for_weekend(birthday_this_year)

                upcoming_birthdays.append({
                    "name": record.name.value,
                    "congratulation_date": congratulation_date.strftime("%Y.%m.%d")
                })

        return upcoming_birthdays
    
    
    def __str__(self):
        return "\n".join(str(record) for record in self.data.values())
        #magic func(for controlling its behavior on lower level)


def adjust_for_weekend(birthday):
    if birthday.weekday() >= 5:
        return find_next_weekday(birthday, 0)

    return birthday

def find_next_weekday(start_date, weekday):
    days_ahead = weekday - start_date.weekday()

    if days_ahead <= 0:
        days_ahead += 7

    return start_date + timedelta(days=days_ahead)

def input_error(func):
    def inner(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except ValueError:
            return "name,phone number or birthday have bad value"
        except KeyError:
            return "this key doesnt exist in the object"
        except IndexError:
            return "wrong positions of arguments"
        except AttributeError:
            return "couldnt find such name"
    return inner

def show_all(book):
    return str(book)

@input_error
def add_contact(args,book):
    name,phone=args
    record = book.find(name)
    if record:
        record.add_phone(phone)
    else:
        record = Record(name)
        record.add_phone(phone)
        book.add_record(record)
    return "contact added"

@input_error
def change_contact(args,book):
    name,old_phone,new_phone=args

    record = book.find(name)
    record.edit_phone(old_phone,new_phone)

    return "contact updted"

@input_error
def show_phone(args,book):
    name=args[4]
    record = book.find(name)

    if not record:
        return "Contact not found"
    
    return ", ".join(str(phone) for phone in record.phones)

@input_error
def add_birthday(args, book):
    name,birthday = args
    record = book.find(name)
    if not record:
        return "no such contact"
    else:
        record.add_birthday(birthday)
        return "birthday added"

@input_error
def show_birthday(args, book):
    name=args[0]
    record = book.find(name)
    if not record:
        return "no such contact"
    else:
        return record.birthday

@input_error
def birthdays(book):
    birthdays = book.get_upcoming_birthdays(7)
    result = ""

    if not birthdays:
        return "No upcoming birthdays"

    for birthday in birthdays:
        result += f"{birthday['name']}: {birthday['congratulation_date']}\n"

    return result

def main():
    book = AddressBook()
    print("Welcome to the assistant bot!")
    while True:

        user_input=input("Enter a command: \n").split()

        if not user_input:
            continue

        command, *args = user_input
        command = command.strip().lower()

        if command in ["close","exit"]:
            print("Good bye!")
            break

        match command:

            case "hello":
                print("How can I help you?")
            case "all":
                print(show_all(book))
            case "add":
                print(add_contact(args,book))
            case "change":
                print(change_contact(args,book))
            case "phone":
                print(show_phone(args,book))
            case "show-birthday":
                print(show_birthday(args,book))
            case "add-birthday":
                print(add_birthday(args,book))
            case "birthdays":
                print(birthdays(book))
            case _:
                print("Invalid command.")

if __name__ == "__main__":
    main()