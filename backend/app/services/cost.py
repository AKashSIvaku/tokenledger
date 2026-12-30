from datetime import date
from decimal import Decimal
from app.core.db import db

M = Decimal(1_000_000)

def get_price(model: str) -> dict:
    rows = (db.table("model_pricing").select("*").eq("model", model)
            .lte("effective_from", date.today().isoformat())
            .order("effective_from", desc=True).limit(1).execute().data)
    if not rows:
        raise ValueError(f"No price for model {model}")
    return rows[0]

def calculate_cost(usage: dict, price: dict) -> dict:
    def part(tokens: str, rate: str) -> Decimal:
        return Decimal(usage.get(tokens, 0)) / M * Decimal(str(price[rate]))
    input_cost = part("input_tokens", "input_rate")
    output_cost = part("output_tokens", "output_rate")
    cache_cost = part("cache_read_tokens", "cache_read_rate") + part("cache_write_tokens", "cache_write_rate")
    return {"input_cost": input_cost, "output_cost": output_cost,
            "cache_cost": cache_cost, "total_cost": input_cost + output_cost + cache_cost}

def save_cost(usage_log: dict, price: dict) -> None:
    costs = {k: str(v) for k, v in calculate_cost(usage_log, price).items()}
    db.table("cost_records").insert(
        {"usage_log_id": usage_log["id"], "pricing_id": price["id"], **costs}).execute()
