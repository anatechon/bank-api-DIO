from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from fastapi import HTTPException

from models import Account, Transaction, TransactionType
from schemas import AccountCreate, TransactionCreate
from auth import hash_password


async def create_account(db: AsyncSession, data: AccountCreate) -> Account:
    account = Account(
        username=data.username,
        hashed_password=hash_password(data.password),
        balance=0.0
    )
    db.add(account)
    await db.commit()
    await db.refresh(account)
    return account


async def get_account(db: AsyncSession, account_id: int) -> Account | None:
    result = await db.execute(select(Account).where(Account.id == account_id))
    return result.scalar_one_or_none()


async def get_account_by_username(db: AsyncSession, username: str) -> Account | None:
    result = await db.execute(select(Account).where(Account.username == username))
    return result.scalar_one_or_none()


async def create_transaction(db: AsyncSession, account: Account, data: TransactionCreate) -> Transaction:
    if data.type == "WITHDRAWAL":
        if account.balance < data.amount:
            raise HTTPException(
                status_code=422,
                detail=f"Saldo insuficiente. Saldo atual: R$ {account.balance:.2f}"
            )
        account.balance = round(account.balance - data.amount, 2)
    else:
        account.balance = round(account.balance + data.amount, 2)

    transaction = Transaction(
        account_id=account.id,
        type=TransactionType(data.type),
        amount=data.amount,
        balance_after=account.balance
    )
    db.add(transaction)
    await db.commit()
    await db.refresh(transaction)
    return transaction


async def get_account_transactions(db: AsyncSession, account_id: int) -> list[Transaction]:
    result = await db.execute(
        select(Transaction)
        .where(Transaction.account_id == account_id)
        .order_by(Transaction.created_at.desc())
    )
    return result.scalars().all()
