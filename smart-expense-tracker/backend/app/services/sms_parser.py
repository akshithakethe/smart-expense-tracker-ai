import re

class SMSExpenseParser:
    def parse_bank_sms(self, sms_text):
        patterns = [
            r'Rs\.?(\d+(?:\.\d{2})?) (?:debited|spent|paid).*?(?:to|at)\s+(\w+)',
            r'(?:debited|spent|paid)\s+Rs\.?(\d+(?:\.\d{2})?)\s+(?:to|for|at)\s+(\w+)',
            r'(?:₹|Rs\.?)\s*(\d+(?:\.\d{2})?)\s*(?:debited|spent).*?(\w+)',
        ]
        for pattern in patterns:
            match = re.search(pattern, sms_text, re.IGNORECASE)
            if match:
                return {"success": True, "amount": float(match.group(1)), "merchant": match.group(2)}
        return {"success": False, "message": "Could not parse SMS"}
    
    def parse_upi_message(self, upi_text):
        patterns = [
            r'₹(\d+(?:\.\d{2})?)\s+(?:paid|sent)\s+to\s+(\w+)',
            r'(?:paid|sent)\s+₹(\d+(?:\.\d{2})?)\s+to\s+(\w+)',
        ]
        for pattern in patterns:
            match = re.search(pattern, upi_text, re.IGNORECASE)
            if match:
                return {"success": True, "amount": float(match.group(1)), "merchant": match.group(2)}
        return {"success": False, "message": "Could not parse UPI message"}
