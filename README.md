# ⚡ Taskflow — Smart Task Manager

A full-stack task management application built with **FastAPI**, **PostgreSQL**, and vanilla **HTML/CSS/JS**. Features JWT authentication, real-time task status computation, and a sleek dark-mode UI.

---

## 🗂️ Project Structure

```
smart-task-manager/
├── backend/
│   ├── main.py            # FastAPI app entry point
│   ├── database.py        # SQLAlchemy engine + session
│   ├── models.py          # ORM models (User, Task)
│   ├── schemas.py         # Pydantic request/response schemas
│   ├── security.py        # JWT + password hashing utilities
│   ├── routers/
│   │   ├── auth.py        # /api/auth endpoints
│   │   └── tasks.py       # /api/tasks CRUD endpoints
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   └── index.html         # Single-page app (HTML + CSS + JS)
├── docker-compose.yml     # Local full-stack setup
├── nginx.conf             # Frontend reverse proxy
├── .env.example
└── README.md
```

---

## 🚀 Quick Start (Docker)

### Prerequisites
- [Docker](https://www.docker.com/) & Docker Compose

```bash
git clone https://github.com/YOUR_USERNAME/smart-task-manager
cd smart-task-manager
cp .env.example .env
docker-compose up --build
```

| Service  | URL                          |
|----------|------------------------------|
| Frontend | http://localhost:3000        |
| Backend  | http://localhost:8000        |
| API Docs | http://localhost:8000/docs   |

---

## 🛠️ Local Development (without Docker)

### Backend

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Start PostgreSQL (or use a cloud DB)
# Set env variables
export DATABASE_URL="postgresql://taskuser:taskpass@localhost:5432/taskdb"
export SECRET_KEY="your-secret-key"

# Run the server
uvicorn main:app --reload --port 8000
```

### Frontend

Open `frontend/index.html` in your browser, or serve it:

```bash
cd frontend
python -m http.server 3000
# then set API URL in the banner to http://localhost:8000
```

---

## 🌐 Deploy to Railway (Free Tier)

### Backend + Database

1. Create a new project at [railway.app](https://railway.app)
2. Add a **PostgreSQL** plugin — Railway auto-sets `DATABASE_URL`
3. Deploy the `backend/` folder:
   - Build command: `pip install -r requirements.txt`
   - Start command: `uvicorn main:app --host 0.0.0.0 --port $PORT`
4. Add env variable: `SECRET_KEY=your-random-secret`
5. Note your Railway backend URL (e.g. `https://your-app.up.railway.app`)

### Frontend (Vercel / Netlify)

1. Open `frontend/index.html`
2. Drag the `frontend/` folder to [vercel.com/new](https://vercel.com/new) or Netlify Drop
3. After deploy, users enter their backend URL in the app's API URL banner

---

## 🌐 Deploy to Render

### Backend

1. Connect GitHub repo at [render.com](https://render.com)
2. Create **Web Service** → Root directory: `backend`
3. Build command: `pip install -r requirements.txt`
4. Start command: `uvicorn main:app --host 0.0.0.0 --port $PORT`
5. Add **PostgreSQL** database → copy `DATABASE_URL` to env vars
6. Add `SECRET_KEY` env var

### Frontend

1. Create **Static Site** → Root directory: `frontend`
2. No build command needed

---

## 📡 API Reference

### Authentication

| Method | Endpoint             | Description          |
|--------|---------------------|----------------------|
| POST   | `/api/auth/register` | Register new user    |
| POST   | `/api/auth/login`    | Login + get JWT token|
| GET    | `/api/auth/me`       | Get current user     |

#### Register / Login Request Body
```json
{
  "username": "alice",
  "email": "alice@example.com",
  "password": "secret123"
}
```

#### Response
```json
{
  "access_token": "eyJhbGciOiJIUzI1...",
  "token_type": "bearer",
  "user": { "id": 1, "username": "alice", "email": "alice@example.com" }
}
```

---

### Tasks (all require `Authorization: Bearer <token>`)

| Method | Endpoint                    | Description              |
|--------|----------------------------|--------------------------|
| GET    | `/api/tasks/`               | List all tasks (filterable) |
| POST   | `/api/tasks/`               | Create a task            |
| GET    | `/api/tasks/stats`          | Get task counts by status|
| GET    | `/api/tasks/{id}`           | Get a single task        |
| PUT    | `/api/tasks/{id}`           | Update a task            |
| PATCH  | `/api/tasks/{id}/toggle`    | Toggle complete/pending  |
| DELETE | `/api/tasks/{id}`           | Delete a task            |

#### Query Parameters (GET /api/tasks/)
- `status` — `pending` | `completed` | `overdue` | `all`
- `priority` — `low` | `medium` | `high`

#### Create Task Request Body
```json
{
  "title": "Finish project report",
  "description": "Include Q3 metrics",
  "priority": "high",
  "deadline": "2025-12-31T17:00:00Z"
}
```

---

## 🔐 Authentication Flow

```
Client                         Server
  |                               |
  |--- POST /api/auth/login ----→ |
  |                               | Verify credentials
  |←-- { access_token: "..." } -- |
  |                               |
  |--- GET /api/tasks/            |
  |    Authorization: Bearer ...→ |
  |                               | Decode JWT → get user
  |←-- [ tasks array ] ---------- |
```

---

## 📊 Task Status Logic

Tasks are automatically categorized by the backend:

| Condition                          | Status      |
|------------------------------------|-------------|
| `is_completed = true`              | ✅ Completed |
| `is_completed = false`, no deadline| ⏳ Pending  |
| `is_completed = false`, future deadline | ⏳ Pending |
| `is_completed = false`, past deadline | 🔴 Overdue |

---

## 🛡️ Security Features

- Passwords hashed with **bcrypt** (via passlib)
- JWT tokens signed with **HS256** (24h expiry)
- All task endpoints require valid JWT
- Users can only access **their own tasks** (enforced server-side)
- Input validation via **Pydantic v2**
- CORS configured (restrict `allow_origins` in production)

---

## 🔧 Environment Variables

| Variable       | Description                        | Default                      |
|----------------|------------------------------------|------------------------------|
| `DATABASE_URL` | PostgreSQL connection string       | `postgresql://...@localhost` |
| `SECRET_KEY`   | JWT signing secret (change this!)  | hardcoded fallback           |

---

## 📦 Tech Stack

| Layer    | Technology                          |
|----------|-------------------------------------|
| Backend  | FastAPI 0.111, Python 3.12          |
| Database | PostgreSQL 16, SQLAlchemy 2.0       |
| Auth     | JWT (python-jose), bcrypt (passlib) |
| Frontend | HTML5, CSS3, Vanilla JS (ES2022)    |
| Deploy   | Docker, Railway, Render, Vercel     |

---

## 📝 License

MIT — free to use and modify.
