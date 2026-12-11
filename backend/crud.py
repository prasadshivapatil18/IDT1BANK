import random
import uuid
import datetime
from typing import Optional, List
from sqlalchemy.orm import Session
from sqlalchemy import or_, desc, and_

from backend import models, schemas
from backend.auth import get_password_hash, verify_password

def generate_account_number() -> str:
    return f"1000{random.randint(100000, 999999)}"

def generate_txn_id() -> str:
    return f"TXN{uuid.uuid4().hex[:8].upper()}"

# User CRUD
def get_user_by_email(db: Session, email: str) -> Optional[models.User]:
    return db.query(models.User).filter(models.User.email == email.lower()).first()

def get_user_by_phone(db: Session, phone: str) -> Optional[models.User]:
    return db.query(models.User).filter(models.User.phone == phone).first()

def get_user_by_identifier(db: Session, identifier: str) -> Optional[models.User]:
    identifier_clean = identifier.strip().lower()
    return db.query(models.User).filter(
        or_(
            models.User.email == identifier_clean,
            models.User.phone == identifier.strip(),
            models.User.account_number == identifier.strip(),
            models.User.upi_id == identifier_clean
        )
    ).first()

def create_user(db: Session, user: schemas.UserRegister) -> models.User:
    hashed_pwd = get_password_hash(user.password)
    acc_num = generate_account_number()

    # Build UPI ID: prefer custom suffix, else derive from email username
    base_suffix = (
        user.custom_upi_suffix.strip().lower()
        if user.custom_upi_suffix
        else user.email.split('@')[0].lower()
    )
    # Ensure UPI uniqueness by appending random digits if needed
    upi_candidate = f"{base_suffix}@simplebank"
    existing = db.query(models.User).filter(models.User.upi_id == upi_candidate).first()
    if existing:
        upi_candidate = f"{base_suffix}{random.randint(10,99)}@simplebank"

    db_user = models.User(
        full_name=user.full_name.strip(),
        email=user.email.lower().strip(),
        phone=user.phone.strip(),
        password_hash=hashed_pwd,
        account_number=acc_num,
        ifsc_code="SIMP0001001",
        upi_id=upi_candidate,
        balance=0.0
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

def authenticate_user(db: Session, email: str, password: str) -> Optional[models.User]:
    user = get_user_by_email(db, email)
    if not user:
        return None
    if not verify_password(password, user.password_hash):
        return None
    return user

# Banking Operations
def deposit_money(db: Session, user_id: int, amount: float) -> models.Transaction:
    user = db.query(models.User).filter(models.User.id == user_id).with_for_update().first()
    user.balance += amount

    txn = models.Transaction(
        transaction_id=generate_txn_id(),
        sender_id=None,
        receiver_id=user.id,
        amount=amount,
        transaction_type=models.TransactionType.DEPOSIT.value,
        description="Demo Account Deposit",
        status=models.TransactionStatus.SUCCESS.value
    )
    db.add(txn)
    db.commit()
    db.refresh(txn)
    return txn

def withdraw_money(db: Session, user_id: int, amount: float) -> models.Transaction:
    user = db.query(models.User).filter(models.User.id == user_id).with_for_update().first()
    if user.balance < amount:
        raise ValueError("You don't have enough balance for this transaction.")

    user.balance -= amount

    txn = models.Transaction(
        transaction_id=generate_txn_id(),
        sender_id=user.id,
        receiver_id=None,
        amount=amount,
        transaction_type=models.TransactionType.WITHDRAW.value,
        description="Demo Cash Withdrawal",
        status=models.TransactionStatus.SUCCESS.value
    )
    db.add(txn)
    db.commit()
    db.refresh(txn)
    return txn

def send_money(db: Session, sender_id: int, receiver_identifier: str, amount: float, note: Optional[str] = None) -> models.Transaction:
    sender = db.query(models.User).filter(models.User.id == sender_id).with_for_update().first()
    receiver = get_user_by_identifier(db, receiver_identifier)

    if not receiver:
        raise ValueError(
            f"Receiver '{receiver_identifier}' not found. "
            "Enter a valid UPI ID (e.g. name@simplebank), email, phone, or account number."
        )
    
    if sender.id == receiver.id:
        raise ValueError("You cannot send money to yourself.")

    if sender.balance < amount:
        raise ValueError("You don't have enough balance for this transaction.")

    sender.balance -= amount
    receiver.balance += amount

    description = f"Payment to {receiver.full_name}"
    if note:
        description += f" ({note})"

    txn = models.Transaction(
        transaction_id=generate_txn_id(),
        sender_id=sender.id,
        receiver_id=receiver.id,
        amount=amount,
        transaction_type=models.TransactionType.SEND.value,
        description=description,
        status=models.TransactionStatus.SUCCESS.value
    )
    db.add(txn)
    db.commit()
    db.refresh(txn)
    return txn

def get_user_transactions(
    db: Session,
    user_id: int,
    query: Optional[str] = None,
    txn_type: Optional[str] = None,
    limit: int = 100
) -> List[models.Transaction]:
    tx_query = db.query(models.Transaction).filter(
        or_(
            models.Transaction.sender_id == user_id,
            models.Transaction.receiver_id == user_id
        )
    )

    if txn_type and txn_type.upper() != "ALL":
        tx_query = tx_query.filter(models.Transaction.transaction_type == txn_type.upper())

    if query:
        search_pattern = f"%{query}%"
        tx_query = tx_query.filter(
            or_(
                models.Transaction.transaction_id.ilike(search_pattern),
                models.Transaction.description.ilike(search_pattern)
            )
        )

    return tx_query.order_by(desc(models.Transaction.created_at)).limit(limit).all()

def format_transaction_response(txn: models.Transaction, db: Session) -> dict:
    sender_name = None
    sender_upi = None
    receiver_name = None
    receiver_upi = None

    if txn.sender_id:
        sender = db.query(models.User).filter(models.User.id == txn.sender_id).first()
        if sender:
            sender_name = sender.full_name
            sender_upi = sender.upi_id
    if txn.receiver_id:
        receiver = db.query(models.User).filter(models.User.id == txn.receiver_id).first()
        if receiver:
            receiver_name = receiver.full_name
            receiver_upi = receiver.upi_id

    return {
        "id": txn.id,
        "transaction_id": txn.transaction_id,
        "upi_ref": getattr(txn, 'upi_ref', None),
        "sender_id": txn.sender_id,
        "receiver_id": txn.receiver_id,
        "sender_name": sender_name,
        "receiver_name": receiver_name,
        "sender_upi": sender_upi,
        "receiver_upi": receiver_upi,
        "amount": txn.amount,
        "transaction_type": txn.transaction_type,
        "description": txn.description,
        "status": txn.status,
        "created_at": txn.created_at
    }
