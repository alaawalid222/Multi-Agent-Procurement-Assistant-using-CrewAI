# Multi-Agent Procurement Assistant (CrewAI)

## Run
Use Python 3.12.

    python -m venv .venv
    source .venv/bin/activate        # Windows: .venv\Scripts\activate
    pip install -r requirements.txt
    cp .env.example .env             # Windows: copy .env.example .env
    python main.py

Keys: OpenAI or Gemini (as selected by `MODEL`), Tavily (tavily.com), and ScrapeGraph
(scrapegraphai.com). For Gemini, set `GEMINI_API_KEY` and use a `gemini/...` model.
The report is saved as `procurement_report.html`. Edit `company.json` to change the
company, product, budget, websites or weights.

## Workflow (sequential)
| # | Agent | Tool | Output |
|---|---|---|---|
| 1 | Procurement planner | none | search queries |
| 2 | Web search specialist | Tavily | product URLs |
| 3 | Data collection specialist | ScrapeGraph | price and specs |
| 4 | Product analyst | none | spec score, pros, cons |
| 5 | Report writer | none | summary and recommendation |

Python then ranks the products and builds the HTML.

## Design choices
- Prices and links are saved directly from the scraper, so a model cannot retype them wrongly.
- Only URLs returned by search can be scraped, with a page limit to control cost.
- Ranking: price = cheapest / price; specs = score / 10; value = (score / price) / best ratio.
- Products over budget, out of stock, in another currency or missing required specs are listed as excluded.

## Limitations
- Some shops block scraping, and pages may show outdated prices.
- Spec scores are a model's judgement. Check them before buying.
