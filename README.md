# 📡 AI Streaming Backend & Frontend

---

## 🎯 Project Overview

`streaming_ai_backend` is a **real‑time AI chat streaming platform** built with:
- **FastAPI** (Python) for the backend, handling chat sessions, streaming responses via Server‑Sent Events (SSE).
- **React (Vite)** for the frontend UI, providing a simple chat interface that consumes the streaming endpoint.
- **GROQ / OpenAI compatible API** for the LLM backend (configurable via environment variables).

The goal is to demonstrate a **complete end‑to‑end workflow**:
1. Client posts a message to `/chat`.
2. Backend starts an async streaming task that forwards LLM tokens.
3. Frontend receives tokens via SSE (`/stream/{session_id}`) and renders them live.
4. Sessions can be cancelled or cleared.

---

## 🏗️ Architecture Diagram

```
+-------------------+        +-------------------+        +-------------------+
|   Frontend (Vite) | <--->  |  FastAPI Backend  | <--->  |  LLM Provider API |
|  React SPA        |        |  Python AsyncIO  |        |  (GROQ / OpenAI) |
+-------------------+        +-------------------+        +-------------------+
```

* The **frontend** talks to the backend over HTTP.
* The **backend** manages sessions (`sessions` module) and streams tokens using **Server‑Sent Events**.
* The **LLM provider** is accessed via `AsyncOpenAI` client – compatible with any OpenAI‑style endpoint.

---

## 🛠️ Tech Stack

| Layer      | Tech / Library                     |
|------------|------------------------------------|
| Backend    | FastAPI, uvicorn, python‑asyncio   |
|            | `openai` (AsyncOpenAI client)     |
|            | `pydantic`, `python‑dotenv`        |
| Frontend   | React 18, Vite, JavaScript (JSX) |
|            | `axios` for HTTP requests          |
| Streaming  | Server‑Sent Events (SSE)            |
| Dev Tools  | `black`, `isort`, `ruff` (optional) |

---

## 📦 Prerequisites

- **Python 3.10+**
- **Node.js 18+** and **npm** (or **yarn**) for the frontend
- An **API key** for a Groq/OpenAI compatible service

---

## ⚙️ Backend Setup

```bash
# 1️⃣ Clone the repository (if not already)
git clone <repo‑url> && cd streaming_ai_backend

# 2️⃣ Create a virtual environment
python -m venv venv
source venv/Scripts/activate  # Windows PowerShell

# 3️⃣ Install Python dependencies
pip install -r backend/requirements.txt  # create this file if missing

# 4️⃣ Copy the example env file and fill in your secrets
cp backend/.env.example backend/.env
# Edit backend/.env
#   GROQ_API_KEY=your‑api‑key
#   BASE_URL=https://api.groq.com/openai/v1

# 5️⃣ Run the FastAPI server (development mode)
uvicorn backend.main:app --reload --port 8000
```

The API will be available at `http://localhost:8000`.

---

## 🎨 Frontend Setup

```bash
# From the project root
cd frontend

# Install dependencies
npm install

# Start the dev server (Vite)
npm run dev
```

The UI will be served at `http://localhost:5173` (default Vite port). It is pre‑configured to talk to the backend at `http://localhost:8000`.

---

## 📡 API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| `GET`  | `/` | Health check – returns a welcome JSON. |
| `GET`  | `/health` | Simple health endpoint (`{"status": "ok"}`). |
| `POST` | `/chat` | Starts a new chat session (or continues an existing one). Body: `{ "message": "...", "session_id": "optional", "system_prompt_key": "default" }`. Returns `{ "session_id": "..." }`. |
| `GET`  | `/stream/{session_id}` | **SSE** endpoint. Streams token events (`data: <token>`), a `done` event, or `error`. |
| `DELETE` | `/cancel/{session_id}` | Cancels an ongoing streaming task. |
| `DELETE` | `/session/{session_id}` | Deletes a session and its history. |

### Example cURL usage

```bash
# Start a chat (creates a session)
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "Hello!"}'

# Assuming the response gave session_id=12345, stream tokens:
curl http://localhost:8000/stream/12345

# Cancel the stream
curl -X DELETE http://localhost:8000/cancel/12345
```

---

## 🗂️ Project Structure

```
streaming_ai_backend/
├─ backend/                 # FastAPI server
│  ├─ main.py              # API implementation
│  ├─ sessions.py          # In‑memory session manager
│  └─ .env.example          # Example env file
├─ frontend/                # React + Vite UI
│  ├─ src/
│  │  ├─ App.jsx
│  │  ├─ main.jsx
│  │  └─ useStream.js       # Hook for SSE handling
│  └─ index.html
└─ README.md                # ← THIS FILE
```

---

## 🚀 Running End‑to‑End Locally

1. **Start the backend** (`uvicorn` as shown above).
2. **Start the frontend** (`npm run dev`).
3. Open `http://localhost:5173` in a browser.
4. Type a message and hit *Send* – you’ll see the AI response stream in real‑time.

---

## 🧪 Testing

- Use the built‑in FastAPI test client or any HTTP client (Postman, Insomnia) to hit the endpoints.
- For frontend unit tests, integrate Jest/RTL (not included in this minimal example).

---

## 🤝 Contributing

1. Fork the repository.
2. Create a feature branch (`git checkout -b feature/awesome‑thing`).
3. Ensure code is formatted (`black .`, `ruff .`).
4. Submit a Pull Request.

---

## 📜 License

This project is licensed under the **MIT License** – see `LICENSE` for details.

---

## 🙋‍♀️ Acknowledgments

- FastAPI community for the excellent async framework.
- Vite & React teams for the lightning‑fast dev experience.
- Groq/OpenAI for the LLM API.

---

*Happy streaming!*
