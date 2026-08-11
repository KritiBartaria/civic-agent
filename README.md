# Civic Agent — Parsippany Public Information Ingestion

A portfolio project that ingests official public civic information for
Parsippany-Troy Hills, New Jersey, normalizes it into a common schema, validates
the records, and produces JSON ready for a search, vector-store, RAG, or agent layer.

## Current v1 sources

1. Township of Parsippany-Troy Hills public notices
2. Parsippany-Troy Hills Public Library employment opportunities

The project intentionally focuses on official public-information sources.
Resident Facebook groups are excluded from automated ingestion.

## Architecture

```text
Official public pages
        |
        v
  Python scrapers
        |
        v
 Pydantic validation
        |
        v
 normalized JSON
        |
        v
 future retrieval / RAG / civic agent
```

## Output schema

Each record contains:

- `source`
- `source_type`
- `title`
- `category`
- `published_at`
- `description`
- `source_url`
- `apply_url`
- `location`
- `scraped_at`

## Quick start

### macOS / Linux

```bash
git clone <YOUR_REPOSITORY_URL>
cd civic-agent
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
pytest -q
python -m ingestion.run_pipeline
```

### Windows PowerShell

```powershell
git clone <YOUR_REPOSITORY_URL>
cd civic-agent
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
pytest -q
python -m ingestion.run_pipeline
```

The final combined file is written to:

```text
data/raw/civic_records.json
```

## Run sources individually

```bash
python -m ingestion.scraper_parsippany_notices
python -m ingestion.scraper_parsippany
```

## Testing

Tests use a local HTML fixture so parser behavior can be tested without depending
on the live website during CI.

```bash
pytest -q
```

## Design decisions

- Uses official public-information pages for v1.
- Normalizes unrelated sources into one reusable `CivicRecord`.
- Keeps raw JSON out of Git by default because scraped output changes over time.
- Adds GitHub Actions so every push runs the parser/schema tests.
- Separates extraction from the future retrieval/LLM layer.

## Known limitations

- Live website markup can change, so production scrapers should include monitoring.
- Some township notice pagination may require additional discovery if deeper archive
  ingestion is needed.
- The library page may legitimately contain zero current openings.

## Roadmap

- Add SQLite/PostgreSQL persistence
- Add deduplication/version history
- Add embeddings + semantic search
- Add a FastAPI service
- Add a RAG/agent layer over normalized civic records
- Add scheduled ingestion and data-quality monitoring
