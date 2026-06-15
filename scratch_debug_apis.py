import os
import sys

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

sys.path.append(os.path.dirname(__file__))
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from fastapi.testclient import TestClient
from src.local_app import app

client = TestClient(app)

print("=== GET /carts ===")
try:
    res = client.get("/carts")
    print("Status:", res.status_code)
    print("Body:", res.json() if res.status_code == 200 else res.text)
except Exception as e:
    print("Exception:", e)

print("\n=== GET /relationships ===")
try:
    res = client.get("/relationships")
    print("Status:", res.status_code)
    print("Body:", res.json() if res.status_code == 200 else res.text)
except Exception as e:
    print("Exception:", e)
