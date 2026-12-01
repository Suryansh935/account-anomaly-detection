from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.models.account import Account
from app.schemas.account import AccountResponse
from fastapi import APIRouter, Depends, HTTPException

router = APIRouter()


@router.get("/accounts", response_model=list[AccountResponse])
def get_accounts(db: Session = Depends(get_db)):

    accounts = db.query(Account).all()

    return accounts


@router.get("/accounts/{account_id}", response_model=AccountResponse)
def get_account_by_id(account_id: int, db: Session = Depends(get_db)):

    account = db.query(Account).filter(
        Account.account_id == account_id
    ).first()

    if account is None:
        raise HTTPException(
            status_code=404,
            detail="Account not found"
        )

    return account


@router.get("/files/{file_id}/accounts", response_model=list[AccountResponse])
def get_accounts_by_file(file_id: str, db: Session = Depends(get_db)):

    accounts = db.query(Account).filter(
        Account.file_id == file_id
    ).all()

    return accounts