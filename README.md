# Lumina Tarot Bot - Quick Start Guide

## 🚀 Quick Start (Simple Mode - No Docker)

1. **Install dependencies:**

   ```bash
   pip install -r requirements.txt
   ```

2. **Start the bot:**

   ```bash
   start.bat
   ```

The bot will run with:

- ✅ Basic text search for card meanings
- ✅ Persistent menu with buttons
- ❌ No rate limiting (unlimited API calls)
- ❌ No message aggregation
- ❌ No semantic search

---

## 🏭 Production Mode (With Docker)

### Prerequisites

- Docker Desktop installed and running
- ngrok (optional, for Mini App testing)

### Setup Steps

1. **Start Docker containers:**

   ```bash
   docker-compose up -d
   ```

2. **Verify containers are running:**

   ```bash
   docker ps
   ```

   You should see `tarot_postgres` and `tarot_redis`.

3. **Ingest knowledge into vector database:**

   ```bash
   python -m scripts.ingest_knowledge
   ```

   This creates embeddings for semantic search.

4. **Enable production features in `.env`:**

   ```env
   USE_POSTGRES=true
   USE_RATE_LIMITING=true
   USE_MESSAGE_AGGREGATION=true
   ```

5. **Start the bot:**

   ```bash
   start.bat
   ```

Now you have:

- ✅ Semantic search (finds cards even with typos)
- ✅ Rate limiting (max 5 LLM calls/minute per user)
- ✅ Message aggregation (combines rapid messages)
- ✅ Persistent conversation history

---

## 🔮 Testing Mini App

1. **Start ngrok tunnel:**

   ```bash
   ngrok http 8000
   ```

2. **Update `.env` with ngrok URL:**

   ```env
   WEBAPP_URL=https://your-ngrok-id.ngrok.io/webapp
   ```

3. **Restart bot** and click "🔮 Открыть Гримуар" in Telegram.

---

## 📊 Monitoring

### Check Redis (Rate Limiting)

```bash
docker exec -it tarot_redis redis-cli
> KEYS llm_calls:*
> GET llm_calls:458214370
```

### Check Postgres (Vector DB)

```bash
docker exec -it tarot_postgres psql -U tarot -d tarot_bot
\dt
SELECT COUNT(*) FROM langchain_pg_embedding;
```

### View Logs

```bash
docker-compose logs -f
```

---

## 🛠️ Troubleshooting

### Bot doesn't respond

- Check logs for errors
- Verify `GOOGLE_API_KEY` is correct
- Ensure model `gemini-3-flash-preview` is available

### Rate limiting not working

- Check Redis is running: `docker ps`
- Verify `USE_RATE_LIMITING=true` in `.env`
- Check Redis connection: `docker exec -it tarot_redis redis-cli PING`

### Semantic search not working

- Run ingestion script: `python -m scripts.ingest_knowledge`
- Check Postgres has data: `docker exec -it tarot_postgres psql -U tarot -d tarot_bot -c "SELECT COUNT(*) FROM langchain_pg_embedding;"`
- Verify `USE_POSTGRES=true` in `.env`

### Mini App won't open

- Telegram requires HTTPS for WebApps
- Use ngrok or deploy to a server with SSL
- Update `WEBAPP_URL` in `.env` with HTTPS URL

---

## 📁 Project Structure

```text
умный таро бот/
├── src/
│   ├── bot/              # Telegram bot (aiogram)
│   ├── brain/            # LangGraph agent
│   │   ├── nodes/        # Router, Chatbot, Interpreter
│   │   ├── tools/        # RAG knowledge lookup
│   │   └── graph.py      # LangGraph workflow
│   ├── web/              # FastAPI + Mini App
│   ├── services/         # Rate limiter, Message aggregator
│   └── config.py         # Settings
├── scripts/              # Utility scripts
│   └── ingest_knowledge.py
├── docker-compose.yml    # Postgres + Redis
├── .env                  # Configuration
└── start.bat             # Quick launcher
```

---

## 🎯 Feature Flags

Control features via `.env`:

| Flag                       | Default | Description                           |
|----------------------------|---------|---------------------------------------|
| `USE_POSTGRES`             | `false` | Enable pgvector semantic search       |
| `USE_RATE_LIMITING`        | `false` | Limit LLM calls to 5/min per user     |
| `USE_MESSAGE_AGGREGATION`  | `false` | Combine rapid messages (5s debounce)  |

---

## 🔄 Updating

1. **Pull latest code**
2. **Update dependencies:**

   ```bash
   pip install -r requirements.txt --upgrade
   ```

3. **Restart Docker (if using):**

   ```bash
   docker-compose down
   docker-compose up -d
   ```

4. **Re-run ingestion if knowledge file changed:**

   ```bash
   python -m scripts.ingest_knowledge
   ```

---

## 📞 Support

- Check `implementation_plan.md` for architecture details
- Review `task.md` for development roadmap
- Logs are in terminal output (structlog format)
