class Account:
    def __init__(self, name, balance = 0):
        self.__account_name = name
        self.__account_balance = balance
        self.set_balance(self.__account_balance)

    def deposit(self, amount):
        if amount <= 0:
            return False
        else:
            self.__account_balance += amount
            return True

    def withdraw(self, amount):
        balance = self.get_balance()
        if amount <= 0 or amount > balance:
            return False
        else:
            self.__account_balance -= amount
            return True

    def get_balance(self):
        return self.__account_balance

    def get_name(self):
        return self.__account_name

    def set_balance(self, value):
        if value < 0:
            self.__account_balance = 0
        else:
            self.__account_balance = value

    def set_name(self, value):
        self.__account_name = value

    def __str__(self): # for testing, not needed
        return f"Account name = {self.get_name()}, Account balance = {self.get_balance():.2f}"