import io
import os
import random
import string
import tempfile
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from fastapi.responses import FileResponse, Response
from sqlalchemy.orm import Session
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas

from backend.database import get_db
from backend import schemas, models, crud
from backend.auth import get_current_user

router = APIRouter(prefix="/transactions", tags=["Transactions"])


def generate_upi_ref() -> str:
    """Generate a 12-digit UPI Reference Number (like real UPI systems)."""
    return ''.join(random.choices(string.digits, k=12))


# ─────────────────────────────────────────────
#  SEND MONEY  (also handles UPI ID as target)
# ─────────────────────────────────────────────
@router.post("/send", response_model=schemas.TransactionResponse)
def send_money_endpoint(
    req: schemas.SendMoneyRequest,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    try:
        txn = crud.send_money(
            db=db,
            sender_id=current_user.id,
            receiver_identifier=req.receiver_identifier,
            amount=req.amount,
            note=req.note
        )
        return crud.format_transaction_response(txn, db)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


# ─────────────────────────────────────────────
#  UPI-STANDARD PAYMENT  (pa/am/tn/cu fields)
# ─────────────────────────────────────────────
@router.post("/upi/pay", response_model=schemas.TransactionResponse)
def upi_payment_endpoint(
    req: schemas.UPIPaymentRequest,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    UPI-compatible payment endpoint.
    Accepts payee UPI Virtual Payment Address (VPA), amount, and optional note.
    Equivalent to: upi://pay?pa={pa}&am={am}&tn={tn}&cu=INR
    """
    try:
        txn = crud.send_money(
            db=db,
            sender_id=current_user.id,
            receiver_identifier=req.pa,  # UPI VPA lookup
            amount=req.am,
            note=req.tn or f"UPI Payment to {req.pa}"
        )
        # Assign a UPI Reference Number
        txn.upi_ref = generate_upi_ref()
        db.commit()
        db.refresh(txn)
        return crud.format_transaction_response(txn, db)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


# ─────────────────────────────────────────────
#  DEPOSIT / WITHDRAW
# ─────────────────────────────────────────────
@router.post("/deposit", response_model=schemas.TransactionResponse)
def deposit_endpoint(
    req: schemas.DepositRequest,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    txn = crud.deposit_money(db=db, user_id=current_user.id, amount=req.amount)
    return crud.format_transaction_response(txn, db)


@router.post("/withdraw", response_model=schemas.TransactionResponse)
def withdraw_endpoint(
    req: schemas.WithdrawRequest,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    try:
        txn = crud.withdraw_money(db=db, user_id=current_user.id, amount=req.amount)
        return crud.format_transaction_response(txn, db)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


# ─────────────────────────────────────────────
#  LIST / SEARCH TRANSACTIONS
# ─────────────────────────────────────────────
@router.get("", response_model=List[schemas.TransactionResponse])
def get_transactions_endpoint(
    query: Optional[str] = Query(None, description="Search keyword"),
    type: Optional[str] = Query(None, description="Filter by type: SEND, RECEIVE, DEPOSIT, WITHDRAW"),
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    transactions = crud.get_user_transactions(
        db=db,
        user_id=current_user.id,
        query=query,
        txn_type=type
    )
    return [crud.format_transaction_response(txn, db) for txn in transactions]


# ─────────────────────────────────────────────
#  TRANSACTION DETAIL
# ─────────────────────────────────────────────
@router.get("/{transaction_id}", response_model=schemas.TransactionResponse)
def get_transaction_detail(
    transaction_id: str,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    txn = db.query(models.Transaction).filter(
        models.Transaction.transaction_id == transaction_id
    ).first()
    if not txn:
        raise HTTPException(status_code=404, detail="Transaction not found.")
    if txn.sender_id != current_user.id and txn.receiver_id != current_user.id:
        raise HTTPException(status_code=403, detail="Unauthorized access to this transaction.")
    return crud.format_transaction_response(txn, db)


# ─────────────────────────────────────────────
#  PDF RECEIPT
# ─────────────────────────────────────────────
@router.get("/{transaction_id}/pdf")
def download_receipt_pdf(
    transaction_id: str,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    txn = db.query(models.Transaction).filter(
        models.Transaction.transaction_id == transaction_id
    ).first()
    if not txn:
        raise HTTPException(status_code=404, detail="Transaction not found.")
    if txn.sender_id != current_user.id and txn.receiver_id != current_user.id:
        raise HTTPException(status_code=403, detail="Unauthorized access to this transaction.")

    formatted = crud.format_transaction_response(txn, db)
    temp_dir = tempfile.gettempdir()
    pdf_path = os.path.join(temp_dir, f"Receipt_{transaction_id}.pdf")

    c = canvas.Canvas(pdf_path, pagesize=letter)
    c.setFont("Helvetica-Bold", 20)
    c.drawString(100, 750, "SIMPLEBANK - TRANSACTION RECEIPT")
    c.setLineWidth(1)
    c.line(100, 740, 500, 740)

    c.setFont("Helvetica", 12)
    y = 700
    c.drawString(100, y, f"Transaction ID : {formatted['transaction_id']}"); y -= 25
    if formatted.get("upi_ref"):
        c.drawString(100, y, f"UPI Ref No     : {formatted['upi_ref']}"); y -= 25
    c.drawString(100, y, f"Date & Time    : {formatted['created_at'].strftime('%d %b %Y, %I:%M %p')}"); y -= 25
    c.drawString(100, y, f"Type           : {formatted['transaction_type']}"); y -= 25
    c.drawString(100, y, f"Amount         : Rs.{formatted['amount']:,.2f}"); y -= 25
    c.drawString(100, y, f"Status         : {formatted['status']}"); y -= 25
    c.drawString(100, y, f"Description    : {formatted['description'] or 'N/A'}"); y -= 25
    if formatted.get("sender_name"):
        c.drawString(100, y, f"Sender         : {formatted['sender_name']} ({formatted.get('sender_upi', '')})"); y -= 25
    if formatted.get("receiver_name"):
        c.drawString(100, y, f"Receiver       : {formatted['receiver_name']} ({formatted.get('receiver_upi', '')})"); y -= 25

    c.setFont("Helvetica-Oblique", 10)
    c.drawString(100, y - 40, "This is a demo receipt from SimpleBank. Not a real financial document.")
    c.save()

    return FileResponse(pdf_path, media_type="application/pdf", filename=f"Receipt_{transaction_id}.pdf")


# ─────────────────────────────────────────────
#  UPI QR CODE  (Standard UPI deep-link)
# ─────────────────────────────────────────────
@router.get("/qr/payment")
def generate_payment_qr(
    amount: Optional[float] = Query(None, description="Optional amount to embed in QR"),
    note: Optional[str] = Query(None, description="Optional transaction note"),
    current_user: models.User = Depends(get_current_user)
):
    """
    Returns a UPI-standard QR code PNG.
    URI format: upi://pay?pa=VPA&pn=NAME&am=AMOUNT&tn=NOTE&cu=INR
    This QR is scannable by GPay, PhonePe, Paytm, BHIM etc.
    """
    import qrcode

    upi_uri = f"upi://pay?pa={current_user.upi_id}&pn={current_user.full_name.replace(' ', '%20')}&cu=INR"
    if amount:
        upi_uri += f"&am={amount:.2f}"
    if note:
        upi_uri += f"&tn={note.replace(' ', '%20')}"

    qr = qrcode.QRCode(
        version=2,
        error_correction=qrcode.constants.ERROR_CORRECT_M,
        box_size=10,
        border=4
    )
    qr.add_data(upi_uri)
    qr.make(fit=True)
    img = qr.make_image(fill_color="#1a237e", back_color="white")

    buf = io.BytesIO()
    img.save(buf, format="PNG")
    buf.seek(0)

    return Response(content=buf.getvalue(), media_type="image/png")


# ─────────────────────────────────────────────
#  VALIDATE UPI ID
# ─────────────────────────────────────────────
@router.get("/upi/validate")
def validate_upi_id_endpoint(
    upi_id: str = Query(..., description="UPI VPA to validate, e.g. rahul@simplebank"),
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """Check if a UPI ID belongs to a registered SimpleBank user."""
    from backend.schemas import validate_upi_id as check_format
    if not check_format(upi_id):
        return {"valid": False, "registered": False, "message": "Invalid UPI ID format"}
    
    user = db.query(models.User).filter(
        models.User.upi_id == upi_id.lower()
    ).first()
    if user:
        return {
            "valid": True,
            "registered": True,
            "name": user.full_name,
            "upi_id": user.upi_id
        }
    return {
        "valid": True,
        "registered": False,
        "message": "UPI ID not found in SimpleBank. External UPI (simulated)."
    }
