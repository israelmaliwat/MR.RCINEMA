import random
import json
import os

class BankAccount:
    def __init__(self, account_holder, initial_balance=0.0, account_number=None):
        if account_number:
            self.account_number = account_number
        else:
            self.account_number = ''.join([str(random.randint(0, 9)) for _ in range(10)])
        self.account_holder = account_holder
        self.balance = float(initial_balance)

    def deposit(self, amount):
        if amount > 0:
            self.balance += float(amount)
            return True, "Deposit successful."
        return False, "Deposit amount must be positive."

    def withdraw(self, amount):
        if amount <= 0:
            return False, "Withdrawal amount must be positive."
        if self.balance >= amount:
            self.balance -= float(amount)
            return True, "Withdrawal successful."
        return False, "Insufficient funds."

    def get_balance(self):
        return self.balance

    def get_details(self):
        return {
            "account_number": self.account_number,
            "account_holder": self.account_holder,
            "balance": self.balance
        }

class Bank:
    def __init__(self, database_file='bank_database.json'):
        self.database_file = database_file
        self._accounts = self._load_accounts()

    def _load_accounts(self):
        accounts = {}
        if os.path.exists(self.database_file):
            with open(self.database_file, 'r') as f:
                try:
                    accounts_data = json.load(f)
                    for acc_data in accounts_data:
                        account = BankAccount(
                            account_holder=acc_data['account_holder'],
                            initial_balance=acc_data['balance'],
                            account_number=acc_data['account_number']
                        )
                        accounts[account.account_number] = account
                except (json.JSONDecodeError, TypeError):
                    pass # Handles empty or corrupt file by starting fresh
        return accounts

    def _save_accounts(self):
        accounts_data = [acc.get_details() for acc in self._accounts.values()]
        with open(self.database_file, 'w') as f:
            json.dump(accounts_data, f, indent=4)

    def create_account(self, account_holder, initial_balance=10000.0):
        account = BankAccount(account_holder, initial_balance)
        while account.account_number in self._accounts:
            account = BankAccount(account_holder, initial_balance) # Regenerate if collision
        self._accounts[account.account_number] = account
        self._save_accounts()
        print(f"Account created for {account_holder} with number {account.account_number} and balance {initial_balance}")
        return account

    def get_account(self, account_number):
        return self._accounts.get(account_number)

    def get_all_accounts(self):
        return self._accounts
    
    def deposit_to_account(self, account_number, amount):
        account = self.get_account(account_number)
        if not account:
            return False, "Account not found."
        success, message = account.deposit(amount)
        if success:
            self._save_accounts()
        return success, message

    def withdraw_from_account(self, account_number, amount):
        account = self.get_account(account_number)
        if not account:
            return False, "Account not found."
        success, message = account.withdraw(amount)
        if success:
            self._save_accounts()
        return success, message

def main_cli():
    bank = Bank()
    print("="*40)
    print("Bank Account Management CLI")
    print(f"Database file: {bank.database_file}")
    print("="*40)

    while True:
        print("\nAvailable Actions:")
        print("1. Create New Account")
        print("2. View Balance")
        print("3. Deposit Money")
        print("4. Withdraw Money")
        print("5. List All Accounts")
        print("6. Exit")

        choice = input("Enter your choice (1-6): ")

        if choice == '1':
            holder = input("Enter account holder's name: ")
            balance_str = input("Enter initial balance (default: 10000.0): ")
            balance = float(balance_str) if balance_str else 10000.0
            bank.create_account(holder, balance)

        elif choice == '2':
            num = input("Enter account number: ")
            account = bank.get_account(num)
            if account:
                print(f"Balance for account {num}: {account.get_balance():.2f} PHP")
            else:
                print("Account not found.")

        elif choice == '3':
            num = input("Enter account number: ")
            amount_str = input("Enter amount to deposit: ")
            try:
                amount = float(amount_str)
                success, message = bank.deposit_to_account(num, amount)
                print(message)
                if success:
                    account = bank.get_account(num)
                    print(f"New balance: {account.get_balance():.2f} PHP")
            except ValueError:
                print("Invalid amount.")

        elif choice == '4':
            num = input("Enter account number: ")
            amount_str = input("Enter amount to withdraw: ")
            try:
                amount = float(amount_str)
                success, message = bank.withdraw_from_account(num, amount)
                print(message)
                if success:
                    account = bank.get_account(num)
                    print(f"New balance: {account.get_balance():.2f} PHP")
            except ValueError:
                print("Invalid amount.")
        
        elif choice == '5':
            accounts = bank.get_all_accounts()
            if not accounts:
                print("No accounts in the bank.")
            else:
                print("\n--- All Accounts ---")
                for num, acc in accounts.items():
                    details = acc.get_details()
                    print(f"  Holder: {details['account_holder']}, Number: {details['account_number']}, Balance: {details['balance']:.2f} PHP")
                print("--------------------")

        elif choice == '6':
            print("Exiting. Goodbye!")
            break

        else:
            print("Invalid choice. Please enter a number between 1 and 6.")

if __name__ == "__main__":
    main_cli()
