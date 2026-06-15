import os

file_path = r"d:\LifeGraph-Integration\backend\src\engines\domains\cart_generation\service.py"

with open(file_path, "r") as f:
    content = f.read()

import re

# Add imports for Planner
import_pattern = r"from intelligence\.human_intelligence\.audience_inference import infer_audience"
replacement = """from intelligence.human_intelligence.planner import HumanPlanner
from intelligence.human_intelligence.audience_inference import infer_audience"""
content = re.sub(import_pattern, replacement, content, count=1)

# Modify _generate_cart_graph_pipeline to delegate to HumanPlanner
pipeline_pattern = re.compile(r"    def _generate_cart_graph_pipeline\(.*?\n    # ----------------------------------------------------------\n    # LEGACY TEMPLATE PIPELINE", re.DOTALL)

new_pipeline = """    def _generate_cart_graph_pipeline(
        self, mission_id: str, guest_count: int,
        required_pids, optional_pids,
        depends_on_map, substitutes_map,
        graph_degree, all_products,
        request_text: str = "",
        request_params: dict = None
    ) -> CartGenerationResponse:
        \"\"\"
        Phase 3: Human Planner Loop.
        CartGenerationService is now a thin wrapper.
        \"\"\"
        if request_params is None:
            request_params = {}
            
        # Instantiate Planner
        planner = HumanPlanner(all_products)
        
        # Delegate Intelligence
        plan = planner.generate_plan(mission_id, guest_count, request_text, request_params)
        
        # Package for Orchestrator
        reasoning = []
        reasoning.append(f"Mission Planner Executed. Final Status: {plan['final_status']}")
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
    # LEGACY TEMPLATE PIPELINE"""

content = pipeline_pattern.sub(new_pipeline, content)

with open(file_path, "w") as f:
    f.write(content)

print("CartGenerationService patched for Phase 3 Planner.")
