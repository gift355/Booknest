# BookNest FastAPI Starter

## Structure

```text
booknest_fastapi_project/
├── frontend/
│   ├── index.html
│   ├── login.html
│   └── register.html
├── backend/
│   ├── main.py
│   ├── database.py
│   ├── routes/
│   │   ├── auth.py
│   │   └── books.py
│   └── data/
├── requirements.txt
└── README.md
```

## Run the backend

From `backend/`:

```bash
python -m venv .venv
```

Activate it, then from the project root:

```bash
pip install -r requirements.txt
cd backend
uvicorn main:app --reload
```

API: http://127.0.0.1:8000  
Docs: http://127.0.0.1:8000/docs

## Run the frontend

In a second terminal:

```bash
cd frontend
python -m http.server 5500
```

Open:

http://127.0.0.1:5500

The Register and Login pages already send requests to the FastAPI API.

## Important

The authentication code is intentionally a starter/demo implementation. Before production, use a modern password hashing library, JWT or secure server-side sessions, HTTPS, environment variables, database migrations, and restricted CORS origins.
