# Document-Q-A-API
AI-powered Document Q&amp;A API using RAG to upload, process, and query documents with natural language.

## Run with Docker

Build the image from the project directory:

```powershell
docker build -t document-qa-api .
```

The app reads `MY_DATABASE` and `SECRET_KEY` from its environment. Keep `app/.env` out of the image; pass it at runtime instead:

```powershell
docker run -d --name document-qa-api -p 8000:8000 --env-file app/.env document-qa-api
```

If PostgreSQL is running on the Windows host, set the host part of `MY_DATABASE` in `app/.env` to `host.docker.internal` (instead of `localhost`) for this container. Use the SQLAlchemy driver URL form `postgresql+psycopg://user:password@host:5432/database`. If PostgreSQL is another container, use that container's service name as the host and put both containers on the same Docker network.

After changing the environment or rebuilding the image, recreate the container:

```powershell
docker rm -f document-qa-api
docker run -d --name document-qa-api -p 8000:8000 --env-file app/.env document-qa-api
docker logs -f document-qa-api
```

Run the database migrations against the configured PostgreSQL database before using the API.

## Database migrations

Run migrations from the project root:

```powershell
.\venv\Scripts\python.exe -m alembic -c app\alembic.ini upgrade head
```

Create a migration after changing SQLAlchemy models:

```powershell
.\venv\Scripts\python.exe -m alembic -c app\alembic.ini revision --autogenerate -m "describe the change"
```
## Run fastapi in browser
open the ./apps and run fatapi dev main.py