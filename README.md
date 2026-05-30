# API Bancária Assíncrona com FastAPI

API RESTful assíncrona para gerenciamento de operações bancárias — desafio DIO Trilha Python.

## Funcionalidades

- Cadastro e autenticação de contas (JWT)
- Depósitos e saques com validação de saldo
- Extrato completo de transações
- Documentação automática via OpenAPI (Swagger + ReDoc)
- Banco de dados assíncrono com SQLite + SQLAlchemy async

---

## 📁 Estrutura do Projeto

```
bank-api/
├── main.py          # Rotas e inicialização do FastAPI
├── database.py      # Configuração do banco de dados async
├── models.py        # Modelos SQLAlchemy (Account, Transaction)
├── schemas.py       # Schemas Pydantic (validação e serialização)
├── auth.py          # JWT e bcrypt (hash de senha)
├── crud.py          # Operações assíncronas no banco
├── requirements.txt
└── README.md
```

---

## 🚀 Passo a Passo para Rodar o Projeto

### 1. Pré-requisitos

- Python 3.11 ou superior
- Git instalado

### 2. Clone o repositório da DIO (ou fork)

```bash
git clone https://github.com/digitalinnovationone/trilha-python-dio.git
cd trilha-python-dio
```

> Ou crie seu próprio repositório no GitHub e adicione os arquivos deste projeto.

### 3. Crie e ative um ambiente virtual

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux / macOS
python -m venv venv
source venv/bin/activate
```

### 4. Instale as dependências

```bash
pip install -r requirements.txt
```

### 5. Inicie o servidor

```bash
uvicorn main:app --reload
```

O servidor estará disponível em: **http://localhost:8000**

---

## Documentação da API

Após iniciar o servidor, acesse:

- **Swagger UI** → http://localhost:8000/docs
- **ReDoc** → http://localhost:8000/redoc

---

## Como usar a API (fluxo completo)

### Passo 1 — Registrar uma conta

```http
POST /auth/register
Content-Type: application/json

{
  "username": "joao_silva",
  "password": "senha123"
}
```

**Resposta:**
```json
{
  "id": 1,
  "username": "joao_silva",
  "balance": 0.0,
  "created_at": "2024-01-15T10:00:00Z"
}
```

---

### Passo 2 — Fazer login e obter o token JWT

```http
POST /auth/login
Content-Type: application/x-www-form-urlencoded

username=joao_silva&password=senha123
```

**Resposta:**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

> ⚠️ Guarde o `access_token` — você precisará dele nas próximas requisições.

---

### Passo 3 — Fazer um depósito

```http
POST /transactions
Authorization: Bearer <seu_token_aqui>
Content-Type: application/json

{
  "type": "DEPOSIT",
  "amount": 500.00
}
```

**Resposta:**
```json
{
  "id": 1,
  "account_id": 1,
  "type": "DEPOSIT",
  "amount": 500.0,
  "balance_after": 500.0,
  "created_at": "2024-01-15T10:05:00Z"
}
```

---

### Passo 4 — Fazer um saque

```http
POST /transactions
Authorization: Bearer <seu_token_aqui>
Content-Type: application/json

{
  "type": "WITHDRAWAL",
  "amount": 150.00
}
```

---

### Passo 5 — Ver extrato

```http
GET /transactions/statement
Authorization: Bearer <seu_token_aqui>
```

---

### Passo 6 — Ver saldo atual

```http
GET /accounts/me
Authorization: Bearer <seu_token_aqui>
```

---

## Variáveis de ambiente (produção)

Em produção, substitua a `SECRET_KEY` em `auth.py` por uma variável de ambiente:

```python
import os
SECRET_KEY = os.getenv("SECRET_KEY", "fallback-inseguro")
```

E defina no seu ambiente:
```bash
export SECRET_KEY="uma-chave-muito-longa-e-aleatoria-aqui"
```

---

## Regras de negócio implementadas

| Regra | Implementação |
|---|---|
| Valor negativo rejeitado | Validator Pydantic (`gt=0`) |
| Saque com saldo insuficiente rejeitado | Verificação em `crud.py` |
| Endpoints protegidos por JWT | `Depends(get_current_account)` |
| Operações I/O assíncronas | `async/await` em todas as funções |
| Documentação OpenAPI | Automática via FastAPI |

## Autora

Feito Por Ana Tech | Como Parte Da **Trilha Python — DIO**

[![LinkedIn](https://img.shields.io/badge/LinkedIn-Perfil-0077B5?style=flat&logo=linkedin)](https://www.linkedin.com/in/anagfeitosa/)
[![GitHub](https://img.shields.io/badge/GitHub-Repositório-181717?style=flat&logo=github)](https://github.com/anatechon)
