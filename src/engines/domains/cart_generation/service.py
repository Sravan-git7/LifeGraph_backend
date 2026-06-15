import math
import re
from typing import Dict, List, Any, Set, Tuple

from foundation.graph.repository import GraphRepository
from .schemas import CartGenerationRequest, CartGenerationResponse, CartProduct, Substitution
from engines.domains.category_guard import display_title_resolution, check_mismatch

from intelligence.human_intelligence.planner import HumanPlanner
from intelligence.human_intelligence.audience_inference import infer_audience
from intelligence.human_intelligence.serving_capacity import calculate_quantity
from intelligence.human_intelligence.goal_engine import get_mission_goals
from intelligence.human_intelligence.audience_engine import adapt_capabilities_for_audience
from intelligence.human_intelligence.capability_resolver import resolve_capability
from intelligence.human_intelligence.readiness_engine import calculate_mission_readiness
from intelligence.human_intelligence.sanity_validator import validate_cart_sanity
from intelligence.human_intelligence.gap_analysis import generate_recommendations_from_gaps
from intelligence.human_intelligence.memory_layer import store_mission_outcome, get_memory_boost
from intelligence.human_intelligence.explanation_engine import generate_product_explanation

# Scoring thresholds
FINAL_SCORE_THRESHOLD = 50   # Need to be tuned, let's use 50 for now since we have a new formula

MISSION_INTENT_PROFILES: Dict[str, Dict[str, List[str]]] = {
    "monthly_grocery_refill": {
        "required":  ["bulk_item", "cooking_ingredient"],
        "preferred": ["healthy", "snack", "beverage"],
        "forbidden": ["travel_food", "party_food"],
        # Detox Tea is marked CRITICAL in graph but is not a staple grocery item.
        "blacklist":  ["kalfree_detox_tea"]
    },
    "weekly_grocery_shopping": {
        "required":  ["perishable", "cooking_ingredient"],
        "preferred": ["healthy", "snack", "beverage"],
        "forbidden": ["bulk_item"],
        # Milk Bikis is a children's snack; not a weekly grocery staple.
        # Detox Tea is not a standard weekly household grocery.
        "blacklist":  [
            "britannia_milk_bikis_milk_biscuits_pouch_280g_300g_weight_may_vary",
            "kalfree_detox_tea"
        ]
    },
    "weight_loss_journey": {
        "required":  ["healthy"],
        "preferred": ["snack", "beverage"],
        "forbidden": ["dessert", "party_food"],
        "blacklist":  []
    },
    "healthy_lifestyle_start": {
        "required":  ["healthy"],
        "preferred": ["snack", "beverage", "cooking_ingredient"],
        "forbidden": ["dessert", "party_food"],
        "blacklist":  []
    },
    "birthday_party": {
        "required":  ["party_food", "dessert"],
        "preferred": ["snack", "beverage"],
        "forbidden": ["raw", "healthy", "bulk_item", "cooking_ingredient"],
        # Milk Bikis: children's biscuit — wrong context for an adult party.
        "blacklist":  ["britannia_milk_bikis_milk_biscuits_pouch_280g_300g_weight_may_vary"]
    },
    "house_party": {
        "required":  ["party_food", "snack"],
        "preferred": ["beverage", "dessert"],
        "forbidden": ["raw", "bulk_item", "healthy", "cooking_ingredient"],
        # Milk Bikis: children's biscuit — wrong context for a house party.
        "blacklist":  ["britannia_milk_bikis_milk_biscuits_pouch_280g_300g_weight_may_vary"]
    },
    "train_journey_essentials": {
        "required":  ["portable", "travel_food"],
        "preferred": ["snack", "beverage"],
        "forbidden": ["raw", "requires_cooking", "flammable", "perishable", "cooking_ingredient"],
        # Detox Tea: requires brewing, mission-irrelevant.
        # Aloe Vera Juice 1L: heavy, non-portable, not travel-appropriate.
        "blacklist":  [
            "kalfree_detox_tea",
            "patanjali_aloevera_fibre_juice_1l"
        ]
    },
    "chicken_biryani": {
        "required":  ["cooking_ingredient"],
        "preferred": ["raw"],
        "forbidden": ["travel_food", "dessert", "party_food"],
        "blacklist":  []
    }
}

# Set of missions that have graph coverage and should use the new pipeline.
GRAPH_SUPPORTED_MISSIONS: Set[str] = set(MISSION_INTENT_PROFILES.keys())

# Scoring thresholds
INTENT_SCORE_THRESHOLD  = 60    # Products below this are dropped after Phase 1
UTILITY_SCORE_THRESHOLD = 40    # Min utility score required
FINAL_SCORE_THRESHOLD   = 40    # Weighted average cutoff score (max 100)


class CartGenerationService:
    def __init__(self):
        self.graph_repo = GraphRepository()

    # ----------------------------------------------------------
    # PHASE 3 — GRAPH-FIRST ARCHITECTURE (with template fallback)
    # ----------------------------------------------------------

    def generate_cart(self, request: CartGenerationRequest) -> CartGenerationResponse:
        mission_id = request.mission_id
        params     = request.parameters

        guest_count = params.get("guest_count")
        if guest_count is None:
            guest_count = params.get("family_size")
        if guest_count is None:
            guest_count = 1
            
        request_text = getattr(request, "request_text", "")

        # 1. Full table scan (once per call)
        response = self.graph_repo.table.scan()
        items    = response.get('Items', [])
        while 'LastEvaluatedKey' in response:
            response = self.graph_repo.table.scan(ExclusiveStartKey=response['LastEvaluatedKey'])
            items.extend(response.get('Items', []))

        # 2. Extract graph relationships
        required_pids  = set()
        optional_pids  = set()
        depends_on_map = {}
        substitutes_map = {}
        graph_degree   = {}
        all_products   = {}

        for item in items:
            pk = item.get('PK', '')
            sk = item.get('SK', '')

            if pk.startswith('MISSION#') and pk.split('#')[1] == mission_id:
                if sk.startswith('REQUIRES#PRODUCT#'):
                    required_pids.add(sk.split('#')[-1])
                elif sk.startswith('OPTIONAL#PRODUCT#'):
                    optional_pids.add(sk.split('#')[-1])
            elif pk.startswith('PRODUCT#'):
                pid = pk.split('#')[1]
                graph_degree[pid] = graph_degree.get(pid, 0) + 1
                if sk == 'METADATA':
                    resolved_title = display_title_resolution(pid, item)
                    if resolved_title:
                        prod_info = dict(item)
                        prod_info['title'] = resolved_title
                        prod_info['id']    = pid
                        mismatch, _ = check_mismatch(mission_id, prod_info)
                        if not mismatch:
                            all_products[pid] = prod_info
                elif sk.startswith('DEPENDS_ON#PRODUCT#'):
                    target_id = sk.split('#')[-1]
                    depends_on_map.setdefault(pid, []).append(target_id)
                elif sk.startswith('SUBSTITUTES_FOR#PRODUCT#'):
                    target_id = sk.split('#')[-1]
                    substitutes_map.setdefault(pid, []).append(target_id)

        # ======================================================
        # PHASE 3: Route — Graph pipeline or Legacy template?
        # ======================================================
        use_graph_pipeline = mission_id in GRAPH_SUPPORTED_MISSIONS or mission_id in ("family_breakfast", "road_trip", "office_lunch")

        if use_graph_pipeline:
            return self._generate_cart_graph_pipeline(
                mission_id, guest_count,
                required_pids, optional_pids,
                depends_on_map, substitutes_map,
                graph_degree, all_products,
                request_text, params
            )
        else:
            return self._generate_cart_legacy_template(
                mission_id, guest_count,
                required_pids, optional_pids,
                depends_on_map, substitutes_map,
                graph_degree, all_products
            )

    # ----------------------------------------------------------
    # GRAPH PIPELINE — Intent + Utility filters
    # ----------------------------------------------------------

    def _generate_cart_graph_pipeline(
        self, mission_id: str, guest_count: int,
        required_pids, optional_pids,
        depends_on_map, substitutes_map,
        graph_degree, all_products,
        request_text: str = "",
        request_params: dict = None
    ) -> CartGenerationResponse:
        """
        Phase 3: Human Planner Loop.
        CartGenerationService is now a thin wrapper.
        """
        if request_params is None:
            request_params = {}

        # Apply mission-level blacklist and forbidden-tag filter before planner
        profile  = MISSION_INTENT_PROFILES.get(mission_id, {})
        blacklist = set(profile.get("blacklist", []))
        forbidden_tags = set(profile.get("forbidden", []))

        from intelligence.human_intelligence.product_knowledge import infer_product_knowledge
        filtered_products = {}
        for pid, prod in all_products.items():
            if pid in blacklist:
                continue
            knowledge = infer_product_knowledge(pid, prod.get("title", ""))
            prod_tags = set(knowledge.get("human_categories", [])) | set(knowledge.get("traits", []))
            if forbidden_tags and prod_tags & forbidden_tags:
                continue
            filtered_products[pid] = prod

        # Instantiate Planner with filtered catalog
        planner = HumanPlanner(filtered_products)
        
        # Delegate Intelligence
        plan = planner.generate_plan(mission_id, guest_count, request_text, request_params)
        
        # Package for Orchestrator
        reasoning = []
        reasoning.append(f"Mission Planner Executed. Final Status: {plan['final_status']}")
        if plan.get("human_explanation"):
            reasoning.append("")
            reasoning.append("=== HUMAN ADVISOR PLAN ===")
            reasoning.extend(plan["human_explanation"].split("\n"))
            reasoning.append("==========================")
            reasoning.append("")
        if plan.get("simulation_trace"):
            reasoning.extend(plan["simulation_trace"])
        if plan.get("repair_attempts"):
            reasoning.extend(plan["repair_attempts"])
            
        reasoning.append(f"Resolved Capabilities: {len(plan['resolved_capabilities'])}")
        reasoning.append(f"Recovered Capabilities: {len(plan['recovered_capabilities'])}")
        
        # We repurpose graph_coverage to return 100 if success, else 50
        readiness_score = 100 if plan['final_status'] == "SUCCESS" else (50 if plan['final_status'] == "PARTIAL" else 0)
        
        return CartGenerationResponse(
            mission_id=mission_id,
            required_products=plan["required_products"],
            optional_products=plan["optional_products"],
            estimated_total_cost=plan["estimated_total_cost"],
            estimated_serving_capacity=guest_count,
            graph_coverage=readiness_score, 
            reasoning=reasoning,
            substitutions=[],
            mission_coherence_score=readiness_score
        )

    # ----------------------------------------------------------
    # LEGACY TEMPLATE PIPELINE (unchanged for unknown missions)
    # ----------------------------------------------------------

    def _generate_cart_legacy_template(
        self, mission_id: str, guest_count: int,
        required_pids, optional_pids,
        depends_on_map, substitutes_map,
        graph_degree, all_products
    ) -> CartGenerationResponse:
        """
        Original template-keyword pipeline preserved exactly as-is.
        Used for missions NOT in GRAPH_SUPPORTED_MISSIONS.
        """
        import json, os

        project_root   = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))))
        blueprint_path = os.path.join(project_root, 'mission_blueprints.json')
        try:
            with open(blueprint_path, 'r') as f:
                blueprints = json.load(f)
        except Exception:
            blueprints = {}

        bp           = blueprints.get(mission_id, {})
        critical_kws = bp.get("critical", [])
        important_kws= bp.get("important", [])
        optional_kws = bp.get("optional", [])

        def matches_specific_keyword(title: str, tags: list, kw: str) -> bool:
            title_lower = title.lower()
            # Non-food guard:
            if any(sig in title_lower for sig in ["toy", "plush", "cushion", "doll", "game", "non-food", "apparel", "dog food", "cat food", "pet food"]):
                return False
            tags_lower  = [t.lower() for t in tags]
            kw_lower    = kw.lower()
            if kw_lower == "rice":    return "rice" in title_lower
            if kw_lower == "atta":    return "atta" in title_lower
            if kw_lower in ("oil", "cooking oil"):
                return "oil" in title_lower or "ghee" in title_lower
            if kw_lower == "dal":     return "dal" in title_lower
            if kw_lower == "milk":    return "milk" in title_lower
            if kw_lower == "oats":    return "oat" in title_lower
            if kw_lower == "green tea":
                return "green tea" in title_lower or "green_tea" in title_lower
            if kw_lower == "honey":   return "honey" in title_lower
            if kw_lower == "seeds":
                return "seeds" in title_lower or "seed" in title_lower or "chia" in title_lower
            if kw_lower == "salt":    return "salt" in title_lower
            if kw_lower == "sugar":   return "sugar" in title_lower or "sweet" in title_lower
            if kw_lower == "tea":     return "tea" in title_lower or "chai" in title_lower
            if kw_lower == "coffee":  return "coffee" in title_lower
            if kw_lower == "bread":   return "bread" in title_lower or "bun" in title_lower
            if kw_lower == "paneer":  return "paneer" in title_lower or "tofu" in title_lower
            if kw_lower == "curd":
                return "curd" in title_lower or "yoghurt" in title_lower or "yogurt" in title_lower
            if kw_lower == "eggs":    return "egg" in title_lower
            if kw_lower == "breakfast":
                # Exclude processed sweet cereals/syrups from breakfast keyword match
                if any(x in title_lower for x in ["cornflake", "cornflakes", "chocos", "variety pack"]):
                    return False
                return any(k in title_lower for k in ["breakfast","cereal","muesli","oats","milk","bread","jam","honey","juice"])
            if kw_lower == "snacks":
                return any(k in title_lower for k in ["snack","chips","namkeen","biscuit","cookie","popz","papad"])
            if kw_lower == "dry fruits":
                return any(k in title_lower for k in ["dry fruit","almond","cashew","raisin","date","walnut","apricot","kesar","saffron"])
            if kw_lower in tags_lower: return True
            for tag in tags_lower:
                if kw_lower in tag: return True
            if len(kw_lower) <= 3:
                return bool(re.search(r'\b' + re.escape(kw_lower) + r'\b', title_lower))
            return kw_lower in title_lower

        scored_products = []
        for pid, prod in all_products.items():
            title   = prod['title']
            tags    = prod.get('semanticTags', [])
            priority_tier   = 0
            matched_crit_kw = matched_imp_kw = matched_opt_kw = None
            for kw in critical_kws:
                if matches_specific_keyword(title, tags, kw):
                    priority_tier = 3; matched_crit_kw = kw; break
            if priority_tier == 0:
                for kw in important_kws:
                    if matches_specific_keyword(title, tags, kw):
                        priority_tier = 2; matched_imp_kw = kw; break
            if priority_tier == 0:
                for kw in optional_kws:
                    if matches_specific_keyword(title, tags, kw):
                        priority_tier = 1; matched_opt_kw = kw; break
            if priority_tier == 0:
                if pid in required_pids: priority_tier = 3
                elif pid in optional_pids: priority_tier = 1
            match_score = 0.0
            if pid in required_pids:  match_score += 3.0
            elif pid in optional_pids: match_score += 2.0
            is_dep = any(
                req_pid in depends_on_map and pid in depends_on_map[req_pid]
                for req_pid in required_pids
            )
            if is_dep: match_score += 1.5
            if mission_id in str(prod.get('primary_missions',[])) or mission_id in str(prod.get('secondary_missions',[])):
                match_score += 1.5
            elif mission_id in str(prod.get('missionHints', [])):
                match_score += 1.0
            if priority_tier == 3: match_score += 1.0
            elif priority_tier == 2: match_score += 0.8
            elif priority_tier == 1: match_score += 0.5
            rel_score = graph_degree.get(pid, 0)
            scored_products.append({
                "product_id": pid, "title": title, "prod_info": prod,
                "priority_tier": priority_tier, "match_score": match_score,
                "rel_score": rel_score,
                "matched_crit_kw": matched_crit_kw,
                "matched_imp_kw":  matched_imp_kw,
                "matched_opt_kw":  matched_opt_kw
            })

        selected_critical = []; selected_important = []; selected_optional = []
        selected_pids     = set()
        for kw in critical_kws:
            cands = [p for p in scored_products if p['priority_tier']==3 and p['matched_crit_kw']==kw and p['product_id'] not in selected_pids]
            if cands:
                cands.sort(key=lambda x:(x['match_score'],x['rel_score']),reverse=True)
                selected_critical.append(cands[0]); selected_pids.add(cands[0]['product_id'])
        rem = [p for p in scored_products if p['priority_tier']==3 and p['product_id'] not in selected_pids]
        rem.sort(key=lambda x:(x['match_score'],x['rel_score']),reverse=True)
        for p in rem:
            if len(selected_critical)>=5: break
            selected_critical.append(p); selected_pids.add(p['product_id'])
        for kw in important_kws:
            cands = [p for p in scored_products if p['priority_tier']==2 and p['matched_imp_kw']==kw and p['product_id'] not in selected_pids]
            if cands:
                cands.sort(key=lambda x:(x['match_score'],x['rel_score']),reverse=True)
                selected_important.append(cands[0]); selected_pids.add(cands[0]['product_id'])
        for kw in optional_kws:
            cands = [p for p in scored_products if p['priority_tier']==1 and p['matched_opt_kw']==kw and p['product_id'] not in selected_pids]
            if cands:
                cands.sort(key=lambda x:(x['match_score'],x['rel_score']),reverse=True)
                selected_optional.append(cands[0]); selected_pids.add(cands[0]['product_id'])

        def get_total_size():
            return len(selected_critical)+len(selected_important)+len(selected_optional)

        if get_total_size()<8:
            ri=[p for p in scored_products if p['priority_tier']==2 and p['product_id'] not in selected_pids]
            ri.sort(key=lambda x:(x['match_score'],x['rel_score']),reverse=True)
            for p in ri:
                if get_total_size()>=8: break
                selected_important.append(p); selected_pids.add(p['product_id'])
        if get_total_size()<8:
            ro=[p for p in scored_products if p['priority_tier']==1 and p['product_id'] not in selected_pids]
            ro.sort(key=lambda x:(x['match_score'],x['rel_score']),reverse=True)
            for p in ro:
                if get_total_size()>=8: break
                selected_optional.append(p); selected_pids.add(p['product_id'])
        if get_total_size()<8:
            rc=[p for p in scored_products if p['priority_tier']==3 and p['product_id'] not in selected_pids]
            rc.sort(key=lambda x:(x['match_score'],x['rel_score']),reverse=True)
            for p in rc:
                if get_total_size()>=8: break
                selected_critical.append(p); selected_pids.add(p['product_id'])
        if get_total_size()<8:
            selected_subcats=set(p['prod_info'].get('subcategory') for p in selected_critical+selected_important+selected_optional if p['prod_info'].get('subcategory'))
            ec=[p for p in scored_products if p['product_id'] not in selected_pids]
            ec.sort(key=lambda x:(x['prod_info'].get('subcategory') in selected_subcats,x['match_score'],x['rel_score']),reverse=True)
            for item in ec:
                if get_total_size()>=8: break
                selected_optional.append(item); selected_pids.add(item['product_id'])

        selected_critical.sort(key=lambda x:x['match_score'],reverse=True)
        selected_important.sort(key=lambda x:x['match_score'],reverse=True)
        selected_optional.sort(key=lambda x:x['match_score'],reverse=True)

        def make_reason(priority_tier, matched_kw, m_id):
            m_name   = m_id.replace('_',' ')
            tier_str = "critical staple" if priority_tier==3 else ("important component" if priority_tier==2 else "optional choice")
            return f"Selected because it is a {tier_str} ({matched_kw}) for {m_name}." if matched_kw else f"Selected because it is a {tier_str} for {m_name}."

        def compute_quantity(product_id):
            serves_edges = self.graph_repo.query_by_pk(f"PRODUCT#{product_id}","SERVES#")
            serves_per_unit=1
            for edge in serves_edges:
                sk=edge.get("SK",""); parts=sk.split("#")
                if len(parts)>=3:
                    match=re.search(r'(\d+)',parts[2])
                    if match: serves_per_unit=max(1,int(match.group(1)))
            return math.ceil(guest_count/serves_per_unit)

        required_products=[]; optional_products=[]; total_cost=0.0; reasoning=[]
        for p in selected_critical:
            pid=p['product_id']; qty=compute_quantity(pid)
            price=float(p['prod_info'].get('price',0.0)); cost=qty*price; total_cost+=cost
            required_products.append(CartProduct(product_id=pid,title=p['title'],quantity=qty,priority="CRITICAL",estimated_cost=cost,reason=make_reason(3,p['matched_crit_kw'],mission_id)))
        for p in selected_important:
            pid=p['product_id']; qty=compute_quantity(pid)
            price=float(p['prod_info'].get('price',0.0)); cost=qty*price; total_cost+=cost
            required_products.append(CartProduct(product_id=pid,title=p['title'],quantity=qty,priority="IMPORTANT",estimated_cost=cost,reason=make_reason(2,p['matched_imp_kw'],mission_id)))
        for p in selected_optional:
            pid=p['product_id']; qty=compute_quantity(pid)
            price=float(p['prod_info'].get('price',0.0)); cost=qty*price; total_cost+=cost
            optional_products.append(CartProduct(product_id=pid,title=p['title'],quantity=qty,priority="OPTIONAL",estimated_cost=cost,reason=make_reason(1,p['matched_opt_kw'],mission_id)))

        substitutions=[]
        for p in selected_critical+selected_important+selected_optional:
            pid=p['product_id']; subs=substitutes_map.get(pid,[])
            alt_titles=[all_products[s]['title'] for s in subs if s in all_products]
            if alt_titles: substitutions.append(Substitution(product=p['title'],alternatives=alt_titles))

        covered_crit=set(); covered_imp=set(); covered_opt=set()
        for p in selected_critical:
            if p['matched_crit_kw']: covered_crit.add(p['matched_crit_kw'])
        for p in selected_important:
            if p['matched_imp_kw']: covered_imp.add(p['matched_imp_kw'])
        for p in selected_optional:
            if p['matched_opt_kw']: covered_opt.add(p['matched_opt_kw'])

        total_crit=len(critical_kws); total_imp=len(important_kws); total_opt=len(optional_kws)
        crit_weight=(len(covered_crit)/total_crit*40) if total_crit>0 else 40
        cat_alignment=30.0
        total_kws=total_crit+total_imp+total_opt
        covered_kws=len(covered_crit)+len(covered_imp)+len(covered_opt)
        bp_coverage=(covered_kws/total_kws*30) if total_kws>0 else 30
        mission_coherence_score=min(100,max(0,int(crit_weight+cat_alignment+bp_coverage)))
        graph_coverage=int((len(covered_crit)+len(covered_imp))/max(1,total_crit+total_imp)*100)

        reasoning.append(f"[LEGACY TEMPLATE] Cart formulated for '{mission_id}'. Size: {get_total_size()} products. Coherence: {mission_coherence_score}%.")

        return CartGenerationResponse(
            mission_id=mission_id,
            required_products=required_products,
            optional_products=optional_products,
            estimated_total_cost=total_cost,
            estimated_serving_capacity=guest_count,
            graph_coverage=graph_coverage,
            reasoning=reasoning,
            substitutions=substitutions,
            mission_coherence_score=mission_coherence_score
        )
