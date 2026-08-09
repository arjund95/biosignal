from fastapi import FastAPI, Query

from app.services.pubmed import (
    fetch_pubmed_papers,
    parse_pubmed_xml,
    search_pubmed,
)

app = FastAPI(title="BioSignal API")


@app.get("/")
def root():
    return {"message": "BioSignal API is running"}


@app.get("/papers/search")
async def search_papers(
    query: str = Query(..., min_length=2),
    max_results: int = Query(5, ge=1, le=20),
):
    pmids = await search_pubmed(query, max_results)

    if not pmids:
        return {"query": query, "count": 0, "papers": []}

    xml_data = await fetch_pubmed_papers(pmids)
    papers = parse_pubmed_xml(xml_data)

    return {
        "query": query,
        "count": len(papers),
        "papers": papers,
    }