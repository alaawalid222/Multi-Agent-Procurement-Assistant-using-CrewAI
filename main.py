import json
import os
import sys
from pathlib import Path

from dotenv import load_dotenv

from crew import build_crew
from ranking import rank
from report import render
from tools import Store, build_tools

HERE = Path(__file__).parent


def run(config, llm=None):
    store = Store()
    search_tool, scrape_tool = build_tools(config, store)
    crew, analyse, write = build_crew(config, search_tool, scrape_tool, store, llm,
                                      os.getenv("MODEL", "openai/gpt-4o-mini"))
    crew.kickoff()
    if not analyse.output.pydantic or not write.output.pydantic:
        raise RuntimeError("An agent returned badly formatted output. Run again or use a stronger MODEL.")
    ranked, excluded = rank(store.products, analyse.output.pydantic.assessments, config)
    return render(config, ranked, excluded, write.output.pydantic, store.errors)


if __name__ == "__main__":
    load_dotenv(HERE / ".env")
    model = os.getenv("MODEL", "openai/gpt-4o-mini")
    llm_key = "GEMINI_API_KEY" if model.startswith("gemini/") else "OPENAI_API_KEY"
    missing = [k for k in (llm_key, "TAVILY_API_KEY", "SGAI_API_KEY") if not os.getenv(k)]
    if missing:
        sys.exit(f"Missing in .env: {', '.join(missing)}")
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "company.json"
    html = run(json.loads(path.read_text(encoding="utf-8")))
    output = HERE / "procurement_report.html"
    output.write_text(html, encoding="utf-8")
    print(f"\nReport saved to {output}")
