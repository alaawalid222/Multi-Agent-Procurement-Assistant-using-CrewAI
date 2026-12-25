"""Deterministic ranking: the same data always gives the same order."""


def rank(products: list[dict], assessments: list, config: dict):
    request, weights = config["request"], config["ranking_weights"]
    by_id = {a.product_id: a for a in assessments}
    ranked, excluded = [], []

    for product in products:
        item = {**product}
        review = by_id.get(product["id"])
        price = product.get("price")
        if review:
            item.update(review.model_dump(exclude={"product_id"}))

        reasons = []
        if not review:
            reasons.append("not assessed")
        elif not review.meets_requirements:
            reasons.append("required specs not confirmed")
        if not price or price <= 0:
            reasons.append("no price found")
        elif (product.get("currency") or "").upper() != request["currency"]:
            reasons.append(f"price not confirmed in {request['currency']}")
        elif price > request["budget_per_unit"]:
            reasons.append("over budget")
        if product.get("in_stock") is False:
            reasons.append("out of stock")

        if reasons:
            excluded.append({**item, "reason": ", ".join(reasons)})
        else:
            ranked.append(item)

    if ranked:
        cheapest = min(p["price"] for p in ranked)
        best_ratio = max(p["spec_score"] / p["price"] for p in ranked) or 1
        for p in ranked:
            parts = {
                "price": cheapest / p["price"],
                "specs": p["spec_score"] / 10,
                "value": (p["spec_score"] / p["price"]) / best_ratio,
            }
            p["score"] = round(100 * sum(weights[k] * parts[k] for k in weights) / sum(weights.values()), 1)
            p["total"] = p["price"] * request["quantity"]
        ranked.sort(key=lambda p: (-p["score"], p["price"]))
    return ranked, excluded
