# AI Movie & Series Finder

Enter a film or TV series and get its key details: release date, cast, ratings, a short plot and two similar titles.

**Website:** https://subhasiskalia.online

> The details are written by an AI model, not taken from a film database, so dates, ratings and cast can be wrong.

## Project layout

| Folder | What it is |
| --- | --- |
| `movieapi/` | React + Vite web page, served by Nginx in Docker |
| `Backend_MovieLLM/` | FastAPI service that calls OpenAI (`gpt-4o-mini`) |

## Run locally

Needs Node.js, [uv](https://docs.astral.sh/uv/) (which can install Python 3.14 for you) and an OpenAI API key.

**1. Backend**

```bash
cd Backend_MovieLLM
echo "OPENAI_API_KEY=your-key" > .env
uv run fastapi dev main.py
```

**2. Web page**, in a second terminal:

```bash
cd movieapi
npm install
npm run dev
```

Then open http://localhost:5173.

## Run with Docker

The Nginx settings expect the backend to be named `backend` on the same network:

```bash
docker network create movies
docker build -t movie-backend Backend_MovieLLM
docker build -t movie-web movieapi
docker run -d --name backend --network movies -p 8000:8000 -e OPENAI_API_KEY=your-key movie-backend
docker run -d --name web --network movies -p 80:80 movie-web
```

The web page calls the backend on port 8000 of the same host name, over HTTP.

## API

`POST /info` with `{"name": "Inception"}` returns `{"summary": "..."}`. Names can be up to 200 characters.

## Settings

| Variable | Default | Purpose |
| --- | --- | --- |
| `OPENAI_API_KEY` | required | OpenAI key |
| `ALLOWED_ORIGINS` | localhost and subhasiskalia.online | Websites that may call the API, separated by commas |
| `RATE_LIMIT_PER_MINUTE` | `10` | Requests per visitor per minute |
| `RATE_LIMIT_PER_DAY` | `200` | Total requests per day |

Request limits are kept in memory per server process and reset on restart. Behind Docker or a proxy, visitors can appear to share one address and so one per-minute limit. Also set a spending limit in your OpenAI account.

## Tests

```bash
cd Backend_MovieLLM
uv run --with pytest --with httpx pytest
```
