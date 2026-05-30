from pydantic import BaseModel, Field, field_validator
from datetime import datetime
from typing import Literal


# ── Account ───────────────────────────────────────────────────────────────────

class AccountCreate(BaseModel):
    username: str = Field(..., min_length=3, max_length=50, examples=["joao_silva"])
    password: str = Field(..., min_length=6, examples=["senha123"])


class AccountResponse(BaseModel):
    id: int
    username: str
    balance: float
    created_at: datetime

    model_config = {"from_attributes": True}


# ── Transaction ───────────────────────────────────────────────────────────────

class TransactionCreate(BaseModel):
    type: Literal["DEPOSIT", "WITHDRAWAL"] = Field(
        ..., examples=["DEPOSIT"], description="Tipo da transação: DEPOSIT ou WITHDRAWAL"
    )
    amount: float = Field(..., gt=0, examples=[100.0], description="Valor da transação (deve ser positivo)")

    @field_validator("amount")
    @classmethod
    def amount_must_be_positive(cls, v: float) -> float:
        if v <= 0:
            raise ValueError("O valor da transação deve ser positivo.")
        return round(v, 2)


class TransactionResponse(BaseModel):
    id: int
    account_id: int
    type: str
    amount: float
    balance_after: float
    created_at: datetime

    model_config = {"from_attributes": True}


# ── Auth ──────────────────────────────────────────────────────────────────────

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class UserLogin(BaseModel):
    username: str
    password: str
