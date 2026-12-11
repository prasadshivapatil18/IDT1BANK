import re
from typing import Optional, List
from datetime import datetime
from pydantic import BaseModel, EmailStr, Field, field_validator

# UPI ID format: localpart@bankhandle (e.g. rahul@simplebank, user@oksbi)
UPI_ID_PATTERN = re.compile(r'^[a-zA-Z0-9._-]+@[a-zA-Z0-9]+$')

def validate_upi_id(upi_id: str) -> bool:
    return bool(UPI_ID_PATTERN.match(upi_id))

# User Schemas
class UserRegister(BaseModel):
    full_name: str = Field(..., min_length=2, max_length=100)
    email: EmailStr
    phone: str
    password: str = Field(..., min_length=6)
    custom_upi_suffix: Optional[str] = None  # e.g. "rahul" -> rahul@simplebank

    @field_validator("phone")
    @classmethod
    def validate_phone(cls, v):
        cleaned = re.sub(r'\D', '', v)
        if len(cleaned) < 10:
            raise ValueError("Phone number must have at least 10 digits.")
        return cleaned

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class UserProfile(BaseModel):
    id: int
    full_name: str
    email: str
    phone: str
    account_number: str
    ifsc_code: str
    upi_id: str
    balance: float
    created_at: datetime

    class Config:
        from_attributes = True

class PasswordChange(BaseModel):
    old_password: str
    new_password: str = Field(..., min_length=6)

class ProfileUpdate(BaseModel):
    full_name: Optional[str] = None
    phone: Optional[str] = None
    upi_id: Optional[str] = None  # Allow changing UPI ID

    @field_validator("upi_id")
    @classmethod
    def validate_upi(cls, v):
        if v and not validate_upi_id(v):
            raise ValueError("Invalid UPI ID format. Use format: name@bankhandle")
        return v.lower() if v else v

# Transaction Schemas
class SendMoneyRequest(BaseModel):
    receiver_identifier: str  # UPI ID, email, phone, or account_number
    amount: float = Field(..., gt=0)
    note: Optional[str] = None

class UPIPaymentRequest(BaseModel):
    """Standard UPI-compatible payment request"""
    pa: str  # payee UPI ID (VPA)
    am: float = Field(..., gt=0)  # amount
    tn: Optional[str] = None  # transaction note
    cu: str = "INR"  # currency

    @field_validator("pa")
    @classmethod
    def validate_payee_upi(cls, v):
        if not validate_upi_id(v):
            raise ValueError("Invalid UPI VPA (Virtual Payment Address). Format: name@bankhandle")
        return v.lower()

    @field_validator("am")
    @classmethod
    def validate_amount(cls, v):
        if v <= 0:
            raise ValueError("Amount must be greater than 0")
        return round(v, 2)

class DepositRequest(BaseModel):
    amount: float = Field(..., gt=0)

class WithdrawRequest(BaseModel):
    amount: float = Field(..., gt=0)

class TransactionResponse(BaseModel):
    id: int
    transaction_id: str
    sender_id: Optional[int]
    receiver_id: Optional[int]
    sender_name: Optional[str] = None
    receiver_name: Optional[str] = None
    sender_upi: Optional[str] = None
    receiver_upi: Optional[str] = None
    amount: float
    transaction_type: str
    description: Optional[str]
    status: str
    created_at: datetime
    upi_ref: Optional[str] = None  # UPI Reference Number

    class Config:
        from_attributes = True

class BalanceResponse(BaseModel):
    balance: float
    account_number: str
    ifsc_code: str
    upi_id: str

# Auth Token Schemas
class Token(BaseModel):
    access_token: str
    token_type: str
    user: UserProfile

class TokenData(BaseModel):
    user_id: Optional[int] = None
