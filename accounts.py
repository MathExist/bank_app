class Account:
    """
    Class to represent a account with name and balance.
    """
    
    def __init__(self, name: str, balance: float = 0.0) -> None:
        """
        Function that initalizes the account name and balance (defaults to 0).
        Args:
            name (string): Account name passed in.
            balance (int, optional): Account default balance when first created. Defaults to 0.
        """
        self.__account_name = name
        self.__account_balance = balance
        self.set_balance(self.__account_balance)

    def deposit(self, amount : float) -> bool:
        """
        Function that deposits money into the current account. If there is a error (amount negative or zero), it returns False.
        Otherwise, it performs the deposit action and returns True.
        Args:
            amount (int): The amount that we should deposit.
            
        Returns:
            bool: If the deposit failed or succeeded. 
        """
        if amount <= 0:
            return False
        else:
            self.__account_balance += amount
            return True

    def withdraw(self, amount: float) -> bool:
        """
        Function that withdraws money into the current account. If there is a error (amount negative, zero, or insufficient funds), it returns False.
        Otherwise, it performs the withdrawal action and returns True.
        Args:
            amount (int): The amount that we should withdraw.

        Returns:
            bool: If the withdrawal failed or succeeded.
        """
        balance = self.get_balance()
        if amount <= 0 or amount > balance:
            return False
        else:
            self.__account_balance -= amount
            return True

    def get_balance(self) -> float:
        """
        Function that returns the account balance.
        Returns:
            float: The balance of the account.
        """
        return self.__account_balance

    def get_name(self) -> str:
        """
        Function that returns the account name.
        Returns:
            string: The name of the account.
        """
        return self.__account_name

    def set_balance(self, value: float) -> None:
        """
        Function that sets the balance of the account.
        Args:
            value (float): The value that the account balance should be set to.
        """
        if value < 0:
            self.__account_balance = 0
        else:
            self.__account_balance = value

    def set_name(self, value: str) -> None:
        """
        Function that sets the name of the account.
        Args:
            value (string): The value that the account name should be set to.
        """
        self.__account_name = value

    def __str__(self) -> str:
        """
        Function that returns a short description of the account info.
        Returns:
            string: String containing the account name and balance.
        """
        return f"Account name = {self.get_name()}, Account balance = {self.get_balance():.2f}"