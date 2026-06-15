import os
import sys

sys.path.insert(0, os.path.join(os.getcwd(), 'src'))
from orchestration.master_orchestrator import OutcomeOrchestrator

def main():
    orch = OutcomeOrchestrator()
    
    benchmark_queries = {
        "monthly_grocery_refill": "Need grocery refill for the month",
        "weekly_grocery_shopping": "Weekly grocery shopping",
        "weight_loss_journey": "Starting my weight loss journey",
        "healthy_lifestyle_start": "I want to start a healthy lifestyle",
        "birthday_party": "Planning a birthday party",
        "house_party": "Hosting a house party",
        "train_journey_essentials": "Train journey essentials",
        "chicken_biryani": "Making chicken biryani"
    }
    
    report = ["# Product Resolution Engine Validation\n"]
    report.append("## Objective\nVerify that the Cart Generation Engine outputs real catalog products, non-zero cart costs, and actual quantities after fixing the `FINAL_SCORE_THRESHOLD` percentage mismatch.\n")
    
    print("Running validation tests...")
    
    for mid, query in benchmark_queries.items():
        print(f"Running: {mid}")
        res = orch.run_outcome_intelligence(query)
        
        report.append(f"### Mission: {mid}")
        report.append(f"**Cart Cost:** ₹{res['cart']['estimated_total_cost']:.2f}")
        
        # We can extract the actual generated cart directly from res output if available,
        # but since 'run_outcome_intelligence' only returns the summary, we need the actual products.
        # Wait, 'res' does not contain 'cart_products' natively in the return dictionary of 'run_outcome_intelligence'.
        # Let's see what run_outcome_intelligence returns. It returns 'verification' and 'reasoning'.
        
        report.append("\n**Selected Products:**")
        products = res.get('cart', {}).get('products', [])
        if not products:
            report.append("None")
        else:
            for p in products:
                report.append(f"- {p['title']} (Qty: {p['quantity']}, Cost: ₹{p['estimated_cost']:.2f})")
                report.append(f"  *Reason:* {p['reason']}")
                
        report.append("\n**Recommended Products (Upsells):**")
        recs = res.get('verification', {}).get('recommended_products', [])
        if not recs:
            report.append("None")
        else:
            for r in recs:
                report.append(f"- {r}")
                
        report.append("\n---\n")

    os.makedirs('reports', exist_ok=True)
    with open('reports/product_resolution_fix_validation.md', 'w', encoding='utf-8') as f:
        f.write("\n".join(report))
        
    print("Report generated at reports/product_resolution_fix_validation.md")

if __name__ == '__main__':
    main()
