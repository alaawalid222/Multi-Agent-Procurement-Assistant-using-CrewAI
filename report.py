"""Render the HTML report. Autoescaping keeps scraped text from injecting markup."""
from datetime import date
from urllib.parse import urlparse

from jinja2 import Environment

TEMPLATE = """<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Procurement report: {{ r.product }}</title>
<style>
 body{font:16px/1.55 "IBM Plex Sans",Segoe UI,Arial,sans-serif;color:#17242d;background:#fff;max-width:960px;margin:0 auto;padding:32px 20px}
 h1{font-size:2rem;line-height:1.2;margin:0 0 4px} h2{font-size:1.25rem;margin:36px 0 8px;border-bottom:2px solid #17242d;padding-bottom:4px}
 .meta{color:#52636e} .wrap{overflow-x:auto} table{border-collapse:collapse;width:100%}
 th,td{text-align:left;vertical-align:top;padding:10px 8px;border-bottom:1px solid #d5dde2}
 .num{text-align:right;font-variant-numeric:tabular-nums;white-space:nowrap} tr.best{background:#e6f4ec}
 a{color:#075e9c} small{color:#52636e}
</style></head><body>
<h1>Procurement report: {{ r.product }}</h1>
<p class="meta">{{ company.name }}, {{ today }}. Quantity {{ r.quantity }}, budget {{ "{:,.0f}".format(r.budget_per_unit) }} {{ r.currency }} per unit.</p>
<h2>Summary</h2><p>{{ text.executive_summary }}</p>
<h2>Recommendation</h2><p>{{ text.recommendation }}</p>
<h2>Ranked products</h2>
{% if ranked %}<div class="wrap"><table>
<tr><th>Rank</th><th>Product</th><th class="num">Unit price</th><th class="num">Total</th><th class="num">Spec fit</th><th class="num">Score</th></tr>
{% for p in ranked %}<tr{% if loop.first %} class="best"{% endif %}><td>{{ loop.index }}</td>
<td><a href="{{ p.url }}">{{ p.name }}</a><br><small>{{ site(p.url) }}{% if p.warranty %}. Warranty: {{ p.warranty }}{% endif %}</small></td>
<td class="num">{{ "{:,.0f}".format(p.price) }}</td><td class="num">{{ "{:,.0f}".format(p.total) }}</td>
<td class="num">{{ p.spec_score }}/10</td><td class="num">{{ p.score }}</td></tr>{% endfor %}
</table></div>
<h2>Specifications and trade-offs</h2>
{% for p in ranked %}<h3>{{ loop.index }}. {{ p.name }}</h3>
<p>{% for k, v in (p.specs or {}).items() %}<b>{{ k }}:</b> {{ v }}<br>{% endfor %}</p>
<p><b>Pros:</b> {{ p.pros|join("; ") }}<br><b>Cons:</b> {{ p.cons|join("; ") }}</p>{% endfor %}
{% else %}<p><b>No product passed all the rules.</b> Check the excluded list, then widen the budget, websites or requirements.</p>{% endif %}
{% if excluded %}<h2>Excluded products</h2><ul>
{% for p in excluded %}<li><a href="{{ p.url }}">{{ p.name }}</a>: {{ p.reason }}</li>{% endfor %}</ul>{% endif %}
<h2>Risks and next steps</h2><ul>{% for s in text.risks_and_next_steps %}<li>{{ s }}</li>{% endfor %}</ul>
{% if errors %}<h2>Collection problems</h2><ul>{% for e in errors %}<li>{{ e }}</li>{% endfor %}</ul>{% endif %}
<p class="meta">Score weights: {% for k, v in weights.items() %}{{ k }} {{ (v*100)|round|int }}%{{ ", " if not loop.last }}{% endfor %}.
Prices were collected automatically on {{ today }}. Confirm them with the seller before ordering.</p>
</body></html>"""


def render(config, ranked, excluded, text, errors) -> str:
    return Environment(autoescape=True).from_string(TEMPLATE).render(
        company=config["company"], r=config["request"], weights=config["ranking_weights"],
        ranked=ranked, excluded=excluded, text=text, errors=errors,
        today=date.today().isoformat(), site=lambda url: urlparse(url).netloc,
    )
