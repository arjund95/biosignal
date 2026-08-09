import asyncio

from app.services.pubmed import search_pubmed, fetch_pubmed_papers, parse_pubmed_xml


async def main():
    pmids = await search_pubmed("KRAS pancreatic cancer")

    xml_data = await fetch_pubmed_papers(pmids)

    papers = parse_pubmed_xml(xml_data)

    for paper in papers:
        print(paper)
        print("-" * 80)


if __name__ == "__main__":
    asyncio.run(main())