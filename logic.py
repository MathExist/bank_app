import sys
import csv
from PyQt6.QtWidgets import QLineEdit, QMainWindow
from gui import Ui_MainWindow


class Logic(QMainWindow, Ui_MainWindow):
    def __init__(self):
        super().__init__()
        self.setupUi(self)

        self.accounts = self.load_accounts_helper()
        self.login_pin_input.setEchoMode(QLineEdit.EchoMode.Password)

        self.login_login_button.clicked.connect(self.login)
        self.login_register_button.clicked.connect(self.register)
        self.login_exit_button.clicked.connect(self.exit)

    def exit(self):
        sys.exit(0)
    
    # helpers
    def show_page_helper(self, page):
        self.bank_pages.setCurrentWidget(page)

    def get_login_details_helper(self):
        name = self.login_name_input.text().strip()
        pin = self.login_pin_input.text()

        if name == "":
            raise ValueError("Enter a valid name.")

        if not pin.isdigit() or len(pin) != 4:
            raise ValueError("PIN must be a 4 digit number.")

        return [name, pin]
    
    def details_to_file_helper(self, name, pin):
        with open("accounts.csv", "a", newline="") as account_csv_file:
            content = csv.writer(account_csv_file)
            content.writerow([name, pin])
        
    def load_accounts_helper(self):
        accounts = {}
        try:
            with open("accounts.csv", "r", newline="") as account_csv_file:
                content = csv.reader(account_csv_file)
                for row in content:
                    name, pin = row[0], row[1]
                    accounts[name.lower()] = {"name" : name, "pin" : pin}
        except FileNotFoundError:
            pass
        
        return accounts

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
            # load accounts
            self.accounts = self.load_accounts_helper()
            # exists?
            self.accounts[name.lower()]
        except KeyError:
            # put account to file
            self.details_to_file_helper(name, pin)
            # reload
            self.accounts = self.load_accounts_helper()
            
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
            self.accounts[name.lower()]
            # move on
        except KeyError:
            # account doesn't exist
            self.login_pin_message_label.setText("Your name/pin is wrong.")
            return
        
        # erase data and show new page
        self.login_pin_input.clear()
        self.login_name_input.clear()
        
        self.show_page_helper(self.menu_page)