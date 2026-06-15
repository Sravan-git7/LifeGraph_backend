import os
import sys

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

# Add the src dir to path
sys.path.append(os.path.dirname(__file__))
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from src.foundation.graph.repository import GraphRepository
from src.engines.domains.category_guard import display_title_resolution

def run():
    print("Initializing GraphRepository...")
    repo = GraphRepository()
    
    print("Scanning graph table...")
    response = repo.table.scan()
    items = response.get('Items', [])
    while 'LastEvaluatedKey' in response:
        response = repo.table.scan(ExclusiveStartKey=response['LastEvaluatedKey'])
        items.extend(response.get('Items', []))
        
    print(f"Loaded {len(items)} items from graph.")
    
    missions = [
        "monthly_grocery_refill",
        "weekly_grocery_shopping",
        "weight_loss_journey",
        "healthy_lifestyle_start",
        "birthday_party",
        "house_party",
        "train_journey_essentials",
        "chicken_biryani"
    ]
    
    product_metadata = {}
    depends_on_map = {}
    substitutes_map = {}
    
    # Process edges
    for item in items:
        pk = item.get('PK', '')
        sk = item.get('SK', '')
        
        if pk.startswith('PRODUCT#'):
            pid = pk.split('#')[1]
            if sk == 'METADATA':
                title = display_title_resolution(pid, item)
                if title:
                    product_metadata[pid] = title
                else:
                    product_metadata[pid] = item.get('name', pid)
            elif sk.startswith('DEPENDS_ON#'):
                target = sk.split('#')[-1]
                if pid not in depends_on_map:
                    depends_on_map[pid] = []
                depends_on_map[pid].append(target)
            elif sk.startswith('SUBSTITUTES_FOR#'):
                target = sk.split('#')[-1]
                if pid not in substitutes_map:
                    substitutes_map[pid] = []
                substitutes_map[pid].append(target)

    results = {}

    for mission in missions:
        requires_edges = []
        optional_edges = []
        for item in items:
            pk = item.get('PK', '')
            sk = item.get('SK', '')
            if pk == f"MISSION#{mission}":
                if sk.startswith("REQUIRES#"):
                    requires_edges.append(sk.split('#')[-1])
                elif sk.startswith("OPTIONAL#"):
                    optional_edges.append(sk.split('#')[-1])
                    
        depends_on_reachable = set()
        substitutes_reachable = set()
        
        for req in requires_edges:
            if req in depends_on_map:
                for dep in depends_on_map[req]:
                    depends_on_reachable.add(dep)
            if req in substitutes_map:
                for sub in substitutes_map[req]:
                    substitutes_reachable.add(sub)
                    
        # For "top 20 products", we can just list required + optional + depends_on up to 20
        all_products = set(requires_edges + optional_edges + list(depends_on_reachable))
        # rank them by roughly whether they are required (3), depends (2), optional (1)
        ranked = []
        for p in all_products:
            score = 0
            if p in requires_edges: score += 3
            if p in depends_on_reachable: score += 2
            if p in optional_edges: score += 1
            ranked.append((p, score))
            
        ranked.sort(key=lambda x: x[1], reverse=True)
        top_20 = []
        for p, score in ranked[:20]:
            title = product_metadata.get(p, p)
            top_20.append(f"{title} (ID: {p}, Score: {score})")
            
        results[mission] = {
            "requires": len(requires_edges),
            "optional": len(optional_edges),
            "depends_on": len(depends_on_reachable),
            "substitutes": len(substitutes_reachable),
            "top_20": top_20
        }
        
    for m, d in results.items():
        print(f"\nMISSION: {m}")
        print(f"REQUIRES: {d['requires']}")
        print(f"OPTIONAL: {d['optional']}")
        print(f"DEPENDS_ON reachable: {d['depends_on']}")
        print(f"SUBSTITUTES reachable: {d['substitutes']}")
        print(f"TOP PRODUCTS: {', '.join([x.split(' (')[0] for x in d['top_20']])}")

if __name__ == '__main__':
    run()
