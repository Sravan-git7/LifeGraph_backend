from typing import List
from engines.domains.verification.schemas import VerificationRequest, VerificationResponseData
from foundation.graph.repository import GraphRepository
from engines.domains.category_guard import display_title_resolution, check_mismatch
import json
import os
import re

from intelligence.human_intelligence.goal_engine import get_mission_goals
from intelligence.human_intelligence.readiness_engine import calculate_mission_readiness
from intelligence.human_intelligence.human_relevance import evaluate_human_preference
from intelligence.human_intelligence.gap_analysis import generate_recommendations_from_gaps
from intelligence.human_intelligence.product_knowledge import infer_product_knowledge

class VerificationService:
    def __init__(self):
        self.graph_repo = GraphRepository()
        self._blueprints = None

    def _load_blueprints(self):
        if self._blueprints is None:
            try:
                project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))))
                blueprint_path = os.path.join(project_root, 'mission_blueprints.json')
                with open(blueprint_path, 'r') as f:
                    self._blueprints = json.load(f)
            except Exception:
                self._blueprints = {}
        return self._blueprints

    def verify(self, data: VerificationRequest) -> VerificationResponseData:
        all_product_knowledge = {}
        all_products_full = {}
        
        response = self.graph_repo.table.scan()
        items = response.get('Items', [])
        while 'LastEvaluatedKey' in response:
            response = self.graph_repo.table.scan(ExclusiveStartKey=response['LastEvaluatedKey'])
            items.extend(response.get('Items', []))
            
        for item in items:
            pk = item.get('PK', '')
            sk = item.get('SK', '')
            if pk.startswith('PRODUCT#') and sk == 'METADATA':
                pid = pk.split('#')[1]
                title = display_title_resolution(pid, item) or pid
                all_product_knowledge[pid] = infer_product_knowledge(pid, title)
                prod_info = dict(item)
                prod_info["title"] = title
                all_products_full[pid] = prod_info
                
        # Get target capabilities
        mission_goals = get_mission_goals(data.mission_id)
        target_capabilities = mission_goals.get("capabilities", {"critical": [], "important": [], "optional": []})
        
        all_caps = target_capabilities["critical"] + target_capabilities["important"] + target_capabilities["optional"]
        all_caps = list(dict.fromkeys(all_caps))
        
        cart_product_infos = {pid: all_product_knowledge[pid] for pid in data.cart_products if pid in all_product_knowledge}
        
        resolved_capabilities = {}
        for cap in all_caps:
            best_score = 0
            best_pid = None
            for pid, pk in cart_product_infos.items():
                pref = evaluate_human_preference(data.mission_id, cap, pk, ["general"])
                if pref["preference_score"] > 0 and pref["preference_score"] > best_score:
                    best_score = pref["preference_score"]
                    best_pid = pid
            
            if best_pid:
                resolved_capabilities[cap] = {
                    "primary_candidate": {"product_id": best_pid}
                }
                
        readiness = calculate_mission_readiness(data.mission_id, target_capabilities, resolved_capabilities)
        missing_capabilities = readiness["missing_capabilities"]
        
        # Recommendations from gaps
        recs = generate_recommendations_from_gaps(data.mission_id, missing_capabilities, all_products_full, ["general"])
        
        recommended_pids = [r["product_id"] for r in recs if r["product_id"] not in data.cart_products]
        recommended_pids = list(dict.fromkeys(recommended_pids))
        
        missing_crit = [m["capability"] for m in missing_capabilities if m["tier"] == "critical"]
        missing_imp = [m["capability"] for m in missing_capabilities if m["tier"] == "important"]
        missing_opt = [m["capability"] for m in missing_capabilities if m["tier"] == "optional"]
        
        return VerificationResponseData(
            readiness_score=readiness["readiness_score"],
            readiness_breakdown={"status": readiness["mission_status"]},
            required_items=[],  
            missing_items=missing_crit + missing_imp,
            critical_missing=missing_crit,
            important_missing=missing_imp,
            optional_missing=missing_opt, 
            recommended_products=recommended_pids
        )
