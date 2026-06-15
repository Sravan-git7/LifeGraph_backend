import os
import sys

sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))
from engines.domains.cart_generation.service import CartGenerationService
from engines.domains.cart_generation.schemas import CartGenerationRequest
import json

def main():
    cart_service = CartGenerationService()
    
    missions = [
        "weight_loss_journey",
        "birthday_party",
        "train_journey_essentials",
        "monthly_grocery_refill",
        "chicken_biryani"
    ]

    output = []
    
    for m in missions:
        req = CartGenerationRequest(mission_id=m, request_text="Standard query", parameters={"guest_count": 25 if m == "birthday_party" else (3 if m == "train_journey_essentials" else 4)})
        res = cart_service.generate_cart(req)
        
        mission_out = {
            "mission_id": m,
            "reasoning": res.reasoning,
            "required_products": [{"title": p.title, "quantity": p.quantity, "cost": p.estimated_cost, "reason": p.reason} for p in res.required_products],
            "optional_products": [{"title": p.title, "quantity": p.quantity, "cost": p.estimated_cost, "reason": p.reason} for p in res.optional_products]
        }
        output.append(mission_out)
        
    with open("evidence.json", "w", encoding="utf-8") as f:
        json.dump(output, f, indent=2)

if __name__ == "__main__":
    main()
