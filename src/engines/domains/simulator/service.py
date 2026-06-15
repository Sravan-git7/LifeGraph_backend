from typing import List
from engines.domains.simulator.schemas import SimulatorRequest, SimulatorResponseData
from intelligence.human_intelligence import MISSION_SEMANTICS, simulate_mission_success, infer_product_knowledge
from foundation.graph.repository import GraphRepository
from engines.domains.category_guard import display_title_resolution

class SimulatorService:
    def __init__(self):
        self.graph_repo = GraphRepository()

    def run_mission_simulation(self, data: SimulatorRequest) -> SimulatorResponseData:
        all_product_knowledge = {}
        for pid in data.cart_products:
            meta = self.graph_repo.get_item(f"PRODUCT#{pid}", "METADATA") or {}
            title = display_title_resolution(pid, meta) or pid
            all_product_knowledge[pid] = infer_product_knowledge(pid, title)
            
        sim_result = simulate_mission_success(
            data.mission_id,
            data.cart_products,
            data.missing_critical,
            data.missing_important,
            all_product_knowledge
        )
        
        all_recommendations = list(set(data.recommended_additions + data.forgotten_items))
        
        # Calculate optimized_success based on the original formula but starting from new base
        current_success = sim_result.get("success_probability", 0)
        
        if all_recommendations:
            potential_improvement = 100 - current_success
            raw_improvement = int(potential_improvement * 0.75)
            improvement = min(40, raw_improvement)
            if potential_improvement > 0:
                improvement = max(min(potential_improvement, 5), improvement)
            optimized_success = min(100, current_success + improvement)
        else:
            optimized_success = current_success
            improvement = 0
            
        return SimulatorResponseData(
            current_success=current_success,
            optimized_success=optimized_success,
            improvement=improvement,
            recommended_additions=all_recommendations
        )
