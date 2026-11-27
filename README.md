# Finance API

Uma API REST para gerenciamento de transações financeiras pessoais, desenvolvida com Python e FastAPI.

## Funcionalidades

- Criar transações financeiras
- Listar todas as transações
- Buscar uma transação pelo ID
- Atualizar transações
- Excluir transações
- Validar dados com Pydantic
- Armazenar dados persistentemente com SQLite
- Tratar erros HTTP

## Tecnologias utilizadas

- Python
- FastAPI
- Uvicorn
- Pydantic
- SQLite

## Instalação

Clone o repositório:

```bash
git clone URL_DO_SEU_REPOSITORIO
cd finance-api
```

Crie o ambiente virtual:

```bash
python -m venv venv
```

Ative o ambiente virtual no Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

Instale as dependências:

```bash
pip install -r requirements.txt
```

## Executando a API

Inicie o servidor de desenvolvimento:

```bash
python -m uvicorn main:app --reload
```

A API estará disponível em:

http://127.0.0.1:8000

Documentação interativa:

http://127.0.0.1:8000/docs

## Endpoints

| Método | Endpoint | Descrição |
|---|---|---|
| GET | `/` | Verificar se a API está funcionando |
| POST | `/transactions` | Criar uma transação |
| GET | `/transactions` | Listar todas as transações |
| GET | `/transactions/{transaction_id}` | Buscar uma transação |
| PUT | `/transactions/{transaction_id}` | Atualizar uma transação |
| DELETE | `/transactions/{transaction_id}` | Excluir uma transação |

## Banco de dados

A aplicação utiliza SQLite para armazenar as transações financeiras de forma persistente.

O banco de dados é criado automaticamente quando a aplicação é iniciada.

## Status do projeto

Backend desenvolvido com operações CRUD implementadas e testadas.