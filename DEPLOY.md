# Deploying full-rag (Gemini edition)

The app now uses Google Gemini for both chat (`GEMINI_MODEL`, default
`gemini-3.5-flash-lite`) and embeddings (`GEMINI_EMBED_MODEL`, default
`gemini-embedding-001`, 3072 dimensions). All settings come from environment
variables, see `app/config.py` and `.env.example`.

## 1. Get a Gemini API key
Create one at https://aistudio.google.com/apikey.

## 2. Try it locally first (dev container)
1. Put the key in `app/queue/.env` (or a new `.env` in the project root):
   `GEMINI_API_KEY=your-key`
2. In VS Code: Reopen in Container, then `pip install -r requirements.txt`
   (the LangChain packages were upgraded).
3. Run as before: `bash run.sh`, `bash rq.sh`, `streamlit run app/streamlit_app.py`.

Old Qdrant collections were made with OpenAI vectors (3072-d from
text-embedding-3-large). Every upload gets its own collection
(`pdf_rag_<id>`), so new uploads never mix with them. You can delete the old
ones from the Qdrant dashboard (http://localhost:6333/dashboard) if you want.

## 3. Recommended hosting: one small Linux VM + Docker Compose
Why: the API and the worker share the uploaded PDFs on disk, and the stack
has five parts (UI, API, worker, Mongo, Valkey, Qdrant). One VM runs all of it
in one command and costs a few dollars a month. Render/Railway would need
separate paid services, managed Mongo/Qdrant/Redis, and file storage changes.

Good choices (2 GB RAM or more, Ubuntu 24.04):
- Hetzner Cloud CX22 (about EUR 4-5/month, 4 GB RAM)
- DigitalOcean / Vultr / Lightsail 2 GB droplet (about $10-12/month)
- Oracle Cloud Always Free ARM VM (free, signup is fussier)

### Steps on the server
```bash
# 1. Install Docker
curl -fsSL https://get.docker.com | sh

# 2. Get the code
git clone https://github.com/iamkarankansal/PDF_RAG.git full-rag
cd full-rag

# 3. Configure
cp .env.example .env
nano .env          # set GEMINI_API_KEY and a long random MONGO_PASSWORD

# 4. Start everything
docker compose -f docker-compose.prod.yml up -d --build

# 5. Check
docker compose -f docker-compose.prod.yml ps
docker compose -f docker-compose.prod.yml logs -f worker
```
Open `http://<server-ip>/`. Make sure the cloud firewall allows port 80
(and 22 for SSH). Only the UI is public; the API and databases are internal.

### Updating later
```bash
git pull
docker compose -f docker-compose.prod.yml up -d --build
```

### Optional: HTTPS with your own domain
Point a DNS A record at the server, set `UI_PORT=8501` in `.env`, then run
Caddy in front:
```bash
docker run -d --name caddy --network host --restart unless-stopped \
  -v caddy_data:/data caddy caddy reverse-proxy --from yourdomain.com --to localhost:8501
```

## Notes
- There is no login on the UI, so anyone with the URL can spend your Gemini
  quota. Keep the URL private or add basic auth in Caddy.
- To use Qdrant Cloud instead of the bundled Qdrant, set `QDRANT_URL` and
  `QDRANT_API_KEY` in `.env`.
