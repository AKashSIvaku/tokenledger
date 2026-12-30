import getpass, random, uuid
import httpx

SUPABASE = "https://hnffurgwwhihkzunlgxg.supabase.co"
KEY = "sb_publishable_XzMqgQid8Wfgl9TZV3dJpA_AWVyJ-IM"
API = "http://127.0.0.1:8000"

login = httpx.post(f"{SUPABASE}/auth/v1/token?grant_type=password", headers={"apikey": KEY},
                   json={"email": "usera@test.com", "password": getpass.getpass("User A password: ")})
login.raise_for_status()
headers = {"Authorization": f"Bearer {login.json()['access_token']}"}
agent_id = httpx.get(f"{API}/agents", headers=headers).raise_for_status().json()[0]["id"]

def record():
    return {"agent_id": agent_id, "request_id": str(uuid.uuid4()),
            "model": random.choice(["sim-model-small", "sim-model-large"]),
            "input_tokens": random.randint(500, 20000), "output_tokens": random.randint(100, 4000),
            "cache_read_tokens": random.choice([0, 0, 2000]),
            "status": random.choice(["completed"] * 8 + ["failed"] * 2),
            "duration_ms": random.randint(300, 8000)}

for _ in range(30):
    data = record()
    print(httpx.post(f"{API}/usage/ingest", json=data, headers=headers, timeout=30).status_code, end=" ")

print("\nRetry of last record:", httpx.post(f"{API}/usage/ingest", json=data, headers=headers, timeout=30).status_code)
