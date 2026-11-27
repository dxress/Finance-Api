import sqlite3
from pathlib import Path
from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field, field_validator
from typing import Literal


class Transaction(BaseModel):
    id: int | None = None
    description: str = Field(min_length=1)
    amount: float = Field(gt=0)
    type: Literal["income", "expense"]

    @field_validator("description")
    @classmethod
    def validate_description(cls, value: str):
        cleaned_value = value.strip()

        if not cleaned_value:
            raise ValueError("A descrição não pode conter apenas espaços.")

        return cleaned_value




    # Dados que o usuário pode enviar para atualizar uma transação
class TransactionUpdate(BaseModel):
    description: str = Field(min_length=1)
    amount: float = Field(gt=0)
    type: Literal["income", "expense"]

    @field_validator("description")
    @classmethod
    def validate_description(cls, value: str):
        cleaned_value = value.strip()

        if not cleaned_value:
            raise ValueError("A descrição não pode conter apenas espaços.")

        return cleaned_value





app = FastAPI()
# Caminho do arquivo do banco de dados
DATABASE_PATH = Path(__file__).resolve().parent / "finance.db"

# Cria a tabela de transações caso ela ainda não exista
def create_table():
    connection = sqlite3.connect(DATABASE_PATH)

    connection.execute("""
        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            description TEXT NOT NULL,
            amount REAL NOT NULL CHECK (amount > 0),
            type TEXT NOT NULL CHECK (type IN ('income', 'expense'))
        )
    """)

    connection.commit()
    connection.close()

# Inicializa a tabela
create_table()




# Tratamento personalizado de erros de validação
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):

    errors = exc.errors()
    messages = []

    for error in errors:
        field = error["loc"][-1]

        if field == "type":
            messages.append(
        "O tipo da transação deve ser 'income' (receita) ou 'expense' (despesa)."
    )


        elif field == "description":
            messages.append(
        "A descrição da transação não pode ficar vazia."
    )
        elif field == "amount":
            messages.append(
        "O valor da transação deve ser maior que zero."
    )

    else:
        messages.append(f"O campo '{field}' contém um valor inválido.")

    return JSONResponse(
        status_code=422,
        content={
            "erro": "Dados inválidos",
            "mensagens": messages
        }
    )


# Rota inicial: verifica se a API está funcionando
@app.get("/")
def home():
    return {"message": "Finance API is running!"}


# Rota para criar uma nova transação
@app.post("/transactions")
def create_transaction(transaction: Transaction):
    connection = sqlite3.connect(DATABASE_PATH)

    cursor = connection.execute(
        """
        INSERT INTO transactions (description, amount, type)
        VALUES (?, ?, ?)
        """,
        (
            transaction.description,
            transaction.amount,
            transaction.type
        )
    )

    connection.commit()

    new_id = cursor.lastrowid

    connection.close()

    return {
        "id": new_id,
        "description": transaction.description,
        "amount": transaction.amount,
        "type": transaction.type
    }


# Rota para listar todas as transações
@app.get("/transactions")
def list_transactions():
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row

    cursor = connection.execute(
        "SELECT * FROM transactions ORDER BY id"
    )

    transactions = [dict(row) for row in cursor.fetchall()]

    connection.close()

    return transactions


# Rota para buscar uma transação pelo ID
@app.get("/transactions/{transaction_id}")
def get_transaction(transaction_id: int):
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row

    cursor = connection.execute(
        "SELECT * FROM transactions WHERE id = ?",
        (transaction_id,)
    )

    transaction = cursor.fetchone()

    connection.close()

    if transaction is None:
        raise HTTPException(
            status_code=404,
            detail="Transaction not found"
        )

    return dict(transaction)


# Rota para excluir uma transação pelo ID
@app.delete("/transactions/{transaction_id}")
def delete_transaction(transaction_id: int):
    connection = sqlite3.connect(DATABASE_PATH)

    cursor = connection.execute(
        "DELETE FROM transactions WHERE id = ?",
        (transaction_id,)
    )

    connection.commit()
    connection.close()

    if cursor.rowcount == 0:
        raise HTTPException(
            status_code=404,
            detail="Transaction not found"
        )

    return {"message": "Transaction deleted successfully"}


# Rota para atualizar uma transação pelo ID
@app.put("/transactions/{transaction_id}")
def update_transaction(
    transaction_id: int,
    updated_data: TransactionUpdate
):
    connection = sqlite3.connect(DATABASE_PATH)

    cursor = connection.execute(
        """
        UPDATE transactions
        SET description = ?, amount = ?, type = ?
        WHERE id = ?
        """,
        (
            updated_data.description,
            updated_data.amount,
            updated_data.type,
            transaction_id
        )
    )

    connection.commit()

    if cursor.rowcount == 0:
        connection.close()

        raise HTTPException(
            status_code=404,
            detail="Transaction not found"
        )

    connection.row_factory = sqlite3.Row

    cursor = connection.execute(
        "SELECT * FROM transactions WHERE id = ?",
        (transaction_id,)
    )

    transaction = cursor.fetchone()

    connection.close()

    return dict(transaction)


@app.get("/")
def home():
    return {"message": "Finance API is running!"}


@app.post("/transactions")
def create_transaction(transaction: Transaction):
   
    connection = sqlite3.connect(DATABASE_PATH)

    cursor = connection.execute(
        """
        INSERT INTO transactions (description, amount, type)
        VALUES (?, ?, ?)
        """,
        (
            transaction.description,
            transaction.amount,
            transaction.type
        )
    )

    connection.commit()

    new_id = cursor.lastrowid

    connection.close()

    return {
        "id": new_id,
        "description": transaction.description,
        "amount": transaction.amount,
        "type": transaction.type
    }


#rota para listar todas as transações
@app.get("/transactions")
def list_transactions():
    return transactions

#rota para buscar uma transação especifica pelo ID
@app.get("/transactions/{transaction_id}")
def get_transaction(transaction_id: int):

    #percorre cada transação armazenada na lista 
    for transaction in transactions:

        #compara o id da transação com o ID recebido pela URL
        if transaction.id == transaction_id:
            return transaction


   # Retorna 404 para diferenciar "não encontrado" de uma resposta 200 vazia
    raise HTTPException(status_code=404, detail="Transaction not found")

#rota para excluir uma transação pelo ID
@app.delete("/transactions/{transaction_id}")
def delete_transaction(transaction_id: int):

    for transaction in transactions:
        if transaction.id == transaction_id:
            transactions.remove(transaction)

            return {"message": "Transaction deleted successfully"}

    raise HTTPException(
        status_code=404,
        detail="Transaction not found"
    )


 # Rota para atualizar uma transação pelo ID
@app.put("/transactions/{transaction_id}")
def update_transaction(transaction_id: int, updated_data: TransactionUpdate):

    # Procura a transação na lista
    for transaction in transactions:
        if transaction.id == transaction_id:

            # Substitui os dados, mas mantém o ID original
            transaction.description = updated_data.description
            transaction.amount = updated_data.amount
            transaction.type = updated_data.type

            return transaction

    # Se não encontrar o ID, devolve erro 404
    raise HTTPException(
        status_code=404,
        detail="Transaction not found"
    )