import os
import sys

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

# Setup Python path
sys.path.append(os.path.dirname(__file__))
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from src.engines.domains.cart_generation.service import CartGenerationService
from src.engines.domains.cart_generation.schemas import CartGenerationRequest
from src.intelligence.human_intelligence.goal_engine import MISSION_GOALS

def main():
    print("======================================================================")
    print("GOAL -> CAPABILITY -> PRODUCT VALIDATION")
    print("======================================================================\n")

    cart_service = CartGenerationService()
    benchmark_missions = list(MISSION_GOALS.keys())

    for mission_id in benchmark_missions:
        print(f"Testing Mission: {mission_id}")
        print("-" * 50)
        
        req = CartGenerationRequest(mission_id=mission_id, request_text="", parameters={"guest_count": 4, "user_id": "test_user"})
        res = cart_service.generate_cart(req)
        
        cost = res.estimated_total_cost
        
        # In our new architecture we repurposed graph_coverage for readiness_score
        readiness_score = res.graph_coverage
        
        # Print status lines
        for r in res.reasoning:
            if "Mission Status" in r or "Sanity Check" in r:
                print(f" > {r}")
                
        print(f" Cart Cost: Rs. {cost:.2f}")
        total_items = len(res.required_products) + len(res.optional_products)
        print(f" Total Products: {total_items}")
        
        if cost == 0:
            print(" [WARNING] Cart is empty / 0-cost!")
            
        print(" Required Products:")
        for rp in res.required_products[:3]: # show top 3
            print(f"   - {rp.title} (Qty: {rp.quantity})")
            print(f"     Why: {rp.reason}")
            
        print("=" * 50 + "\n")

if __name__ == "__main__":
    main()
