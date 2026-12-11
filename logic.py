import sys, csv, math
from PyQt6.QtWidgets import QLineEdit, QMainWindow, QWidget
from accounts import Account
from typing import NoReturn
from gui import Ui_MainWindow

class Logic(QMainWindow, Ui_MainWindow):
    """
    Class to connect the bank application's GUI (PyQt) interface to the account logic.
    """
    
    def __init__(self) -> None:
        """
        Initialize the GUI interface, load the accounts, and connect each of the buttons to their respective actions.
        """
        super().__init__()
        self.setupUi(self)
        self.accounts = self.load_accounts_helper()
        self.current_account = None
        self.current_pin: str = ""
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

    def exit(self) -> NoReturn:
        """
        Exit the application.
        """
        sys.exit(0)
    
    # helpers
    def show_page_helper(self, page: QWidget) -> None:
        """
        Show the page that is passed in.
        Args:
            page (QWidget): Page to show.
        """
        self.bank_pages.setCurrentWidget(page)

    def get_login_details_helper(self) -> list[str]:
        """
        Validate and return the normalized account name and entered PIN.
        Returns:
            list: List with the name and pin from the user inputs. 
        """
        name = self.login_name_input.text().strip().lower()
        pin = self.login_pin_input.text()

        if name == "":
            raise ValueError("Enter a valid name.")

        if not pin.isdigit() or len(pin) != 4:
            raise ValueError("PIN must be a 4 digit number.")

        return [name, pin]
    
    def details_to_file_helper(self, name : str, pin : str, balance : float = 0.0) -> None:
        """
        Append an account name, PIN, and starting balance to the CSV file.
        Args:
            name (string): The account name to store in the CSV file.
            pin (str): The account pin to store in the CSV file.
            balance (float, optional): The balance to store in the CSV file. (default value of 0.0). 
        """
        with open("accounts.csv", "a", newline="") as account_csv_file:
            content = csv.writer(account_csv_file)
            content.writerow([name, pin, f"{balance:.2f}"])
        
    def load_accounts_helper(self) -> dict[str, dict[str, Account | str]]:
        """
        Load account records from the CSV file into the accounts dictionary.
        Returns:
            dict: A dictionary with the accounts that were loaded.
        """
        accounts = {}
        try:
            with open("accounts.csv", "r", newline="") as account_csv_file:
                content = csv.reader(account_csv_file)
                for row in content:
                    name, pin, balance_text = row[0], row[1], row[2]
                    
                    try:
                        balance = float(balance_text)
                    except ValueError:
                        continue
                    accounts[name.lower()] = {
                        "account" : Account(name, balance),
                        "pin" : pin
                    }
        except FileNotFoundError:
            pass
        
        return accounts

    def save_accounts_helper(self) -> None:
        """
        Save all the current accounts and balances to the CSV file.
        """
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

    def reset_show_pin_helper(self) -> None:
        """
        Hides the account PIN in the info_page and resets the Show button label.
        """
        self.pin_showed = False
        self.info_show_pin_button.setText("Show")

    def reset_messages_helper(self) -> None:
        """
        Clear the deposit and withdraw messages.
        """
        self.message_deposit.setText("")
        self.message_withdraw.setText("")

    def parse_amount_helper(self, text: str) -> float:
        """
        Parse a the amount passed in or raise ValueError.
        Args:
            text(string): The text for the amount passed in.
        """
        try:
            amount = float(text.strip())
        except ValueError:
            raise ValueError("Enter a valid amount.")
        if amount <= 0:
            raise ValueError("Amount must be greater than zero.")
        return round(amount, 2)

    # functions
    def register(self) -> None:
        """
        Register a new account or display why registration failed.
        """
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

    def login(self) -> None:
        """
        Login into the bank system if the entered credentials are correct. Otherwise, display the error.
        """
        try:
            login_details = self.get_login_details_helper()
            name = login_details[0]
            pin = login_details[1]
        except ValueError as error:
            self.login_pin_message_label.setText(str(error))
            return
        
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
        
    def show_account_details(self) -> None:
        """
        Display the current account's name, hidden PIN, and balance in the info_page.
        """
        self.info_name_value.setText(self.current_account.get_name())
        self.info_pin_value.setText("••••")
        self.info_balance_value.setText(f"${self.current_account.get_balance():.2f}")
        
    def info_show_pin(self) -> None:
        """
        Turn the visibility of the current account's PIN on or off.
        """
        self.pin_showed = not self.pin_showed
        
        if not self.pin_showed:
            self.info_pin_value.setText("••••")
            self.info_show_pin_button.setText("Show")
        else:
            self.info_pin_value.setText(self.current_pin)
            self.info_show_pin_button.setText("Hide")
    
    def deposit(self) -> None:
        """
        Deposit the entered amount and save the updated account balance, or display the error using the parse_amount_helper function.
        """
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
    
    def withdraw(self) -> None:
        """
        Withdraw the entered amount and save the updated account balance, or display the error using the parse_amount_helper function.
        If you have insufficient funds, the action will also be rejected.
        """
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
      
    def logout(self) -> None:
        """
        Clear all the variables and return to the login page.
        """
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