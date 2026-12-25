"""Tavily search and ScrapeGraph extraction, wrapped as CrewAI tools.

Scraped data is saved in `Store` by the code itself, so prices and links in the
final report never pass through a language model.
"""
import json
import os

from crewai.tools import tool
from scrapegraph_py import ScrapeGraphAI
from tavily import TavilyClient

PRODUCT_SCHEMA = {
    "type": "object",
    "properties": {
        "is_single_product_page": {"type": "boolean"},
        "name": {"type": ["string", "null"]},
        "price": {"type": ["number", "null"], "description": "Current selling price, digits only"},
        "currency": {"type": ["string", "null"], "description": "ISO code such as EGP or USD"},
        "in_stock": {"type": ["boolean", "null"]},
        "specs": {"type": "object", "additionalProperties": {"type": "string"}},
        "seller": {"type": ["string", "null"]},
        "warranty": {"type": ["string", "null"]},
    },
    "required": ["is_single_product_page", "name", "price", "currency", "specs"],
}


class Store:
    def __init__(self):
        self.found_urls: set[str] = set()
        self.tried_urls: set[str] = set()
        self.products: list[dict] = []
        self.errors: list[str] = []


def build_tools(config: dict, store: Store):
    request = config["request"]
    limit = config["max_pages_to_scrape"]

    @tool("search_products")
    def search_products(query: str) -> str:
        """Search the approved shopping websites. Input: one search query."""
        try:
            response = TavilyClient(api_key=os.environ["TAVILY_API_KEY"]).search(
                query=query,
                max_results=8,
                search_depth="advanced",
                include_domains=request["websites"],
                country=request["country"],
            )
        except Exception as error:
            store.errors.append(f"Search failed for '{query}': {error}")
            return f"Search failed: {error}"
        results = [
            {"title": r["title"], "url": r["url"], "snippet": r.get("content", "")[:200]}
            for r in response.get("results", [])
        ]
        store.found_urls.update(r["url"] for r in results)
        return json.dumps(results, ensure_ascii=False)

    @tool("scrape_product_page")
    def scrape_product_page(url: str) -> str:
        """Extract name, price and specs from one product URL returned by search_products."""
        if url not in store.found_urls:
            return "Rejected: use a URL exactly as returned by search_products."
        if url in store.tried_urls:
            return "Already scraped. Choose a different URL."
        if len(store.tried_urls) >= limit:
            return "Page limit reached. Stop scraping and summarise."
        store.tried_urls.add(url)
        try:
            result = ScrapeGraphAI(api_key=os.environ["SGAI_API_KEY"]).extract(
                "Extract the main product on this page. Use null for anything not shown. "
                "Never guess a price.",
                url=url,
                schema=PRODUCT_SCHEMA,
            )
        except Exception as error:
            store.errors.append(f"Scrape failed for {url}: {error}")
            return f"Scrape failed: {error}"
        if result.status != "success" or not result.data or not result.data.json_data:
            store.errors.append(f"Scrape failed for {url}: {result.error}")
            return f"Scrape failed: {result.error}"
        data = result.data.json_data
        if not data.get("is_single_product_page") or not data.get("name"):
            return "Not a single product page. Choose another URL."
        product = {**data, "id": len(store.products) + 1, "url": url}
        store.products.append(product)
        return json.dumps(product, ensure_ascii=False)

    return search_products, scrape_product_page
