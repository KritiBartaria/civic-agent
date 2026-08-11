from fastapi import FastAPI

from services.search_service import search_records


app = FastAPI(
    title="Civic Agent API",
    version="0.1.0",
)


@app.get("/")
def root():
    return {
        "message": "Civic Agent API is running"
    }


@app.get("/search")
def search(query: str):

    results = search_records(query)

    return [
        {
            "id": record.id,
            "title": record.title,
            "category": record.category,
            "source": record.source,
            "source_url": record.source_url,
        }
        for record in results
    ]