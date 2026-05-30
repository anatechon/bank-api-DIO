from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List

from database import get_db, init_db
from models import Account, Transaction
from schemas import (
    AccountCreate, AccountResponse,
    TransactionCreate, TransactionResponse,
    Token, UserLogin
)
from auth import create_access_token, verify_token, hash_password, verify_password
from crud import (
    create_account, get_account, get_account_by_username,
    create_transaction, get_account_transactions
)

app = FastAPI(
    title="API Bancária Assíncrona",
    description="API RESTful assíncrona para gerenciamento de operações bancárias (depósitos e saques) com autenticação JWT.",
    version="1.0.0",
    contact={"name": "DIO Challenge"}
)

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="auth/login")


@app.on_event("startup")
async def startup():
    await init_db()


# ── Auth ──────────────────────────────────────────────────────────────────────

@app.post("/auth/register", response_model=AccountResponse, status_code=201,
          summary="Registrar nova conta", tags=["Auth"])
async def register(data: AccountCreate, db: AsyncSession = Depends(get_db)):
    """Cria uma nova conta corrente com saldo inicial zero."""
    existing = await get_account_by_username(db, data.username)
    if existing:
        raise HTTPException(status_code=400, detail="Username já cadastrado.")
    account = await create_account(db, data)
    return account


@app.post("/auth/login", response_model=Token, summary="Login e obtenção de JWT", tags=["Auth"])
async def login(form: OAuth2PasswordRequestForm = Depends(), db: AsyncSession = Depends(get_db)):
    """Autentica o usuário e retorna um token JWT."""
    account = await get_account_by_username(db, form.username)
    if not account or not verify_password(form.password, account.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Credenciais inválidas.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    token = create_access_token({"sub": str(account.id)})
    return {"access_token": token, "token_type": "bearer"}


# ── Dependency ────────────────────────────────────────────────────────────────

async def get_current_account(
    token: str = Depends(oauth2_scheme),
    db: AsyncSession = Depends(get_db)
) -> Account:
    payload = verify_token(token)
    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token inválido ou expirado.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    account = await get_account(db, int(payload["sub"]))
    if not account:
        raise HTTPException(status_code=404, detail="Conta não encontrada.")
    return account


# ── Transactions ──────────────────────────────────────────────────────────────

@app.post("/transactions", response_model=TransactionResponse, status_code=201,
          summary="Cadastrar transação (depósito ou saque)", tags=["Transactions"])
async def new_transaction(
    data: TransactionCreate,
    current: Account = Depends(get_current_account),
    db: AsyncSession = Depends(get_db)
):
    """
    Registra um depósito (`DEPOSIT`) ou saque (`WITHDRAWAL`) na conta autenticada.

    - Valores negativos são rejeitados.
    - Saques com saldo insuficiente são rejeitados.
    """
    transaction = await create_transaction(db, current, data)
    return transaction


@app.get("/transactions/statement", response_model=List[TransactionResponse],
         summary="Extrato da conta", tags=["Transactions"])
async def statement(
    current: Account = Depends(get_current_account),
    db: AsyncSession = Depends(get_db)
):
    """Retorna todas as transações da conta autenticada, da mais recente para a mais antiga."""
    return await get_account_transactions(db, current.id)


# ── Account ───────────────────────────────────────────────────────────────────

@app.get("/accounts/me", response_model=AccountResponse,
         summary="Dados da conta autenticada", tags=["Account"])
async def me(current: Account = Depends(get_current_account)):
    """Retorna os dados e saldo atual da conta autenticada."""
    return current
