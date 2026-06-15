import os
import sys
import json

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

sys.path.append(os.path.dirname(__file__))
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))
from src.orchestration.master_orchestrator import OutcomeOrchestrator

MISSIONS_TO_CHECK = [
    ("healthy lifestyle start", "healthy_lifestyle_start"),
    ("train journey essentials", "train_journey_essentials"),
]

KEYWORDS = [
    ("Milk Bikis", "milk bikis"),
    ("Camphor", "camphor"),
    ("Raw Fish", "rohu fish"),
    ("Detox Tea", "detox tea"),
    ("Aloe Vera", "aloevera"),
]

def search_json(data, keyword, path=""):
    results = []
    if isinstance(data, dict):
        for k, v in data.items():
            results.extend(search_json(v, keyword, path + f".{k}"))
    elif isinstance(data, list):
        for i, item in enumerate(data):
            results.extend(search_json(item, keyword, path + f"[{i}]"))
    elif isinstance(data, str):
        if keyword in data.lower():
            results.append((path, data))
    return results

def main():
    orch = OutcomeOrchestrator()
    for query, mission_id in MISSIONS_TO_CHECK:
        print(f"\n=== Investigating Leakage for: {mission_id} ===")
        res = orch.run_outcome_intelligence(query)
        
        for kw_name, kw_val in KEYWORDS:
            matches = search_json(res, kw_val, "root")
            if matches:
                for path, text in matches:
                    print(f"[{kw_name}] found at {path}:")
                    print(f"  -> {text[:150]}...")
            else:
                print(f"[{kw_name}] NOT found.")

if __name__ == "__main__":
    main()
