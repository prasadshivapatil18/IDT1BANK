# Simple Mobile Banking Application

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.100+-009688.svg?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy-2.0+-D71F00.svg?logo=sqlalchemy&logoColor=white)](https://www.sqlalchemy.org/)
[![KivyMD](https://img.shields.io/badge/KivyMD-1.2.0-0D47A1.svg)](https://kivymd.readthedocs.io/)
[![SQLite](https://img.shields.io/badge/SQLite-3-003B57.svg?logo=sqlite&logoColor=white)](https://www.sqlite.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

A clean, modern, full-stack educational mobile banking application built with **FastAPI**, **SQLite**, **SQLAlchemy ORM**, and **KivyMD**. 

> **Educational Disclaimer**: This project is built solely for demonstration and educational purposes. It does not connect to real banking networks, payment gateways, or live monetary settlement systems.

---

## Table of Contents

- [System Architecture](#system-architecture)
  - [High-Level Architecture](#high-level-architecture)
  - [Multi-Tier Component Breakdown](#multi-tier-component-breakdown)
  - [Sequence Flow Diagrams](#sequence-flow-diagrams)
  - [Database Schema & ER Diagram](#database-schema--er-diagram)
- [Key Features](#key-features)
- [Tech Stack](#tech-stack)
- [Project Directory Structure](#project-directory-structure)
- [Installation & Setup](#installation--setup)
- [Running the Application](#running-the-application)
- [Demo Credentials](#demo-credentials)
- [API Reference](#api-reference)
- [Automated Testing](#automated-testing)
- [Security Architecture & Integrity Controls](#security-architecture--integrity-controls)

---

## System Architecture

The application adopts a decoupled **Client-Server (N-Tier)** architecture with clear boundaries between the mobile client presentation layer, API routing, business logic, security middleware, and persistent storage.

```
┌─────────────────────────────────────────────────────────────┐
│                 KivyMD Mobile Client (UI)                   │
│   [Splash] ── [Login / Register] ── [Main Screen Manager]   │
└──────────────────────────────┬──────────────────────────────┘
                               │ HTTP / JSON (Bearer JWT)
                               ▼
┌─────────────────────────────────────────────────────────────┐
│                 FastAPI Backend Gateway                     │
│  - CORS Middleware      - Exception Handlers                │
│  - JWT Bearer Auth      - Pydantic v2 Request Validation    │
└──────────────────────────────┬──────────────────────────────┘
                               │
       ┌───────────────────────┼───────────────────────┐
       ▼                       ▼                       ▼
┌──────────────┐       ┌──────────────┐       ┌──────────────┐
│ Auth Router  │       │ User Router  │       │ Tx Router    │
│ (/auth/*)    │       │ (/users/*)   │       │ (/tx/*)      │
└──────┬───────┘       └──────┬───────┘       └──────┬───────┘
       │                      │                      │
       └──────────────────────┼──────────────────────┘
                              ▼
┌─────────────────────────────────────────────────────────────┐
│              Business Logic & Services (CRUD)               │
│  - Password Hashing (bcrypt)   - Atomic Money Transfers     │
│  - Balance Math Validation     - ReportLab PDF Generation   │
└──────────────────────────────┬──────────────────────────────┘
                               ▼
┌─────────────────────────────────────────────────────────────┐
│           Data Layer (SQLAlchemy ORM & SQLite)              │
│       [users table]                 [transactions table]    │
└─────────────────────────────────────────────────────────────┘
```

---

### High-Level Architecture

```mermaid
graph TB
    subgraph Client["Presentation Layer (Mobile Client)"]
        UI["KivyMD App UI (Window: 380x720)"]
        SM["ScreenManager\n(Splash, Login, Register, Main)"]
        APISvc["APIService Client\n(Requests Session + Token Store)"]
        UI --> SM
        SM --> APISvc
    end

    subgraph Gateway["Application Layer (FastAPI Server)"]
        FastAPIApp["FastAPI Entrypoint (main.py)"]
        CORS["CORS Middleware"]
        AuthMid["JWT Auth Dependency\n(oauth2_scheme & get_current_user)"]
        FastAPIApp --> CORS
        FastAPIApp --> AuthMid
    end

    subgraph Routers["API Route Controllers"]
        R_Auth["/auth (Register, Login, Logout)"]
        R_Users["/users (Me, Change Password)"]
        R_Account["/account (Balance)"]
        R_Tx["/transactions (Send, Deposit, Withdraw, PDF)"]
        AuthMid --> R_Auth
        AuthMid --> R_Users
        AuthMid --> R_Account
        AuthMid --> R_Tx
    end

    subgraph Logic["Business & Domain Logic (crud.py, auth.py)"]
        AuthLogic["JWT Token Handler & bcrypt Hasher"]
        TxLogic["Atomic Balance Settlement & Transfer Validation"]
        PDFGen["ReportLab PDF Receipt Engine"]
        R_Auth --> AuthLogic
        R_Users --> AuthLogic
        R_Tx --> TxLogic
        R_Tx --> PDFGen
    end

    subgraph Database["Persistence Layer (SQLite DB)"]
        ORM["SQLAlchemy 2.0 ORM Engine & SessionLocal"]
        DB[(banking.db SQLite File)]
        TxLogic --> ORM
        AuthLogic --> ORM
        ORM --> DB
    end

    APISvc -->|"REST / JSON via HTTP"| FastAPIApp
```

---

### Multi-Tier Component Breakdown

#### 1. Presentation Layer (`mobile/`)
- **Technology**: Kivy and KivyMD (Material Design for Python).
- **Simulated Form Factor**: Mobile viewport configuration (380x720 dp).
- **Navigation & Screens**:
  - `SplashScreen`: App initialization and brand animation.
  - `LoginScreen`: Credential input, demo accounts quick-fill modal.
  - `RegisterScreen`: Input validation for full name, phone number, email, and password.
  - `MainScreen`: Central dashboard containing bottom navigation (Home, Transactions, Transfer, Account/Profile).
- **API Integration (`mobile/services/api_service.py`)**: Singleton HTTP client managing JWT token lifecycle, request headers, error handling, and serialization.

#### 2. API Gateway & Controller Layer (`backend/routers/`)
- **Technology**: FastAPI with Uvicorn ASGI server.
- **Routers**:
  - `auth.py`: Handles `/auth/register`, `/auth/login`, and `/auth/logout`.
  - `users.py`: Handles `/users/me` and `/users/change-password`.
  - `account.py`: Handles `/account/balance`.
  - `transactions.py`: Handles `/transactions/send`, `/transactions/deposit`, `/transactions/withdraw`, `/transactions/`, and `/transactions/{id}/pdf`.
- **Validation**: Pydantic v2 schemas (`backend/schemas.py`) enforce type-safety, field validations, and OpenAPI documentation generation.

#### 3. Core Domain & Security Layer (`backend/auth.py`, `backend/crud.py`)
- **Authentication**: Python-JOSE encoding/decoding HS256 JWT tokens with configurable expiration (`ACCESS_TOKEN_EXPIRE_MINUTES`).
- **Cryptography**: Passlib `bcrypt` hashing with salt rounds for secure password storage.
- **Transaction Engine**: ACID-compliant balance manipulation with atomic debit/credit operations wrapped in database transactions.

#### 4. Data Layer (`backend/database.py`, `backend/models.py`)
- **Engine**: SQLite file-backed database (`banking.db`).
- **ORM**: SQLAlchemy declarative models with explicit foreign key relationships, indexation on search fields, and cascade handling.

---

### Sequence Flow Diagrams

#### A. Authentication & Token Exchange Flow
```mermaid
sequenceDiagram
    autonumber
    actor User as Mobile User
    participant App as KivyMD Client
    participant API as FastAPI Router (/auth/login)
    participant Auth as Auth Service (bcrypt/JWT)
    participant DB as SQLite Database

    User->>App: Enters Email & Password
    App->>API: POST /auth/login {username, password}
    API->>DB: Query User by Email
    DB-->>API: User Record (password_hash)
    API->>Auth: verify_password(password, password_hash)
    alt Invalid Password
        Auth-->>API: False
        API-->>App: 401 Unauthorized
        App-->>User: Display Error Snackbar
    else Valid Password
        Auth-->>API: True
        API->>Auth: create_access_token(sub=user.id)
        Auth-->>API: JWT Bearer Token
        API-->>App: 200 OK {access_token, token_type: "bearer"}
        App->>App: Store Token in APIService Session
        App-->>User: Navigate to Main Dashboard
    end
```

#### B. Peer-to-Peer Fund Transfer Flow (Atomic Transaction)
```mermaid
sequenceDiagram
    autonumber
    actor Sender as Sender (Client)
    participant API as Transactions Router
    participant CRUD as CRUD Transfer Manager
    participant DB as SQLite DB Session

    Sender->>API: POST /transactions/send (Recipient, Amount, Note) [Bearer Token]
    API->>API: Validate Token & Extract sender_id
    API->>CRUD: send_money(db, sender_id, recipient_id, amount, note)
    
    CRUD->>DB: Begin DB Transaction
    CRUD->>DB: Fetch Sender & Lock/Check Balance
    
    alt Insufficient Balance or Recipient Not Found
        CRUD-->>API: Raise HTTPException(400 Bad Request)
        API-->>Sender: Error Message ("Insufficient funds")
    else Balance Valid
        CRUD->>DB: Deduct amount from Sender balance
        CRUD->>DB: Credit amount to Receiver balance
        CRUD->>DB: Insert Transaction Record (Status: SUCCESS)
        CRUD->>DB: Commit DB Transaction
        DB-->>CRUD: Transaction Committed
        CRUD-->>API: Transaction Details (tx_id, upi_ref, timestamp)
        API-->>Sender: 200 OK (Transfer Successful)
    end
```

#### C. Transaction Receipt PDF Download Flow
```mermaid
sequenceDiagram
    autonumber
    actor User as Mobile Client
    participant API as /transactions/{id}/pdf
    participant CRUD as CRUD / ReportLab Engine
    participant DB as SQLite Database

    User->>API: GET /transactions/{id}/pdf [Bearer Token]
    API->>DB: Verify user owns transaction (sender or receiver)
    DB-->>API: Transaction & User Details
    API->>CRUD: generate_transaction_pdf(tx_data)
    CRUD->>CRUD: Draw Canvas, Format UPI/Account details, Branding & Table
    CRUD-->>API: BytesIO Stream (application/pdf)
    API-->>User: 200 OK with StreamingResponse (filename: receipt_{tx_id}.pdf)
```

---

### Database Schema & ER Diagram

```mermaid
erDiagram
    USERS ||--o{ TRANSACTIONS : "sends (sender_id)"
    USERS ||--o{ TRANSACTIONS : "receives (receiver_id)"

    USERS {
        int id PK
        string full_name
        string email UK "Indexed"
        string phone UK "Indexed"
        string password_hash
        string account_number UK "Indexed"
        string ifsc_code
        string upi_id UK "Indexed"
        float balance
        datetime created_at
    }

    TRANSACTIONS {
        int id PK
        string transaction_id UK "Indexed"
        string upi_ref UK "Indexed (12-digit)"
        int sender_id FK "Nullable for Deposits"
        int receiver_id FK "Nullable for Withdrawals"
        float amount
        string transaction_type "SEND | RECEIVE | DEPOSIT | WITHDRAW"
        string description
        string status "SUCCESS | FAILED | PENDING"
        datetime created_at
    }
```

---

## Key Features

- **User Registration & Login**: Full auth cycle with JWT and encrypted password storage.
- **Interactive Dashboard**: Real-time balance view, account number masking/unmasking, quick action cards.
- **Peer-to-Peer Transfer (Send Money)**: Send money by Email, Phone Number, or Account Number with instant balance adjustment.
- **Receive Money**: Dynamic UPI ID and Account Number sharing with quick-copy capabilities.
- **Simulated Deposit & Withdraw**: Realistic ATM/Banking simulation for testing balance fluctuations.
- **Searchable Transaction History**: Filter by transaction type (Sent, Received, Deposits, Withdrawals).
- **Downloadable PDF Receipts**: Instant vector PDF receipt generation with bank styling and transaction breakdown.
- **Profile & Security**: Update profile details, change passwords, and perform secure session invalidation.
- **Preloaded Demo Data**: Ready-to-use seed dataset with realistic user profiles and balances.

---

## Tech Stack

| Layer | Technologies |
| :--- | :--- |
| **Backend Framework** | [FastAPI](https://fastapi.tiangolo.com/) (Python 3.10+) |
| **ASGI Server** | [Uvicorn](https://www.uvicorn.org/) |
| **Database & ORM** | [SQLite](https://www.sqlite.org/), [SQLAlchemy 2.0](https://www.sqlalchemy.org/) |
| **Data Validation** | [Pydantic v2](https://docs.pydantic.dev/) |
| **Authentication & Crypto** | [Passlib (bcrypt)](https://passlib.readthedocs.io/), [python-jose (JWT)](https://python-jose.readthedocs.io/) |
| **Mobile Frontend** | [Kivy](https://kivy.org/), [KivyMD](https://kivymd.readthedocs.io/) (Material Design) |
| **Document Generation** | [ReportLab](https://www.reportlab.com/) (PDF Engine) |
| **Testing** | [Pytest](https://pytest.org/), FastAPI `TestClient` |

---

## Project Directory Structure

```
BANKING APP/
├── backend/
│   ├── __init__.py
│   ├── main.py              # FastAPI application initialization & middleware
│   ├── config.py            # Environment configuration & JWT settings
│   ├── database.py          # SQLAlchemy engine, session factory, Base model
│   ├── models.py            # SQLAlchemy database entities (User, Transaction)
│   ├── schemas.py           # Pydantic request/response validation schemas
│   ├── auth.py              # Token encoding/decoding & password hashing
│   ├── crud.py              # Database queries, atomic transactions & PDF generation
│   ├── init_db.py           # Database migration & demo data seed script
│   └── routers/
│       ├── __init__.py
│       ├── auth.py          # Authentication routes (/auth/*)
│       ├── users.py         # User management routes (/users/*)
│       ├── account.py       # Account balance routes (/account/*)
│       └── transactions.py  # Money operations & receipt routes (/transactions/*)
│
├── mobile/
│   ├── __init__.py
│   ├── main.py              # KivyMD UI application & screen manager
│   └── services/
│       ├── __init__.py
│       └── api_service.py   # REST API client bridge
│
├── tests/
│   ├── __init__.py
│   └── test_backend.py      # Automated test suite
│
├── .env.example             # Template for environment configurations
├── banking.db               # SQLite database file
├── requirements.txt         # Python package dependencies
├── README.md                # Project documentation & architecture
└── run.py                   # Master multi-process launcher
```

---

## Installation & Setup

### 1. Prerequisites
- **Python 3.10 or higher** installed on your system.
- Git (optional, for cloning).

### 2. Clone / Open the Project
```bash
cd "BANKING APP"
```

### 3. Create a Virtual Environment
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS / Linux
python3 -m venv venv
source venv/bin/activate
```

### 4. Install Dependencies
```bash
pip install -r requirements.txt
```

### 5. Seed the Database
Initialize the SQLite database and load sample demo accounts:
```bash
python backend/init_db.py
```

---

## Running the Application

### Option A: Master Launcher (Recommended)
Run both the backend API and mobile UI concurrently:
```bash
python run.py
```

### Option B: Run Services Separately

**1. Launch the Backend Server:**
```bash
python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000 --reload
```
*Interactive Swagger API Docs will be available at: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)*

**2. Launch the Mobile Application:**
```bash
python mobile/main.py
```

---

## Demo Credentials

The database is pre-seeded with the following demo user accounts:

| Name | Email | Password | Initial Balance | Account No. |
| :--- | :--- | :--- | :--- | :--- |
| **Rahul Sharma** | `rahul@demo.com` | `password123` | ₹0.00 | `1001002001` |
| **Priya Patel** | `priya@demo.com` | `password123` | ₹0.00 | `1001002002` |
| **Arjun Kumar** | `arjun@demo.com` | `password123` | ₹0.00 | `1001002003` |

> 💡 **Quick Fill**: You can click the **"Demo Accounts Quick Fill"** button directly on the mobile app's Login screen to sign in instantly without typing.

---

## API Reference

| Router | Method | Endpoint | Description | Auth Required |
| :--- | :--- | :--- | :--- | :---: |
| **Auth** | `POST` | `/auth/register` | Register a new user | ❌ No |
| **Auth** | `POST` | `/auth/login` | Login and obtain JWT Bearer token | ❌ No |
| **Auth** | `POST` | `/auth/logout` | Invalidate client session | ❌ No |
| **Users** | `GET` | `/users/me` | Fetch authenticated user profile | ✅ Yes |
| **Users** | `POST` | `/users/change-password` | Change user account password | ✅ Yes |
| **Account** | `GET` | `/account/balance` | Fetch real-time account balance | ✅ Yes |
| **Transactions** | `POST` | `/transactions/send` | Transfer money to another account | ✅ Yes |
| **Transactions** | `POST` | `/transactions/deposit` | Demo deposit funds into account | ✅ Yes |
| **Transactions** | `POST` | `/transactions/withdraw` | Demo withdraw funds from account | ✅ Yes |
| **Transactions** | `GET` | `/transactions/` | Get user transaction history with filters | ✅ Yes |
| **Transactions** | `GET` | `/transactions/{id}` | Get single transaction detail | ✅ Yes |
| **Transactions** | `GET` | `/transactions/{id}/pdf` | Stream generated PDF receipt | ✅ Yes |

---

## Automated Testing

The project includes unit and integration tests using `pytest` and `httpx`/`TestClient`.

Run the test suite:
```bash
pytest tests/test_backend.py -v
```

---

## Security Architecture & Integrity Controls

1. **Credential Protection**: Passwords are never stored in plaintext; salted hashes are generated via `passlib[bcrypt]`.
2. **Stateless Authorization**: All protected endpoints enforce token validation using OAuth2 Bearer standards with HMAC-SHA256 signatures.
3. **Transaction Isolation**: Database transfers utilize atomic operations to prevent race conditions or partial balance updates.
4. **Input Constraints**: Pydantic models validate transfer amounts ($> 0$), account numbers, and prevent self-transfers.
5. **CORS Policy**: Configured to enable controlled cross-origin access across local and simulated mobile environments.
