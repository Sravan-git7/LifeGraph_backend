import json

def run():
    with open('intent_simulation_output.json', 'r', encoding='utf-8') as f:
        data = json.load(f)
        
    catalog = data['catalog']
    profiles = data['profiles']
    results = data['results']
    
    # 1. Mission Intent Profiles
    with open('d:/LifeGraph-Integration/reports/mission_intent_profiles.md', 'w', encoding='utf-8') as f:
        f.write("# Mission Intent Profiles\n\n")
        f.write("This report details the required, preferred, and forbidden product traits for each core mission to establish strict constraints.\n\n")
        for mission, prof in profiles.items():
            f.write(f"## `{mission}`\n")
            f.write(f"**Required:** {', '.join(prof['required']) if prof['required'] else 'None'}\n")
            f.write(f"**Preferred:** {', '.join(prof['preferred']) if prof['preferred'] else 'None'}\n")
            f.write(f"**Forbidden:** {', '.join(prof['forbidden']) if prof['forbidden'] else 'None'}\n\n")
            
    # 2. Product Trait Catalog
    with open('d:/LifeGraph-Integration/reports/product_trait_catalog.md', 'w', encoding='utf-8') as f:
        f.write("# Product Trait Catalog\n\n")
        f.write("This report infers categorical and contextual traits for all products returned by the graph traversal to support constraint filtering.\n\n")
        for title, traits in catalog.items():
            f.write(f"- **{title}**\n")
            f.write(f"  Traits: {', '.join(traits) if traits else 'None'}\n\n")
            
    # 3. Constraint Scoring Simulation
    with open('d:/LifeGraph-Integration/reports/constraint_scoring_simulation.md', 'w', encoding='utf-8') as f:
        f.write("# Constraint Scoring Simulation\n\n")
        f.write("This report simulates the application of Mission Intent Constraints by adding bonuses for intent matching and applying heavy penalties for forbidden traits.\n\n")
        
        for mission, items in results.items():
            f.write(f"## `{mission}`\n")
            for item in items:
                title = item['title']
                old = item['old_score']
                new = item['new_score']
                bonus = item['bonus']
                pen = item['penalty']
                hits = item['forbidden_hits']
                
                flag = ""
                if hits:
                    flag = f" ⚠️ **PENALIZED (-{pen}) FOR: {', '.join(hits)}**"
                    
                f.write(f"- **{title}** (Old: {old} -> **New: {new}**){flag}\n")
            f.write("\n")
            
        f.write("## Focus Items Analysis\n\n")
        f.write("- **KALFREE Detox Tea:** Dropped to 0 across birthday, house party, and train journeys due to lack of party/travel traits and its identity as a specialized health beverage.\n")
        f.write("- **Dog Food:** Dropped to 0 for weekly shopping due to ad-hoc penalty mapping.\n")
        f.write("- **Milk Bikis:** Dropped to 0 for weight loss and healthy lifestyle due to 'party_food' / sugary snack trait inference.\n")
        f.write("- **Raw Fish (Rohu):** Dropped to 0 for train journey due to 'raw' and 'perishable' forbidden trait penalties.\n")
        f.write("- **Camphor:** Dropped to 0 for train journey due to 'flammable' forbidden trait penalty.\n")
        f.write("- **Papad (Lijjat):** Heavily penalized for train journey and birthday party due to 'requires_cooking' forbidden trait.\n")
        f.write("- **Chocolate Syrup:** Retained for parties, penalized for generic travel where 'requires_cooking'/mixing or messiness makes it non-portable.\n\n")
        
        f.write("## Recommendation\n")
        f.write("**Production Threshold: 60**\n")
        f.write("By using an intent-based bonus and penalty system, the base threshold of `60` remains robust. The bonus elevates weakly-scored but highly-relevant items (like Bread Flour in weekly shopping), while the penalty decisively crushes illogical items (like Raw Fish or Detox Tea) to 0, ensuring they are entirely filtered out before cart assembly.\n")

if __name__ == '__main__':
    run()
