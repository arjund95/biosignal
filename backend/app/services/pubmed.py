import httpx
import xml.etree.ElementTree as ET

PUBMED_SEARCH_URL = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi"


async def search_pubmed(query: str, max_results: int = 5):
    params = {
        "db": "pubmed",
        "term": query,
        "retmode": "json",
        "retmax": max_results,
    }

    async with httpx.AsyncClient() as client:
        response = await client.get(PUBMED_SEARCH_URL, params=params)
        response.raise_for_status()

    data = response.json()

    return data["esearchresult"]["idlist"]

PUBMED_FETCH_URL = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi"


async def fetch_pubmed_papers(pmids: list[str]):
    params = {
        "db": "pubmed",
        "id": ",".join(pmids),
        "retmode": "xml",
    }

    async with httpx.AsyncClient() as client:
        response = await client.get(PUBMED_FETCH_URL, params=params)
        response.raise_for_status()

    return response.text

def parse_pubmed_xml(xml_data: str):
    root = ET.fromstring(xml_data)

    papers = []

    for article in root.findall(".//PubmedArticle"):
        pmid = article.findtext(".//PMID")
        title = article.findtext(".//ArticleTitle")
        abstract_parts = []

        for section in article.findall(".//Abstract/AbstractText"):
            text = "".join(section.itertext()).strip()

            if text:
                label = section.attrib.get("Label")

                if label:
                    abstract_parts.append(f"{label}: {text}")
                else:
                    abstract_parts.append(text)

        abstract = " ".join(abstract_parts) if abstract_parts else None
        paper = {
            "pmid": pmid,
            "title": title,
            "abstract": abstract,
        }

        papers.append(paper)

    return papers