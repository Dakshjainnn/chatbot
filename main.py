import re
import random
import logging
import pandas as pd
from datetime import datetime

# Set up basic logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')


class Chatbot:
    def __init__(self, name="EVA", knowledge_base=None, use_regex=True, csv_file="fake_accounts.csv"):
        self.name = name
        self.knowledge_base = knowledge_base or self.get_default_knowledge_base()
        self.use_regex = use_regex
        self.csv_file = csv_file
        self.account_data = self.load_account_data()

        # For multi-step verification
        self.expecting_last4 = False
        self.expecting_dob = False
        self.temp_last4 = None
        self.context = None

        logging.info(f"{self.name} initialized with use_regex={self.use_regex}, csv_file={self.csv_file}")

    def load_account_data(self):
        try:
            df = pd.read_csv(self.csv_file)
            logging.info(f"{self.name} loaded account data from {self.csv_file}")
            return df
        except FileNotFoundError:
            logging.error(f"{self.name} CSV file not found: {self.csv_file}")
            print(f"{self.name}: Error: Account data file not found. Please ensure '{self.csv_file}' exists.")
            return None
        except Exception as e:
            logging.error(f"{self.name} Error loading CSV file: {e}")
            print(f"{self.name}: Error loading account data: {e}")
            return None

    def get_default_knowledge_base(self):
        return {
            "greetings": [
                r"hi|hello|hey|good morning|good evening",
                ["Hello!", "Hi there!", "Hey!", "Good morning!", "Good evening! How can I assist you today?"]
            ],
            "name": [
                r"what is your name|what's your name",
                ["My name is EVA. I am your virtual assistant.", "I am EVA."]
            ],
            "purpose": [
                r"what do you do|what is your purpose|what are you for",
                ["I am designed to answer your queries and provide information, similar to HDFC Bank's EVA.",
                 "I can assist you with your questions.",
                 "My purpose is to provide customer support and information."]
            ],
            "hdfc_eva": [
                r"tell me about hdfc eva|hdfc's eva|hdfc eva",
                ["HDFC Bank's EVA (Electronic Virtual Assistant) is a chatbot developed by Senseforth.ai.",
                 "EVA answers customer queries 24/7 and has handled over 5 million queries with high accuracy.",
                 "I am modeled after HDFC EVA to provide efficient customer support."]
            ],
            "capabilities": [
                r"what can you do|what are your capabilities|how can you help me",
                ["I can answer questions about HDFC Bank's services, products, and processes.",
                 "I can provide information on account balances, loan applications, credit card benefits, and more.",
                 "I am here to assist you with your banking needs."]
            ],
            "account_balance": [
                r"\baccount balance\b",
                ["To verify your identity, please provide the last 4 digits of your account number."]
            ],
            "account_details": [
                r"\baccount details\b|\bshow my account\b",
                ["To show your account details, please provide the last 4 digits of your account number."]
            ],
            "loan_application": [
                r"how to apply for a loan|loan application process|apply for loan",
                ["You can apply for a loan online through our website, visit a branch, or contact our loan specialists for assistance.",
                 "Loan applications can be submitted online, at a branch, or through our loan specialists."]
            ],
            "credit_card": [
                r"credit card benefits|credit cards",
                ["Our credit cards offer various benefits including reward points, cashback, airport lounge access, and exclusive discounts. Please visit our website for details.",
                 "We offer a range of credit cards with benefits like reward points, cashback, and exclusive discounts."]
            ],
            "credit_card_eligibility": [
                r"credit card eligibility|am i eligible for a credit card|which card can i get",
                ["To check your credit card eligibility, please provide the last 4 digits of your account number."]
            ],
            "default": [
                r".*",
                ["I'm sorry, I don't understand. Could you please rephrase your question?",
                 "I'm still learning to handle more complex queries. Please try asking something else.",
                 "I can provide information on HDFC Bank's services. How can I help you today?",
                 "Please provide more details so I can assist you better."]
            ]
        }

    def get_account_details(self, last4_digits, dob, show="details"):
        if self.account_data is None:
            return "Error: Account data is not available."

        try:
            matched_row = self.account_data[
                self.account_data['Account Number'].astype(str).str.endswith(last4_digits) &
                (self.account_data['DOB'].astype(str) == dob)
            ]

            if matched_row.empty:
                logging.warning(f"{self.name} Verification failed for last4={last4_digits}, dob={dob}")
                return "Verification failed. Please check your details and try again."

            row_dict = matched_row.iloc[0].to_dict()

            if show == "balance":
                balance = row_dict.get("Balance", "Balance information not available.")
                logging.info(f"{self.name} Returning account balance.")
                return f"Your account balance is: ₹{balance}"

            if show == "card_eligibility":
                try:
                    balance = float(row_dict.get("Balance", 0))
                    if balance < 100000:
                        return "You are not currently eligible for a credit card based on your account balance."
                    elif balance < 200000:
                        return "You are eligible for the **Silver Credit Card**."
                    elif balance < 300000:
                        return "You are eligible for the **Gold Credit Card**."
                    else:
                        return "You are eligible for the **Platinum Credit Card** and the **Travel Rewards Card**."
                except ValueError:
                    return "Unable to evaluate eligibility due to missing balance data."

            details = "\n".join([f"{key}: {value}" for key, value in row_dict.items()])
            logging.info(f"{self.name} Returning full account details.")
            return f"Here are your account details:\n{details}"

        except KeyError:
            logging.error(f"{self.name} Missing required columns in CSV.")
            return "Error: CSV file must contain 'Account Number', 'DOB', and relevant columns."
        except Exception as e:
            logging.error(f"{self.name} Error retrieving account details: {e}")
            return f"Error retrieving account details: {e}"

    def is_valid_date(self, date_str):
        try:
            datetime.strptime(date_str, "%Y-%m-%d")
            return True
        except ValueError:
            return False

    def get_response(self, user_input):
        logging.info(f"{self.name} processing user input: {user_input}")
        user_input_clean = user_input.strip().lower()

        if user_input_clean in ["home", "cancel", "menu", "start over"]:
            self.expecting_last4 = False
            self.expecting_dob = False
            self.temp_last4 = None
            self.context = None
            return "You have returned to the home screen. How can I assist you today?"

        if self.expecting_last4:
            self.temp_last4 = user_input.strip()
            self.expecting_last4 = False
            self.expecting_dob = True
            return "Please enter your date of birth (YYYY-MM-DD) for verification."

        if self.expecting_dob:
            dob = user_input.strip()
            if not self.is_valid_date(dob):
                return "Invalid date format. Please enter in YYYY-MM-DD format (e.g., 1990-12-31)."

            result = self.get_account_details(self.temp_last4, dob, show=self.context)

            if "Verification failed" in result:
                self.expecting_last4 = True
                self.expecting_dob = False
                self.temp_last4 = None
                self.context = None
                return result + " Please enter the last 4 digits of your account number to try again."

            self.expecting_dob = False
            return result

        for pattern, responses in self.knowledge_base.items():
            if self.use_regex:
                if re.search(responses[0], user_input, re.IGNORECASE):
                    if pattern == "account_balance":
                        self.expecting_last4 = True
                        self.context = "balance"
                        return responses[1][0]
                    elif pattern == "account_details":
                        self.expecting_last4 = True
                        self.context = "details"
                        return responses[1][0]
                    elif pattern == "credit_card_eligibility":
                        self.expecting_last4 = True
                        self.context = "card_eligibility"
                        return responses[1][0]
                    return random.choice(responses[1])
            else:
                if responses[0].lower() in user_input.lower():
                    if pattern == "account_balance":
                        self.expecting_last4 = True
                        self.context = "balance"
                        return responses[1][0]
                    elif pattern == "account_details":
                        self.expecting_last4 = True
                        self.context = "details"
                        return responses[1][0]
                    elif pattern == "credit_card_eligibility":
                        self.expecting_last4 = True
                        self.context = "card_eligibility"
                        return responses[1][0]
                    return random.choice(responses[1])

        return random.choice(self.knowledge_base["default"][1])

    def chat(self):
        print(f"{self.name}: Hello! Welcome to HDFC Bank Virtual Assistance. How can I assist you today?")
        while True:
            user_input = input("You: ")
            if user_input.lower() == "exit":
                print(f"{self.name}: Thank you for using HDFC Bank Virtual Assistance. Goodbye!")
                break
            response = self.get_response(user_input)
            print(f"{self.name}: {response}")


if __name__ == "__main__":
    chatbot = Chatbot(name="EVA", use_regex=True, csv_file="fake_accounts.csv")
    chatbot.chat()
