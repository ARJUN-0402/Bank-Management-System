import datetime
import json
import os

class Account:
    def __init__(self, account_number, account_holder, initial_balance=0.0, account_type="Savings"):
        self.account_number = account_number
        self.account_holder = account_holder
        self.balance = initial_balance
        self.account_type = account_type
        self.transactions = []
        self.created_date = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        # Add initial deposit transaction if balance > 0
        if initial_balance > 0:
            self.transactions.append({
                "type": "Initial Deposit",
                "amount": initial_balance,
                "balance_after": initial_balance,
                "timestamp": self.created_date,
                "description": "Account opening deposit"
            })
    
    def deposit(self, amount, description="Cash Deposit"):
        """Deposit money into the account"""
        if amount <= 0:
            raise ValueError("Deposit amount must be positive")
        
        self.balance += amount
        transaction = {
            "type": "Deposit",
            "amount": amount,
            "balance_after": self.balance,
            "timestamp": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "description": description
        }
        self.transactions.append(transaction)
        return self.balance
    
    def withdraw(self, amount, description="Cash Withdrawal"):
        """Withdraw money from the account"""
        if amount <= 0:
            raise ValueError("Withdrawal amount must be positive")
        
        if amount > self.balance:
            raise ValueError("Insufficient funds")
        
        self.balance -= amount
        transaction = {
            "type": "Withdrawal",
            "amount": amount,
            "balance_after": self.balance,
            "timestamp": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "description": description
        }
        self.transactions.append(transaction)
        return self.balance
    
    def get_balance(self):
        """Get current account balance"""
        return self.balance
    
    def get_transaction_history(self, limit=None):
        """Get transaction history, optionally limited to recent transactions"""
        if limit is None:
            return self.transactions
        else:
            return self.transactions[-limit:]
    
    def get_account_info(self):
        """Get complete account information"""
        return {
            "account_number": self.account_number,
            "account_holder": self.account_holder,
            "account_type": self.account_type,
            "balance": self.balance,
            "created_date": self.created_date,
            "transaction_count": len(self.transactions)
        }
    
    def __str__(self):
        return f"Account({self.account_number}): {self.account_holder} - Balance: ${self.balance:.2f}"

class BankManagementSystem:
    def __init__(self, data_file="bank_data.json"):
        self.accounts = {}
        self.data_file = data_file
        self.next_account_number = 1001
        self.load_data()
    
    def load_data(self):
        """Load bank data from file"""
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, 'r') as f:
                    data = json.load(f)
                    self.accounts = {}
                    for acc_num, acc_data in data.get('accounts', {}).items():
                        acc_num_str = str(acc_num)
                        account = Account(
                            str(acc_data['account_number']),
                            acc_data['account_holder'],
                            acc_data['balance'],
                            acc_data.get('account_type', "Savings")
                        )
                        account.transactions = acc_data.get('transactions', [])
                        account.created_date = acc_data.get('created_date', datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
                        self.accounts[acc_num_str] = account
                    self.next_account_number = data.get('next_account_number', 1001)
            except (json.JSONDecodeError, KeyError) as e:
                print(f"Error loading data: {e}")
                self.accounts = {}
        else:
            self.accounts = {}
    
    def save_data(self):
        """Save bank data to file"""
        data = {
            'accounts': {acc_num: acc.get_account_info() for acc_num, acc in self.accounts.items()},
            'next_account_number': self.next_account_number
        }
        # Add transactions to each account
        for acc_num, account in self.accounts.items():
            data['accounts'][acc_num]['transactions'] = account.transactions
            data['accounts'][acc_num]['created_date'] = account.created_date
        
        try:
            with open(self.data_file, 'w') as f:
                json.dump(data, f, indent=2)
        except Exception as e:
            print(f"Error saving data: {e}")
    
    def create_account(self, account_holder, initial_balance=0.0, account_type="Savings"):
        """Create a new bank account"""
        account_number = str(self.next_account_number)
        self.next_account_number += 1
        
        account = Account(account_number, account_holder, initial_balance, account_type)
        self.accounts[account_number] = account
        self.save_data()
        return account_number
    
    def get_account(self, account_number):
        """Get account by account number"""
        return self.accounts.get(str(account_number))
    
    def deposit(self, account_number, amount, description="Cash Deposit"):
        """Deposit money to an account"""
        account = self.get_account(account_number)
        if not account:
            raise ValueError("Account not found")
        
        new_balance = account.deposit(amount, description)
        self.save_data()
        return new_balance
    
    def withdraw(self, account_number, amount, description="Cash Withdrawal"):
        """Withdraw money from an account"""
        account = self.get_account(account_number)
        if not account:
            raise ValueError("Account not found")
        
        new_balance = account.withdraw(amount, description)
        self.save_data()
        return new_balance
    
    def transfer(self, from_account_number, to_account_number, amount, description="Transfer"):
        """Transfer money between accounts"""
        from_account = self.get_account(from_account_number)
        to_account = self.get_account(to_account_number)
        
        if not from_account:
            raise ValueError("Source account not found")
        if not to_account:
            raise ValueError("Destination account not found")
        
        # Withdraw from source account
        from_account.withdraw(amount, f"Transfer to {to_account_number}: {description}")
        # Deposit to destination account
        to_account.deposit(amount, f"Transfer from {from_account_number}: {description}")
        
        self.save_data()
        return True
    
    def get_balance(self, account_number):
        """Get account balance"""
        account = self.get_account(account_number)
        if not account:
            raise ValueError("Account not found")
        return account.get_balance()
    
    def get_transaction_history(self, account_number, limit=None):
        """Get transaction history for an account"""
        account = self.get_account(account_number)
        if not account:
            raise ValueError("Account not found")
        return account.get_transaction_history(limit)
    
    def list_accounts(self):
        """List all accounts"""
        return [account.get_account_info() for account in self.accounts.values()]
    
    def close_account(self, account_number):
        """Close an account"""
        acc_num_str = str(account_number)
        if acc_num_str in self.accounts:
            del self.accounts[acc_num_str]
            self.save_data()
            return True
        return False

def main():
    """Main function to run the bank management system"""
    bank = BankManagementSystem()
    
    while True:
        print("\n" + "="*50)
        print("        BANK MANAGEMENT SYSTEM")
        print("="*50)
        print("1. Create New Account")
        print("2. Deposit Money")
        print("3. Withdraw Money")
        print("4. Transfer Money")
        print("5. Check Balance")
        print("6. View Transaction History")
        print("7. View Account Information")
        print("8. List All Accounts")
        print("9. Close Account")
        print("10. Exit")
        print("-"*50)
        
        try:
            choice = input("Enter your choice (1-10): ").strip()
            
            if choice == '1':
                print("\n--- Create New Account ---")
                holder = input("Enter account holder name: ").strip()
                if not holder:
                    print("Account holder name cannot be empty!")
                    continue
                
                try:
                    initial_deposit = float(input("Enter initial deposit amount (0 for no deposit): $"))
                    if initial_deposit < 0:
                        print("Initial deposit cannot be negative!")
                        continue
                except ValueError:
                    print("Invalid amount entered!")
                    continue
                
                account_type = input("Enter account type (Savings/Checking) [Savings]: ").strip()
                if not account_type:
                    account_type = "Savings"
                
                account_number = bank.create_account(holder, initial_deposit, account_type)
                print(f"Account created successfully! Account Number: {account_number}")
            
            elif choice == '2':
                print("\n--- Deposit Money ---")
                account_number = input("Enter account number: ").strip()
                try:
                    amount = float(input("Enter deposit amount: $"))
                    description = input("Enter description (optional): ").strip()
                    if not description:
                        description = "Cash Deposit"
                    
                    new_balance = bank.deposit(account_number, amount, description)
                    print(f"Deposit successful! New balance: ${new_balance:.2f}")
                except ValueError as e:
                    print(f"Error: {e}")
                except Exception as e:
                    print(f"An error occurred: {e}")
            
            elif choice == '3':
                print("\n--- Withdraw Money ---")
                account_number = input("Enter account number: ").strip()
                try:
                    amount = float(input("Enter withdrawal amount: $"))
                    description = input("Enter description (optional): ").strip()
                    if not description:
                        description = "Cash Withdrawal"
                    
                    new_balance = bank.withdraw(account_number, amount, description)
                    print(f"Withdrawal successful! New balance: ${new_balance:.2f}")
                except ValueError as e:
                    print(f"Error: {e}")
                except Exception as e:
                    print(f"An error occurred: {e}")
            
            elif choice == '4':
                print("\n--- Transfer Money ---")
                from_account = input("Enter source account number: ").strip()
                to_account = input("Enter destination account number: ").strip()
                try:
                    amount = float(input("Enter transfer amount: $"))
                    description = input("Enter description (optional): ").strip()
                    if not description:
                        description = "Transfer"
                    
                    bank.transfer(from_account, to_account, amount, description)
                    print("Transfer successful!")
                except ValueError as e:
                    print(f"Error: {e}")
                except Exception as e:
                    print(f"An error occurred: {e}")
            
            elif choice == '5':
                print("\n--- Check Balance ---")
                account_number = input("Enter account number: ").strip()
                try:
                    balance = bank.get_balance(account_number)
                    print(f"Current balance: ${balance:.2f}")
                except ValueError as e:
                    print(f"Error: {e}")
            
            elif choice == '6':
                print("\n--- Transaction History ---")
                account_number = input("Enter account number: ").strip()
                try:
                    limit_input = input("Enter number of recent transactions to show (leave blank for all): ").strip()
                    limit = int(limit_input) if limit_input else None
                    
                    transactions = bank.get_transaction_history(account_number, limit)
                    if not transactions:
                        print("No transactions found!")
                    else:
                        print(f"\nTransaction History for Account {account_number}:")
                        print("-" * 80)
                        print(f"{'Type':<12} {'Amount':<12} {'Balance':<12} {'Timestamp':<20} {'Description'}")
                        print("-" * 80)
                        for transaction in transactions:
                            print(f"{transaction['type']:<12} ${transaction['amount']:<11.2f} ${transaction['balance_after']:<11.2f} {transaction['timestamp']:<20} {transaction['description']}")
                except ValueError as e:
                    print(f"Error: {e}")
                except Exception as e:
                    print(f"An error occurred: {e}")
            
            elif choice == '7':
                print("\n--- Account Information ---")
                account_number = input("Enter account number: ").strip()
                try:
                    account = bank.get_account(account_number)
                    if not account:
                        print("Account not found!")
                    else:
                        info = account.get_account_info()
                        print("\nAccount Information:")
                        print("-" * 30)
                        print(f"Account Number    : {info['account_number']}")
                        print(f"Account Holder    : {info['account_holder']}")
                        print(f"Account Type      : {info['account_type']}")
                        print(f"Current Balance   : ${info['balance']:.2f}")
                        print(f"Account Created   : {info['created_date']}")
                        print(f"Total Transactions: {info['transaction_count']}")
                except Exception as e:
                    print(f"An error occurred: {e}")
            
            elif choice == '8':
                print("\n--- All Accounts ---")
                accounts = bank.list_accounts()
                if not accounts:
                    print("No accounts found!")
                else:
                    print(f"\n{'Account #':<12} {'Holder':<20} {'Type':<10} {'Balance':<15} {'Created Date'}")
                    print("-" * 70)
                    for account in accounts:
                        print(f"{account['account_number']:<12} {account['account_holder']:<20} {account['account_type']:<10} ${account['balance']:<14.2f} {account['created_date']}")
            
            elif choice == '9':
                print("\n--- Close Account ---")
                account_number = input("Enter account number to close: ").strip()
                try:
                    confirm = input(f"Are you sure you want to close account {account_number}? (yes/no): ").strip().lower()
                    if confirm == 'yes':
                        if bank.close_account(account_number):
                            print("Account closed successfully!")
                        else:
                            print("Account not found!")
                    else:
                        print("Account closure cancelled.")
                except Exception as e:
                    print(f"An error occurred: {e}")
            
            elif choice == '10':
                print("\nThank you for using the Bank Management System!")
                print("All data has been saved.")
                break
            
            else:
                print("Invalid choice! Please enter a number between 1-10.")
        
        except KeyboardInterrupt:
            print("\n\nProgram interrupted. Exiting...")
            break
        except Exception as e:
            print(f"An unexpected error occurred: {e}")

if __name__ == "__main__":
    main()
    