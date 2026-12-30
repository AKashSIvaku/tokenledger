from app.core.db import db
from app.services.cost import get_price, save_cost

done = {r["usage_log_id"] for r in db.table("cost_records").select("usage_log_id").execute().data}
count = 0
for log in db.table("usage_logs").select("*").execute().data:
    if log["id"] not in done:
        save_cost(log, get_price(log["model"]))
        count += 1
print("Calculated", count)
