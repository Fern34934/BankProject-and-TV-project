class Account:
    """Basic bank account class"""

    def __init__(self, name: str, balance: float = 0.0) -> None:
        """Initialize account name and starting balance"""
        self.__account_name = name
        self.__account_balance = 0.0
        self.set_balance(balance)

    def deposit(self, amount: float) -> bool:
        """Add amount to balance if positive"""
        if amount > 0:
            self.__account_balance += amount
            return True
        return False

    def withdraw(self, amount: float) -> bool:
        """Subtract amount from balance if enough funds exist"""
        if amount > 0 and amount <= self.__account_balance:
            self.__account_balance -= amount
            return True
        return False

    def get_balance(self) -> float:
        """Get the current account balance"""
        return self.__account_balance

    def get_name(self) -> str:
        """Get the account holder name"""
        return self.__account_name

    def set_balance(self, value: float) -> None:
        """Update balance"""
        if value < 0:
            self.__account_balance = 0.0
        else:
            self.__account_balance = float(value)

    def set_name(self, value: str) -> None:
        """Update the account holder name"""
        self.__account_name = value

    def __str__(self) -> str:
        """Format account info as a string"""
        return f"Account name = {self.get_name()}, Account balance = {self.get_balance():.2f}"


class SavingAccount(Account):
    """Savings account with a $100 minimum balance and interest"""

    MINIMUM = 100.0
    RATE = 0.02

    def __init__(self, name: str, balance: float = MINIMUM) -> None:
        """Initialize savings account and enforce minimum balance"""
        super().__init__(name, balance)
        self.__deposit_count = 0
        if self.get_balance() < SavingAccount.MINIMUM:
            super().set_balance(SavingAccount.MINIMUM)

    def apply_interest(self) -> None:
        """Add 2% interest to the balance"""
        new_balance = self.get_balance() * (1 + SavingAccount.RATE)
        super().set_balance(new_balance)

    def deposit(self, amount: float) -> bool:
        """Deposit money and apply interest every 5th deposit"""
        if super().deposit(amount):
            self.__deposit_count += 1
            if self.__deposit_count % 5 == 0:
                self.apply_interest()
            return True
        return False

    def withdraw(self, amount: float) -> bool:
        """Withdraw money only if balance stays at or above $100"""
        if amount > 0 and (self.get_balance() - amount) >= SavingAccount.MINIMUM:
            return super().withdraw(amount)
        return False

    def set_balance(self, value: float) -> None:
        """Set balance while keeping it at least at the $100 minimum"""
        if value < SavingAccount.MINIMUM:
            super().set_balance(SavingAccount.MINIMUM)
        else:
            super().set_balance(value)

    def __str__(self) -> str:
        """Format savings account info as a string"""
        return f"SAVING ACCOUNT: {super().__str__()}"