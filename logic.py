import sys, csv, math
from PyQt6.QtWidgets import QLineEdit, QMainWindow
from accounts import Account
from gui import Ui_MainWindow

class Logic(QMainWindow, Ui_MainWindow):
    def __init__(self):
        super().__init__()
        self.setupUi(self)
        self.accounts = self.load_accounts_helper()
        self.current_account = None
        self.current_pin = ""
        self.pin_showed = False
        self.login_pin_input.setEchoMode(QLineEdit.EchoMode.Password)

        self.login_login_button.clicked.connect(self.login)
        self.login_register_button.clicked.connect(self.register)
        self.login_exit_button.clicked.connect(self.exit)
        
        self.menu_deposit_withdraw_button.clicked.connect(lambda : self.show_page_helper(self.money_page))
        self.menu_account_details_button.clicked.connect(lambda : self.show_page_helper(self.info_page))
        self.menu_account_details_button.clicked.connect(lambda : self.show_account_details())
        
        self.info_show_pin_button.clicked.connect(lambda : self.info_show_pin())
        self.info_back_button.clicked.connect(lambda : self.show_page_helper(self.menu_page))
        self.info_back_button.clicked.connect(lambda : self.reset_show_pin_helper())
        self.money_back_button.clicked.connect(lambda : self.show_page_helper(self.menu_page))
        self.money_back_button.clicked.connect(self.reset_messages_helper)
        self.money_deposit_button.clicked.connect(self.deposit)
        self.money_withdraw_button.clicked.connect(self.withdraw)
        self.menu_logout_button.clicked.connect(self.logout)

    def exit(self):
        sys.exit(0)
    
    # helpers
    def show_page_helper(self, page):
        self.bank_pages.setCurrentWidget(page)

    def get_login_details_helper(self):
        name = self.login_name_input.text().strip().lower()
        pin = self.login_pin_input.text()

        if name == "":
            raise ValueError("Enter a valid name.")

        if not pin.isdigit() or len(pin) != 4:
            raise ValueError("PIN must be a 4 digit number.")

        return [name, pin]
    
    def details_to_file_helper(self, name, pin, balance=0.0):
        with open("accounts.csv", "a", newline="") as account_csv_file:
            content = csv.writer(account_csv_file)
            content.writerow([name, pin, f"{balance:.2f}"])
        
    def load_accounts_helper(self):
        accounts = {}
        try:
            with open("accounts.csv", "r", newline="") as account_csv_file:
                content = csv.reader(account_csv_file)
                for row in content:
                    name, pin, balance_text = row[0], row[1], row[2]
                    
                    # try to get balance
                    try:
                        balance = float(balance_text)
                    except ValueError:
                        continue
                    accounts[name.lower()] = {
                        "account" : Account(name, balance), # so later we can access the literal class Account using the account's name
                        "pin" : pin
                    }
        except FileNotFoundError:
            pass
        
        return accounts

    def save_accounts_helper(self):
        with open("accounts.csv", "w", newline="") as account_csv_file:
            content = csv.writer(account_csv_file)
            # AI used for lines 79 - 85
            for record in self.accounts.values():
                account = record["account"]
                content.writerow([
                    account.get_name(),
                    record["pin"],
                    f"{account.get_balance():.2f}",
                ])

    def reset_show_pin_helper(self):
        self.pin_showed = False
        self.info_show_pin_button.setText("Show")

    def reset_messages_helper(self):
        self.message_deposit.setText("")
        self.message_withdraw.setText("")

    def parse_amount_helper(self, text):
        try:
            amount = float(text.strip())
        except ValueError:
            raise ValueError("Enter a valid amount.")
        if amount <= 0:
            raise ValueError("Amount must be greater than zero.")
        return round(amount, 2)

    # functions
    def register(self):
        try:
            login_details = self.get_login_details_helper()
            name = login_details[0]
            pin = login_details[1]
        except ValueError as error:
            self.login_pin_message_label.setText(str(error))
            return

        try:
            self.accounts[name.lower()]
        except KeyError:
            self.details_to_file_helper(name, pin)
            self.accounts[name.lower()] = {"account": Account(name), "pin": pin}
            
            self.login_pin_input.clear()
            self.login_name_input.clear()
            
            self.login_pin_message_label.setText("Registration successful. Please log in.")
            return

        self.login_pin_message_label.setText("That name already exists.")

    def login(self):
        # input is valid
        try:
            login_details = self.get_login_details_helper()
            name = login_details[0]
            pin = login_details[1]
        except ValueError as error:
            self.login_pin_message_label.setText(str(error))
            return
        
        # does account exist
        try:
            account_record = self.accounts[name.lower()]
        except KeyError:
            self.login_pin_message_label.setText("Your name or pin is incorrect.")
            return
        
        if account_record["pin"] != pin:
            self.login_pin_message_label.setText("Your name or pin is incorrect.")
            return

        self.current_account = account_record["account"]
        self.current_pin = account_record["pin"]
        
        self.login_pin_input.clear()
        self.login_name_input.clear()
        self.login_pin_message_label.clear()
        
        self.show_page_helper(self.menu_page)
        
    def show_account_details(self):
        self.info_name_value.setText(self.current_account.get_name())
        self.info_pin_value.setText("••••")
        self.info_balance_value.setText(f"${self.current_account.get_balance():.2f}")
        
    def info_show_pin(self):
        self.pin_showed = not self.pin_showed
        
        if not self.pin_showed:
            self.info_pin_value.setText("••••")
            self.info_show_pin_button.setText("Show")
        else:
            self.info_pin_value.setText(self.current_pin)
            self.info_show_pin_button.setText("Hide")
    
    def deposit(self):
        try:
            amount = self.parse_amount_helper(self.money_deposit_input.text())
        except ValueError as error:
            self.message_deposit.setText(str(error))
            return
        
        if not self.current_account.deposit(amount):
            self.message_deposit.setText("Deposit failed.")
            return
            
        self.save_accounts_helper()
        self.money_deposit_input.clear()
        self.message_deposit.setText(f"Deposit Successful! Updated Balance: ${self.current_account.get_balance():.2f}")
    
    def withdraw(self):
        try:
            amount = self.parse_amount_helper(self.money_withdraw_input.text())
        except ValueError as error:
            self.message_withdraw.setText(str(error))
            return

        if not self.current_account.withdraw(amount):
            self.message_withdraw.setText("Insufficient funds or invalid amount.")
            return

        self.save_accounts_helper()
        self.money_withdraw_input.clear()
        self.message_withdraw.setText(f"Withdraw Successful! Updated Balance: ${self.current_account.get_balance():.2f}")

    # just remove everything        
    def logout(self):
        self.current_account = None
        self.current_pin = ""
        
        self.pin_showed = False
        
        self.info_name_value.clear()
        self.info_balance_value.clear()
        self.money_deposit_input.clear()
        self.money_withdraw_input.clear()
        self.login_name_input.clear()
        self.login_pin_input.clear()
        
        self.message_deposit.setText("")
        self.message_withdraw.setText("")
        
        self.info_show_pin_button.setText("Show")
        self.info_pin_value.setText("••••")
        
        self.show_page_helper(self.login_page)