import csv
from datetime import datetime
from PyQt6.QtWidgets import QLineEdit, QMainWindow
from accounts import Account, SavingAccount
from gui import Ui_MainWindow


class Logic(QMainWindow, Ui_MainWindow):
    """Controller class for the GUI"""

    ACCOUNTS_FILE = "accounts.csv"
    TRANSACTIONS_FILE = "transactions.csv"

    def __init__(self) -> None:
        """Set up the window, hide account controls, and connect signals"""
        super().__init__()
        self.setupUi(self)
        self.setFixedSize(self.size())

        self.__current_account = None
        self.__current_pin = ""
        self.__current_type = ""

        # mask pin input
        self.input_pin.setEchoMode(QLineEdit.EchoMode.Password)

        # button and radio signals
        self.button_sign_in.clicked.connect(self.sign_in)
        self.button_enter.clicked.connect(self.process_transaction)
        self.button_exit.clicked.connect(self.sign_out)

        self.radio_deposit.toggled.connect(self.toggle_recipient_field)
        self.radio_withdraw.toggled.connect(self.toggle_recipient_field)
        self.radio_transfer.toggled.connect(self.toggle_recipient_field)

        self.radio_deposit.setChecked(True)
        self.toggle_account_controls(False)

    def toggle_account_controls(self, visible: bool) -> None:
        """Show or hide the transaction widgets"""
        self.label_welcome.setVisible(visible)
        self.label_balance.setVisible(visible)
        self.radio_deposit.setVisible(visible)
        self.radio_withdraw.setVisible(visible)
        self.radio_transfer.setVisible(visible)
        self.label_amount.setVisible(visible)
        self.input_amount.setVisible(visible)
        self.button_enter.setVisible(visible)
        self.button_exit.setVisible(visible)
        self.label_status.setVisible(visible)
        self.label_history.setVisible(visible)
        self.list_history.setVisible(visible)

        if not visible:
            self.label_recipient.setVisible(False)
            self.input_recipient.setVisible(False)
        else:
            self.toggle_recipient_field()

    def toggle_recipient_field(self) -> None:
        """Show recipient input only when Transfer is selected"""
        if self.radio_transfer.isChecked():
            self.label_recipient.setVisible(True)
            self.input_recipient.setVisible(True)
        else:
            self.label_recipient.setVisible(False)
            self.input_recipient.setVisible(False)
            self.input_recipient.clear()

    def sign_in(self) -> None:
        """Verify account name and PIN against accounts.csv"""
        name = self.input_name.text().strip()
        pin = self.input_pin.text().strip()

        if name == "" or pin == "":
            self.label_login_error.setStyleSheet("color: red;")
            self.label_login_error.setText("Please enter both account name and PIN")
            return

        try:
            with open(self.ACCOUNTS_FILE, "r", newline="") as file:
                rows = list(csv.reader(file))

            # skip header row
            for row in rows[1:]:
                if len(row) < 4:
                    continue
                row_name = row[0].strip()
                row_pin = row[1].strip()
                row_type = row[2].strip()
                row_balance = float(row[3].strip())

                if row_name.lower() == name.lower() and row_pin == pin:
                    if row_type.lower() == "savings":
                        self.__current_account = SavingAccount(row_name, row_balance)
                    else:
                        self.__current_account = Account(row_name, row_balance)

                    self.__current_pin = row_pin
                    self.__current_type = row_type
                    self.label_login_error.clear()
                    self.label_welcome.setText(f"Welcome, {self.__current_account.get_name()} ({self.__current_type})")
                    self.label_balance.setText(f"Balance: ${self.__current_account.get_balance():.2f}")
                    self.label_status.clear()
                    self.toggle_account_controls(True)
                    self.load_transaction_history()
                    return

            self.label_login_error.setStyleSheet("color: red;")
            self.label_login_error.setText("Invalid account name or PIN.")
        except FileNotFoundError:
            self.label_login_error.setStyleSheet("color: red;")
            self.label_login_error.setText("Error: accounts.csv file not found.")
        except ValueError:
            self.label_login_error.setStyleSheet("color: red;")
            self.label_login_error.setText("Error: bad balance data in accounts.csv.")

    def process_transaction(self) -> None:
        """Handle deposit, withdraw, or transfer based on selected radio button"""
        if self.__current_account is None:
            return

        amount_text = self.input_amount.text().strip()
        try:
            amount = float(amount_text)
        except ValueError:
            self.label_status.setStyleSheet("color: red;")
            self.label_status.setText("Please enter a valid numeric amount.")
            return

        if amount <= 0:
            self.label_status.setStyleSheet("color: red;")
            self.label_status.setText("Amount must be greater than $0.00.")
            return

        if self.radio_deposit.isChecked():
            if self.__current_account.deposit(amount):
                self.save_account_to_csv()
                self.record_transaction(self.__current_account.get_name(), "Deposit", amount)
                self.label_status.setStyleSheet("color: green;")
                self.label_status.setText(f"Deposited ${amount:.2f} successfully.")
            else:
                self.label_status.setStyleSheet("color: red;")
                self.label_status.setText("Deposit failed.")

        elif self.radio_withdraw.isChecked():
            if self.__current_account.withdraw(amount):
                self.save_account_to_csv()
                self.record_transaction(self.__current_account.get_name(), "Withdraw", amount)
                self.label_status.setStyleSheet("color: green;")
                self.label_status.setText(f"Withdrew ${amount:.2f} successfully.")
            else:
                self.label_status.setStyleSheet("color: red;")
                self.label_status.setText("Insufficient funds or below savings minimum ($100).")

        elif self.radio_transfer.isChecked():
            self.process_transfer(amount)
            return

        else:
            self.label_status.setStyleSheet("color: red;")
            self.label_status.setText("Please select Deposit, Withdraw, or Transfer.")
            return

        self.label_balance.setText(f"Balance: ${self.__current_account.get_balance():.2f}")
        self.input_amount.clear()
        self.load_transaction_history()

    def process_transfer(self, amount: float) -> None:
        """Transfer funds from the current account to another account in accounts.csv"""
        if self.__current_account is None:
            return

        recipient_name = self.input_recipient.text().strip()
        if recipient_name == "":
            self.label_status.setStyleSheet("color: red;")
            self.label_status.setText("Please enter a recipient account name.")
            return

        if recipient_name.lower() == self.__current_account.get_name().lower():
            self.label_status.setStyleSheet("color: red;")
            self.label_status.setText("Cannot transfer to your own account.")
            return

        try:
            with open(self.ACCOUNTS_FILE, "r", newline="") as file:
                rows = list(csv.reader(file))

            sender_index = -1
            recipient_index = -1
            sender_name = self.__current_account.get_name().lower()

            for i in range(1, len(rows)):
                if len(rows[i]) < 4:
                    continue
                row_name = rows[i][0].strip().lower()
                row_pin = rows[i][1].strip()
                if row_name == sender_name and row_pin == self.__current_pin:
                    sender_index = i
                elif row_name == recipient_name.lower() and recipient_index == -1:
                    recipient_index = i

            if recipient_index == -1:
                self.label_status.setStyleSheet("color: red;")
                self.label_status.setText(f'Recipient "{recipient_name}" not found.')
                return

            if not self.__current_account.withdraw(amount):
                self.label_status.setStyleSheet("color: red;")
                self.label_status.setText("Insufficient funds or below savings minimum ($100).")
                return

            recipient_balance = float(rows[recipient_index][3].strip()) + amount
            rows[sender_index][3] = f"{self.__current_account.get_balance():.2f}"
            rows[recipient_index][3] = f"{recipient_balance:.2f}"

            with open(self.ACCOUNTS_FILE, "w", newline="") as file:
                writer = csv.writer(file)
                writer.writerows(rows)

            actual_recipient = rows[recipient_index][0].strip()
            self.record_transaction(self.__current_account.get_name(), "Transfer Out", amount, f"To {actual_recipient}")
            self.record_transaction(actual_recipient, "Transfer In", amount, f"From {self.__current_account.get_name()}")

            self.label_balance.setText(f"Balance: ${self.__current_account.get_balance():.2f}")
            self.label_status.setStyleSheet("color: green;")
            self.label_status.setText(f"Transferred ${amount:.2f} to {actual_recipient}.")
            self.input_amount.clear()
            self.input_recipient.clear()
            self.load_transaction_history()
        except (FileNotFoundError, ValueError):
            self.label_status.setStyleSheet("color: red;")
            self.label_status.setText("Error updating accounts.csv during transfer.")

    def save_account_to_csv(self) -> None:
        """Write the current account balance back to accounts.csv"""
        if self.__current_account is None:
            return

        try:
            with open(self.ACCOUNTS_FILE, "r", newline="") as file:
                rows = list(csv.reader(file))

            sender_name = self.__current_account.get_name().lower()
            for i in range(1, len(rows)):
                if len(rows[i]) < 4:
                    continue
                if rows[i][0].strip().lower() == sender_name and rows[i][1].strip() == self.__current_pin:
                    rows[i][3] = f"{self.__current_account.get_balance():.2f}"
                    break

            with open(self.ACCOUNTS_FILE, "w", newline="") as file:
                writer = csv.writer(file)
                writer.writerows(rows)
        except FileNotFoundError:
            self.label_status.setStyleSheet("color: red;")
            self.label_status.setText("Error: accounts.csv not found when saving.")

    def record_transaction(self, account_name: str, action: str, amount: float, details: str = "") -> None:
        """Append a transaction entry to transactions.csv"""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")
        try:
            with open(self.TRANSACTIONS_FILE, "a", newline="") as file:
                writer = csv.writer(file)
                writer.writerow([timestamp, account_name, action, f"{amount:.2f}", details])
        except OSError:
            self.label_status.setStyleSheet("color: red;")
            self.label_status.setText("Warning: could not write to transactions.csv.")

    def load_transaction_history(self) -> None:
        """Load the logged-in account's past transactions into the list widget"""
        self.list_history.clear()
        if self.__current_account is None:
            return

        try:
            with open(self.TRANSACTIONS_FILE, "r", newline="") as file:
                reader = csv.reader(file)
                for row in reader:
                    if len(row) >= 4 and row[1].strip().lower() == self.__current_account.get_name().lower():
                        entry = f"{row[0]} | {row[2]} | ${row[3]}"
                        if len(row) >= 5 and row[4].strip() != "":
                            entry += f" ({row[4].strip()})"
                        self.list_history.addItem(entry)
        except FileNotFoundError:
            pass

    def sign_out(self) -> None:
        """Log out the current user and reset the form"""
        self.__current_account = None
        self.__current_pin = ""
        self.__current_type = ""
        self.input_name.clear()
        self.input_pin.clear()
        self.input_amount.clear()
        self.input_recipient.clear()
        self.label_status.clear()
        self.label_login_error.clear()
        self.list_history.clear()
        self.radio_deposit.setChecked(True)
        self.toggle_account_controls(False)