import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))
from scratch_benchmark import load_catalog

products = load_catalog()
print(f"Loaded {len(products)} products.")

keywords = ["onion", "tomato", "mint", "ginger", "garlic"]
for pid, info in products.items():
    title = info["title"].lower()
    for kw in keywords:
        if kw in title:
            print(f"[{kw}] {pid}: {info['title']} (Rs {info['price']})")
