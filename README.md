# Document-Q-A-API
AI-powered Document Q&amp;A API using RAG to upload, process, and query documents with natural language.

## Database migrations

Run migrations from the project root:

```powershell
.\venv\Scripts\python.exe -m alembic -c app\alembic.ini upgrade head
```

Create a migration after changing SQLAlchemy models:

```powershell
.\venv\Scripts\python.exe -m alembic -c app\alembic.ini revision --autogenerate -m "describe the change"
```
