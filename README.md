# Veloscalar

A behavioral analytics API that tracks user events, stores semantic embeddings, and surfaces insights through natural language search and user similarity.

## What it does

- **Track events** — Store user actions (clicks, page views, purchases, etc.) with optional metadata in PostgreSQL
- **Semantic search** — Find events by meaning, not just keywords, using vector embeddings
- **Similar users** — Identify users with similar behavioral patterns using cosine similarity
- **Analytics** — Query event counts and most active users with optional date filtering

## Stack

| Layer | Technology |
|---|---|
| API | FastAPI |
| Relational DB | PostgreSQL (via SQLAlchemy) |
| Vector DB | Qdrant |
| Embeddings | `all-MiniLM-L6-v2` (sentence-transformers) |
| Runtime | Python 3.14 + uv |

## Project structure

```
veloscalar/
├── main.py                    # App entrypoint, middleware, router registration
├── db/
│   ├── ConnectPostgress.py    # SQLAlchemy engine, session, Base
│   ├── ConnectQdrant.py       # Qdrant client, collection setup, vector ops
│   ├── models.py              # Event ORM model
│   └── queries.py             # Analytics query helpers
└── src/
    ├── embedder.py            # Sentence-transformer wrapper
    └── router/
        ├── track.route.py         # POST /track
        ├── analytics.route.py     # GET  /analytics
        ├── search.route.py        # GET  /search
        └── similar_users.route.py # GET  /similar-users
```

## Setup

### Prerequisites

- Python 3.14+
- [uv](https://docs.astral.sh/uv/)
- A running PostgreSQL instance
- A running Qdrant instance (cloud or local)

### Install

```bash
uv sync
```

### Environment variables

Create a `.env` file in the project root:

```env
Postgress=postgresql+psycopg://user:password@host:5432/dbname
QDRANT_URL=https://your-cluster.qdrant.io
QDRANT_API_KEY=your-qdrant-api-key
```

### Run

```bash
uv run uvicorn main:app --reload
```

The API will be available at `http://localhost:8000`.

On startup, the app automatically:
- Creates the `events` table in PostgreSQL if it doesn't exist
- Creates the `documents` collection in Qdrant if it doesn't exist
- Creates a keyword index on `user_id` in Qdrant for fast filtering

---

## API reference

### `POST /track`

Track a user event. Persists to PostgreSQL and upserts a semantic embedding into Qdrant.

**Request body**
```json
{
  "userId": "user_001",
  "event": "user created dashboard",
  "metadata": { "plan": "pro" },
  "timestamp": "2026-06-28T10:00:00Z"
}
```
`timestamp` is optional — defaults to now.

**Response**
```json
{
  "id": "274e471f-5cfc-4d94-80fb-9fcd87f61a2c",
  "userId": "user_001",
  "event": "user created dashboard",
  "metadata": { "plan": "pro" },
  "timestamp": "2026-06-28T10:00:00Z"
}
```

---

### `GET /search`

Semantic search over tracked events using natural language.

**Query params**

| Param | Type | Default | Description |
|---|---|---|---|
| `query` | string | required | Natural language search query |
| `limit` | int | 10 | Max results to return |
| `score_threshold` | float | 0.5 | Minimum similarity score (0.0 – 1.0) |

**Example**
```
GET /search?query=dashboard creation&limit=5&score_threshold=0.5
```

**Response**
```json
[
  {
    "event_id": "274e471f-...",
    "user_id": "user_004",
    "event": "user created dashboard",
    "score": 0.8190764,
    "timestamp": "2026-06-27T07:45:51Z"
  }
]
```

---

### `GET /analytics`

Aggregate event statistics with optional date range filtering.

**Query params**

| Param | Type | Description |
|---|---|---|
| `from` | date | Start date (`YYYY-MM-DD`) |
| `to` | date | End date (`YYYY-MM-DD`) |

**Example**
```
GET /analytics?from=2026-06-01&to=2026-06-28
```

**Response**
```json
{
  "total_events": 42,
  "events_per_user": {
    "user_001": 15,
    "user_002": 10
  },
  "most_active_users": [
    { "user_id": "user_001", "event_count": 15 }
  ]
}
```

---

### `GET /similar-users`

Find users with similar behavioral patterns to a given user, ranked by cosine similarity of their event embedding profiles.

**Query params**

| Param | Type | Default | Description |
|---|---|---|---|
| `userId` | string | required | Target user ID |
| `limit` | int | 5 | Number of similar users to return |

**Example**
```
GET /similar-users?userId=user_001&limit=5
```

**Response**
```json
[
  { "user_id": "user_002", "similarity_score": 0.8295 },
  { "user_id": "user_006", "similarity_score": 0.4663}
]
```