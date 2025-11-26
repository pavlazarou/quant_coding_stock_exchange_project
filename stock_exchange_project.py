# ==========================================================
# STOCK EXCHANGE PROJECT | Object-Oriented Simulation
# ==========================================================
# SPECIFICATION SUMMARY:
# - Built entirely in Python 3 using ONLY built-in modules.
# - Uses OOP: Base class (Instrument) and subclasses (Equity, Bond).
# - Includes Exchange class for managing instruments (Encapsulation).
# - Uses pickle for persistence and file I/O for initialization.
# - Provides a CLI for user commands: LOAD, SAVE, LIST, QUOTE, ADD, HELP, EXIT.
# ==========================================================

import pickle 
import os

# Defining instrument classes
class Instrument:
    def __init__(self, ticker, name, asset_type):
        self.ticker = ticker
        self. name = name
        self.asset_type = asset_type

    
    # Return basic summary of instrument
    def get_info(self):
        return f"{self.ticker} | {self.asset_type} | {self.name}"

class Equity(Instrument):
    def __init__(self, ticker, name, last_price, pe_ratio):
        super().__init__(ticker, name, "Equity")
        self.last_price = last_price
        self.pe_ratio = pe_ratio
    
    # simualte bid/ask quote for demonstration
    def get_quote(self):
        bid = round(self.last_price * 0.999, 2)
        ask = round(self.last_price * 1.001, 2)
        return f"{self.ticker}: Bid = {bid}, Ask = {ask}, Last = {self.last_price}"

class Bond(Instrument):
    def __init__(self, ticker, name, coupon_rate, maturity_date):
        super().__init__(ticker, name, "Bond")
        self.coupon_rate = coupon_rate
        self.maturity_date = maturity_date

# Bonds don't have real-time price quotes
    def get_quote(self):
        return f"{self.ticker}: Fixed Income | Coupon = {self.coupon_rate*100:.2f}% | Maturity = {self.maturity_date}"

# The exchange class - responsible for managing the state and actions of the simulated exchange
class Exchange(Instrument):
    def __init__(self):
        # Private dictionary storing instruments, keyed by ticker
        self.active_instruments = {}
    
    # Add instrument to the exchange
    def add_instrument(self, instrument):
        self.active_instruments[instrument.ticker] = instrument

    # Display all instruments
    def list_instruments(self):
        if not self.active_instruments:
            print("No instruments currently listed.")
            return
        print("| Ticker | Asset Type | Name | Extra Info |")
        print("|--------|------------|------|------------|")
        for t, inst in self.active_instruments.items():
            if isinstance(inst, Equity):
                print(f"| {inst.ticker} | Equity | {inst.name} | Price = {inst.last_price} | P/E = {inst.pe_ratio} |")
            elif isinstance(inst, Bond):
                print(f"| {inst.ticker} | Bond | {inst.name} | Coupon = {inst.coupon_rate} | Maturity Date = {inst.maturity_date} |")
            else:
                print(f"| {inst.ticker} | {inst.asset_type} | {inst.name} | - |")
        print(f"({len(self.active_instruments)} instruments listed)")

    # Retrieve and print quote for given ticker
    def get_quote(self, ticker):
        if ticker not in self.active_instruments:
            print(" Ticker not found in the exchanage.")
            return
        inst = self.active_instruments[ticker]
        print(inst.get_quote())

    # Save current state using pick
    def save_state(self, filepath):
        with open(filepath, "wb") as f:
            pickle.dump(self,f)
        print(f"Exchange state successfully saved to {filepath}.")

    # Loaad state from pickle file
    @staticmethod
    def load_state(filepath):
        try:
            with open(filepath, "rb") as f:
                exch = pickle.load(f)
            print("Exchange state successfully loaded.")
            return exch
        except FileNotFoundError:
            print("No saved state found. Starting with a new exchange.")
            return Exchange()
        
    # Loads instruments from a .txt file (for initialisation)
    def load_from_text (self, filepath):
        if not os.path.exists(filepath):
            print("No instruments.txt found. Starting with an empty exchange.")
            return 
        with open(filepath, "r") as f:
            lines = f.readlines()
        
        for line in lines:
            parts = line.strip().split(",")
            if len(parts) < 3:
                continue
            asset_type = parts[0].strip().lower()
            ticker = parts[1].strip()
            name = parts[2].strip()

            # Create objects dynamically
            if asset_type == "equity" and len(parts) >= 5:
                price = float(parts[3])
                pe = float(parts[4])
                self.add_instrument(Equity(ticker, name, price, pe))
            elif asset_type == "bond" and len(parts) >= 5:
                rate = float(parts[3])
                maturity = parts[4]
                self.add_instrument(Bond(ticker, name, rate, maturity)) 
        print(f"Loaded {len(self.active_instruments)} instruments from {filepath}.") 

# Help Menu - Displays all available commands with explanations

def help_menu():
    print("\nAvailable Commands:")
    print("  LOAD                  -> Load exchange state from exchange_state.pkl")
    print("  SAVE                  -> Save current exchange state to exchange_state.pkl")
    print("  LIST                  -> List all instruments currently registered")
    print("  QUOTE <TICKER>        -> Display simulated Bid/Ask/Last quote")
    print("  ADD EQUITY <TICKER> <PRICE> <PE_RATIO>")
    print("                        -> Add a new Equity instrument")
    print("  ADD BOND <TICKER> <COUPON_RATE> <YYYY-MM-DD>")
    print("                        -> Add a new Bond instrument")
    print("  HELP                  -> Display this command list")
    print("  EXIT                  -> Save current state and exit the program\n")

# Command Line Interface - main program entry
def main():
    state_file = "exchange_state.pkl"
    text_file = "instruments.txt"

    # Try load saved state, else load from text
    if os.path.exists(state_file):
        exchange = Exchange.load_state(state_file)
    else:
        exchange = Exchange()
        print("Loading initial state from instruments.txt...")
        exchange.load_from_text(text_file)
    
    print("Welcome to Pav's Stock Exchange. Type 'help' for commands.")

    while True:
        cmd = input("> ").strip()
        if cmd == "":
            continue
        parts = cmd.split()
        command = parts[0].lower()

        # Exit - save and quit
        if command == "exit":
            exchange.save_state(state_file)
            print("Goodbye! Exchange state saved.")
            break

        # List - show all instruments
        elif command == "list":
            exchange.list_instruments()
        
        # Quote - show quote for given ticker
        elif command == "quote":
            if len(parts) < 2:
                print("Usage: QUOTE <TICKER>")
                continue
            ticker = parts[1].upper()
            exchange.get_quote(ticker)
        
        #ADD - add new instruments (Equity or Bond)
        elif command == "add":
            if len(parts) < 3:
                print("Usage: ADD <TYPE> <TICKER> <ATTRIBUTES>")
                continue
            type_ = parts[1].lower()
            ticker = parts[2].upper()

            # Add Equity
            if type_ == "equity":
                if len(parts) < 5:
                    print("Usage: ADD EQUITY <TICKER> <PRICE> <PE_RATIO>") 
                    continue
                try:
                    price = float(parts[3])
                    pe = float(parts[4])
                    eq = Equity(ticker, ticker, price, pe)
                    exchange.add_instrument(eq)
                    print(f"Instrument {ticker} added.")
                except:
                    print("Invalid numeric input for Equity.")  
            # ADD BOND
            elif type_ == "bond":
                if len(parts) < 5:
                    print("Usage: ADD BOND <TICKER> <COUPON_RATE> <YYYY-MM-DD>")
                    continue
                try:
                    rate = float(parts[3])
                    maturity = parts[4]
                    bd = Bond(ticker, ticker, rate, maturity)
                    exchange.add_instrument(bd)
                    print(f"Instrument {ticker} added.")
                except:
                    print("Invalid numeric input for Bond.")

            else:
                print("Unknown instrument type. Use EQUITY or BOND.")

        # SAVE — persist current exchange state
        elif command == "save":
            exchange.save_state(state_file)

        # LOAD — load saved state
        elif command == "load":
            exchange = Exchange.load_state(state_file)

        # HELP — show commands
        elif command == "help":
            help_menu()

        # Unknown command fallback
        else:
            print("Unknown command. Type 'help' for a list of commands.")


# ==========================================================
# PROGRAM ENTRY POINT
# ==========================================================
if __name__ == "__main__":
    main()
