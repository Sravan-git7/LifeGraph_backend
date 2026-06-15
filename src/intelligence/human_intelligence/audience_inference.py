"""
Audience Inference Engine

Infers the primary audience from the mission context, text, and parameters.
"""

def infer_audience(mission_id: str, query_text: str, parameters: dict) -> list:
    audience = []
    text_lower = query_text.lower() if query_text else ""
    
    # 1. Mission based defaults
    if mission_id == "weight_loss_journey" or mission_id == "healthy_lifestyle_start":
        audience.append("health-conscious")
        audience.append("adults")
        
    if mission_id == "train_journey_essentials":
        audience.append("travellers")
        
    if mission_id == "family_breakfast_setup" or mission_id == "weekly_grocery_shopping" or mission_id == "monthly_grocery_refill":
        audience.append("family")
        
    if mission_id == "birthday_party":
        if "kids" in text_lower or "children" in text_lower or "boy" in text_lower or "girl" in text_lower:
            audience.append("kids")
            audience.append("children")
        else:
            # Default birthday party often includes kids, but we look at params
            pass
            
    if mission_id == "house_party" or mission_id == "bachelor_party":
        audience.append("adults")
        
    if mission_id == "new_semester_setup" or mission_id == "hostel_essentials_refill":
        audience.append("students")
        audience.append("adults")

    # 2. Text based overrides
    if "kid" in text_lower or "child" in text_lower or "toddler" in text_lower:
        if "kids" not in audience: audience.append("kids")
        if "children" not in audience: audience.append("children")
        
    if "family" in text_lower:
        if "family" not in audience: audience.append("family")
        
    if "friends" in text_lower or "adults" in text_lower or "colleagues" in text_lower:
        if "adults" not in audience: audience.append("adults")

    # 3. Parameter based overrides
    age = parameters.get("age")
    if age is not None:
        if age < 13:
            if "kids" not in audience: audience.append("kids")
            if "children" not in audience: audience.append("children")
        elif age >= 18:
            if "adults" not in audience: audience.append("adults")
            
    # Normalize and read explicit audience parameters
    param_audience = parameters.get("audience")
    if param_audience:
        if isinstance(param_audience, list):
            for a in param_audience:
                if a in ["kids", "children"]:
                    if "kids" not in audience: audience.append("kids")
                    if "children" not in audience: audience.append("children")
                else:
                    if a not in audience: audience.append(a)
        else:
            if param_audience in ["kids", "children"]:
                if "kids" not in audience: audience.append("kids")
                if "children" not in audience: audience.append("children")
            else:
                if param_audience not in audience: audience.append(param_audience)

    if not audience:
        audience.append("general")
        
    return list(set(audience))
