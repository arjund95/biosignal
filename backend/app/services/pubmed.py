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

async def fetch_pubmed_papers_batched(
    pmids: list[str],
    batch_size: int = 100,
):
    all_xml = []

    for start in range(0, len(pmids), batch_size):
        batch = pmids[start : start + batch_size]

        xml_data = await fetch_pubmed_papers(batch)
        all_xml.append(xml_data)

    return all_xml

def _parse_abstract(article):
    abstract_parts = []

    for section in article.findall(".//Abstract/AbstractText"):
        text = "".join(section.itertext()).strip()

        if text:
            label = section.attrib.get("Label")

            if label:
                abstract_parts.append(f"{label}: {text}")
            else:
                abstract_parts.append(text)

    return " ".join(abstract_parts) if abstract_parts else None


def _parse_authors(article):
    authors = []

    for author in article.findall(".//AuthorList/Author"):
        last_name = author.findtext("LastName")
        fore_name = author.findtext("ForeName")

        if last_name and fore_name:
            authors.append(f"{fore_name} {last_name}")
        elif last_name:
            authors.append(last_name)

    return authors


def _parse_publication_date(article):
    year = article.findtext(".//JournalIssue/PubDate/Year")
    month = article.findtext(".//JournalIssue/PubDate/Month")
    day = article.findtext(".//JournalIssue/PubDate/Day")

    return "-".join(
        part for part in [year, month, day] if part
    ) or None


def _parse_doi(article):
    for article_id in article.findall(".//ArticleId"):
        if article_id.attrib.get("IdType") == "doi":
            return article_id.text

    return None


def _parse_publication_types(article):
    return [
        pub_type.text
        for pub_type in article.findall(".//PublicationTypeList/PublicationType")
        if pub_type.text
    ]


def _parse_mesh_terms(article):
    mesh_terms = []

    for mesh_heading in article.findall(".//MeshHeading"):
        descriptor = mesh_heading.findtext("DescriptorName")

        if descriptor:
            mesh_terms.append(descriptor)

    return mesh_terms

def parse_pubmed_xml(xml_data: str):
    root = ET.fromstring(xml_data)

    papers = []

    for article in root.findall(".//PubmedArticle"):
        paper = {
            "pmid": article.findtext(".//PMID"),
            "title": article.findtext(".//ArticleTitle"),
            "abstract": _parse_abstract(article),
            "authors": _parse_authors(article),
            "journal": article.findtext(".//Journal/Title"),
            "publication_date": _parse_publication_date(article),
            "doi": _parse_doi(article),
            "publication_types": _parse_publication_types(article),
            "mesh_terms": _parse_mesh_terms(article),
        }

        papers.append(paper)

    return papers

