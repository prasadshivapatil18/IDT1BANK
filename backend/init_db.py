import os
import sys
from backend.database import SessionLocal, Base, engine
from backend import crud, schemas, models

def init_db(reset: bool = True):
    if reset:
        print("Resetting database...")
        Base.metadata.drop_all(bind=engine)
        Base.metadata.create_all(bind=engine)

    db = SessionLocal()

    # Check if demo users exist
    if db.query(models.User).filter(models.User.email == "rahul@demo.com").first():
        print("Demo data already initialized.")
        db.close()
        return

    print("Creating demo users...")
    demo_users_data = [
        {
            "full_name": "Rahul Sharma",
            "email": "rahul@demo.com",
            "phone": "9876543210",
            "password": "password123",
            "balance": 0.0
        },
        {
            "full_name": "Priya Patel",
            "email": "priya@demo.com",
            "phone": "9876543211",
            "password": "password123",
            "balance": 0.0
        },
        {
            "full_name": "Arjun Kumar",
            "email": "arjun@demo.com",
            "phone": "9876543212",
            "password": "password123",
            "balance": 0.0
        }
    ]

    for udata in demo_users_data:
        reg_schema = schemas.UserRegister(
            full_name=udata["full_name"],
            email=udata["email"],
            phone=udata["phone"],
            password=udata["password"]
        )
        user = crud.create_user(db, reg_schema)
        user.balance = udata["balance"]
        db.commit()
        db.refresh(user)

    print("Database initialization completed with all balances and transactions set to 0!")
    db.close()

if __name__ == "__main__":
    init_db()
