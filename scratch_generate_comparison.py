import os
import sys
import json

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

# Add the src dir to path
sys.path.append(os.path.dirname(__file__))
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from src.orchestration.master_orchestrator import OutcomeOrchestrator

def run():
    orchestrator = OutcomeOrchestrator()
    missions = [
        "monthly grocery refill",
        "weight loss journey",
        "birthday party",
        "house party",
        "chicken biryani"
    ]
    
    results = {}
    
    for query in missions:
        print(f"Running old system for: {query}")
        res = orchestrator.run_outcome_intelligence(query)
        # Extract cart details
        req_items = []
        opt_items = []
        # verification data has recommendations
        verification = res.get("verification", {})
        recs = verification.get("recommended_products", [])
        
        # We need the actual cart items
        # cart_products = [p.product_id for p in cg_res.required_products if p.priority == "CRITICAL"] 
        # But `run_outcome_intelligence` does not return the full cart product detail, only items_count. 
        # Actually it doesn't return the exact generated cart products in the final dictionary!
        # It returns:
        # "cart": {"items_count": ..., ...}
        # But wait, it might return reasoning. Let's check what it returns exactly.
        results[query] = res

    with open('old_system_results.json', 'w') as f:
        json.dump(results, f, indent=2)

if __name__ == '__main__':
    run()
