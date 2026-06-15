import os
import sys

# Setup Python path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from engines.domains.cart_generation.service import CartGenerationService
from engines.domains.cart_generation.schemas import CartGenerationRequest
from intelligence.human_intelligence.goal_engine import MISSION_GOALS

def main():
    print("======================================================================")
    print("TRUE HUMAN PLANNER VALIDATION (PHASE 3)")
    print("======================================================================\n")

    cart_service = CartGenerationService()
    
    benchmark_missions = [
        "monthly_grocery_refill",
        "weekly_grocery_shopping",
        "weight_loss_journey",
        "healthy_lifestyle_start",
        "birthday_party",
        "house_party",
        "train_journey_essentials",
        "chicken_biryani"
    ]

    for mission_id in benchmark_missions:
        print(f"Testing Mission: {mission_id}")
        print("-" * 50)
        
        req = CartGenerationRequest(mission_id=mission_id, request_text="", parameters={"guest_count": 4, "user_id": "test_user"})
        res = cart_service.generate_cart(req)
        
        cost = res.estimated_total_cost
        
        # Read final status from reasoning
        final_status = "UNKNOWN"
        for r in res.reasoning:
            if "Final Status:" in r:
                final_status = r.split("Final Status: ")[1]
            print(f" > {r}")
                
        print(f" Cart Cost: Rs. {cost:.2f}")
        total_items = len(res.required_products) + len(res.optional_products)
        print(f" Total Products: {total_items}")
        
        if cost == 0:
            print(" [WARNING] Cart is empty / 0-cost!")
            
        print(" Required Products:")
        for rp in res.required_products[:3]: # show top 3
            print(f"   - {rp.title} (Qty: {rp.quantity})")
            print(f"     Explanation: {rp.reason}")
            
        print("=" * 50 + "\n")

if __name__ == "__main__":
    main()
