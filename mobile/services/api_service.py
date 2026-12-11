import os
import tempfile
import requests

API_BASE_URL = os.getenv("API_BASE_URL", "http://127.0.0.1:8000")

class ApiService:
    def __init__(self):
        self.token = None
        self.user = None

    def set_token(self, token: str):
        self.token = token

    def get_headers(self):
        if self.token:
            return {"Authorization": f"Bearer {self.token}"}
        return {}

    # ─── AUTH ───────────────────────────────────────────────────────
    def login(self, email: str, password: str):
        url = f"{API_BASE_URL}/auth/login"
        payload = {"email": email, "password": password}
        try:
            res = requests.post(url, json=payload, timeout=5)
            if res.status_code == 200:
                data = res.json()
                self.token = data["access_token"]
                self.user = data["user"]
                return True, "Login successful", data
            else:
                detail = res.json().get("detail", "Incorrect email or password.")
                return False, detail, None
        except requests.exceptions.RequestException:
            return False, "Unable to connect to banking server. Please check your connection.", None

    def register(self, full_name: str, email: str, phone: str, password: str, custom_upi_suffix: str = ""):
        url = f"{API_BASE_URL}/auth/register"
        payload = {
            "full_name": full_name,
            "email": email,
            "phone": phone,
            "password": password
        }
        if custom_upi_suffix:
            payload["custom_upi_suffix"] = custom_upi_suffix.strip().lower()
        try:
            res = requests.post(url, json=payload, timeout=5)
            if res.status_code == 201:
                return True, "Account created successfully!", res.json()
            else:
                err_data = res.json()
                detail = err_data.get("detail", "Registration failed.")
                if isinstance(detail, list):
                    msg_parts = [item.get("msg", "Invalid input") for item in detail]
                    detail = "; ".join(msg_parts)
                return False, str(detail), None
        except requests.exceptions.RequestException:
            return False, "Unable to connect to banking server.", None

    # ─── ACCOUNT ───────────────────────────────────────────────────
    def get_balance(self):
        url = f"{API_BASE_URL}/account/balance"
        try:
            res = requests.get(url, headers=self.get_headers(), timeout=5)
            if res.status_code == 200:
                return True, res.json()
            return False, res.json().get("detail", "Failed to fetch balance")
        except requests.exceptions.RequestException:
            return False, "Connection error"

    def get_me(self):
        url = f"{API_BASE_URL}/users/me"
        try:
            res = requests.get(url, headers=self.get_headers(), timeout=5)
            if res.status_code == 200:
                self.user = res.json()
                return True, self.user
            return False, None
        except requests.exceptions.RequestException:
            return False, None

    def change_password(self, old_password: str, new_password: str):
        url = f"{API_BASE_URL}/users/change-password"
        payload = {"old_password": old_password, "new_password": new_password}
        try:
            res = requests.post(url, json=payload, headers=self.get_headers(), timeout=5)
            if res.status_code == 200:
                return True, "Password changed successfully!"
            return False, res.json().get("detail", "Failed to change password.")
        except requests.exceptions.RequestException:
            return False, "Unable to connect to banking server."

    # ─── TRANSACTIONS ───────────────────────────────────────────────
    def send_money(self, receiver_identifier: str, amount: float, note: str = ""):
        """Send money via email, phone, account number, or UPI ID."""
        url = f"{API_BASE_URL}/transactions/send"
        payload = {
            "receiver_identifier": receiver_identifier,
            "amount": amount,
            "note": note
        }
        try:
            res = requests.post(url, json=payload, headers=self.get_headers(), timeout=5)
            if res.status_code == 200:
                return True, "Money sent successfully!", res.json()
            else:
                detail = res.json().get("detail", "Transaction failed.")
                return False, detail, None
        except requests.exceptions.RequestException:
            return False, "Unable to connect to banking server.", None

    def send_money_upi(self, pa: str, amount: float, tn: str = ""):
        """
        UPI-standard payment: POST /transactions/upi/pay
        pa = payee UPI VPA (e.g. rahul@simplebank)
        am = amount in INR
        tn = transaction note
        """
        url = f"{API_BASE_URL}/transactions/upi/pay"
        payload = {
            "pa": pa.strip().lower(),
            "am": amount,
            "tn": tn or f"UPI Payment to {pa}",
            "cu": "INR"
        }
        try:
            res = requests.post(url, json=payload, headers=self.get_headers(), timeout=5)
            if res.status_code == 200:
                data = res.json()
                upi_ref = data.get("upi_ref", "N/A")
                return True, f"UPI Payment successful! Ref: {upi_ref}", data
            else:
                detail = res.json().get("detail", "UPI payment failed.")
                return False, detail, None
        except requests.exceptions.RequestException:
            return False, "Unable to connect to banking server.", None

    def validate_upi_id(self, upi_id: str):
        """Check if a UPI ID is registered in SimpleBank."""
        url = f"{API_BASE_URL}/transactions/upi/validate"
        try:
            res = requests.get(url, headers=self.get_headers(), params={"upi_id": upi_id}, timeout=5)
            if res.status_code == 200:
                return True, res.json()
            return False, None
        except requests.exceptions.RequestException:
            return False, None

    def deposit(self, amount: float):
        url = f"{API_BASE_URL}/transactions/deposit"
        payload = {"amount": amount}
        try:
            res = requests.post(url, json=payload, headers=self.get_headers(), timeout=5)
            if res.status_code == 200:
                return True, "Demo deposit successful!", res.json()
            else:
                detail = res.json().get("detail", "Deposit failed.")
                return False, detail, None
        except requests.exceptions.RequestException:
            return False, "Unable to connect to banking server.", None

    def withdraw(self, amount: float):
        url = f"{API_BASE_URL}/transactions/withdraw"
        payload = {"amount": amount}
        try:
            res = requests.post(url, json=payload, headers=self.get_headers(), timeout=5)
            if res.status_code == 200:
                return True, "Withdrawal successful!", res.json()
            else:
                detail = res.json().get("detail", "Withdrawal failed.")
                return False, detail, None
        except requests.exceptions.RequestException:
            return False, "Unable to connect to banking server.", None

    def get_transactions(self, query: str = "", txn_type: str = ""):
        url = f"{API_BASE_URL}/transactions"
        params = {}
        if query:
            params["query"] = query
        if txn_type and txn_type != "ALL":
            params["type"] = txn_type
        try:
            res = requests.get(url, headers=self.get_headers(), params=params, timeout=5)
            if res.status_code == 200:
                return True, res.json()
            return False, []
        except requests.exceptions.RequestException:
            return False, []

    def download_qr(self, amount: float = None, note: str = ""):
        """Download a UPI-standard QR PNG. Optionally embed amount and note."""
        url = f"{API_BASE_URL}/transactions/qr/payment"
        params = {}
        if amount:
            params["amount"] = amount
        if note:
            params["note"] = note
        try:
            res = requests.get(url, headers=self.get_headers(), params=params, timeout=5)
            if res.status_code == 200:
                temp_path = os.path.join(tempfile.gettempdir(), "my_upi_qr.png")
                with open(temp_path, "wb") as f:
                    f.write(res.content)
                return True, temp_path
            return False, None
        except requests.exceptions.RequestException:
            return False, None

    def logout(self):
        self.token = None
        self.user = None

api_service = ApiService()
