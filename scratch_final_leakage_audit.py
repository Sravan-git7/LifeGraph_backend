"""
Full leakage audit across all 8 benchmark missions.
Searches the entire JSON response payload recursively for flagged products.
"""
import os, sys, json, time

sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

from orchestration.master_orchestrator import OutcomeOrchestrator

BENCHMARK_QUERIES = [
    ("monthly_grocery_refill",    "I need to refill my monthly grocery stock"),
    ("weekly_grocery_shopping",   "I need to do my weekly grocery shopping for my family of 4"),
    ("weight_loss_journey",       "I want to lose weight and need a diet plan"),
    ("healthy_lifestyle_start",   "I want to start eating healthy and need groceries"),
    ("birthday_party",            "I am planning a birthday party for 10 people"),
    ("house_party",               "I am hosting a house party for 15 guests"),
    ("train_journey_essentials",  "I am going on a train journey and need snacks"),
    ("chicken_biryani",           "I am cooking chicken biryani for 5 people"),
]

FLAGGED_TERMS = {
    "Milk Bikis":  ["milk bikis", "milk_bikis", "britannia milk"],
    "Camphor":     ["camphor", "mangalam_camphor", "mangalam camphor"],
    "Raw Fish":    ["rohu", "rohu fish", "rohu_fish"],
    "Detox Tea":   ["detox tea", "detox_tea", "kalfree detox"],
    "Aloe Vera":   ["aloevera", "aloe vera", "aloe_vera", "patanjali_aloevera"],
    "Dog Food":    ["dog food", "dog_food", "pedigree", "drools"],
}

FIELD_LABELS = {
    "cart":                    "CART PAYLOAD",
    "verification":            "VERIFICATION",
    "regret_prevention":       "REGRET PREVENTION",
    "simulation":              "SIMULATION",
    "final_recommendation":    "FINAL RECOMMENDATION",
    "reasoning":               "REASONING TEXT",
    "mission":                 "MISSION METADATA",
    "risk":                    "RISK",
}

def search_json(data, keywords, path=""):
    """Recursively search for any keyword in the JSON payload."""
    hits = []
    if isinstance(data, dict):
        for k, v in data.items():
            hits.extend(search_json(v, keywords, path + f".{k}"))
    elif isinstance(data, list):
        for i, item in enumerate(data):
            hits.extend(search_json(item, keywords, path + f"[{i}]"))
    elif isinstance(data, str):
        lower = data.lower()
        for kw in keywords:
            if kw in lower:
                hits.append((path, kw, data[:200]))
    return hits


def run_audit():
    orch = OutcomeOrchestrator()
    results = {}

    for mission_id, query in BENCHMARK_QUERIES:
        print(f"\n{'='*60}")
        print(f"Mission: {mission_id}")
        print(f"Query  : {query}")
        print('='*60)
        t0 = time.time()
        try:
            res = orch.run_outcome_intelligence(query)
            elapsed = time.time() - t0
        except Exception as e:
            print(f"  ERROR: {e}")
            results[mission_id] = {"error": str(e)}
            continue

        mission_results = {
            "elapsed_ms": round(elapsed * 1000),
            "leaks": {}
        }

        for flag_name, search_terms in FLAGGED_TERMS.items():
            hits = search_json(res, search_terms)
            if hits:
                mission_results["leaks"][flag_name] = [
                    {"path": h[0], "matched_term": h[1], "excerpt": h[2]} for h in hits
                ]
                for h in hits:
                    print(f"  [LEAK] {flag_name} @ {h[0]}")
                    print(f"         matched: '{h[1]}'")
                    print(f"         text   : {h[2][:120]}")
            else:
                print(f"  [CLEAN] {flag_name}")

        results[mission_id] = mission_results

    return results


if __name__ == "__main__":
    audit_data = run_audit()

    # Write raw results for later report generation
    out_path = os.path.join(os.path.dirname(__file__), "reports", "final_leakage_raw.json")
    with open(out_path, "w") as f:
        json.dump(audit_data, f, indent=2)
    print(f"\n\nRaw audit data written to: {out_path}")
