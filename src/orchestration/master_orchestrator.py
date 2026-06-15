import logging
from typing import Dict, Any

from engines.domains.mission_detection.service import MissionDetectionService
from engines.domains.mission_detection.schemas import MissionDetectionRequest
from engines.domains.cart_generation.service import CartGenerationService, GRAPH_SUPPORTED_MISSIONS, MISSION_INTENT_PROFILES
from engines.domains.cart_generation.schemas import CartGenerationRequest
from engines.domains.verification.service import VerificationService
from engines.domains.verification.schemas import VerificationRequest
from engines.domains.risk.service import RiskService
from engines.domains.risk.schemas import RiskRequest
from engines.domains.regret_prevention.service import RegretPreventionService
from engines.domains.regret_prevention.schemas import RegretPreventionRequest
from engines.domains.simulator.service import SimulatorService
from engines.domains.simulator.schemas import SimulatorRequest

logger = logging.getLogger(__name__)

class OutcomeOrchestrator:
    def __init__(self):
        self.mission_detection = MissionDetectionService()
        self.cart_generation = CartGenerationService()
        self.verification = VerificationService()
        self.risk = RiskService()
        self.regret_prevention = RegretPreventionService()
        self.simulator = SimulatorService()

    # ------------------------------------------------------------------
    # UNIVERSAL INTENT FILTER (Orchestrator-level post-processing)
    # ------------------------------------------------------------------
    def _build_forbidden_pid_set(self, mission_id: str) -> set:
        """
        For a given mission, resolve every product id that carries at least
        one forbidden trait.  Returns a set of product_id strings.
        Called once per request and reused across all filter sites.

        Two sources feed the set:
        1. 'blacklist' in MISSION_INTENT_PROFILES  — exact product-id overrides
        2. Trait inference scan  — products whose inferred traits intersect 'forbidden'
        """
        if mission_id not in GRAPH_SUPPORTED_MISSIONS:
            return set()

        from boto3.dynamodb.conditions import Attr
        from foundation.graph.repository import GraphRepository
        from engines.domains.category_guard import display_title_resolution
        from intelligence.human_intelligence import infer_product_knowledge

        profile = MISSION_INTENT_PROFILES.get(mission_id, {})
        forbidden_traits = set(profile.get("forbidden", []))

        # Seed from explicit blacklist entries first.
        forbidden_pids: set = set(profile.get("blacklist", []))

        if not forbidden_traits:
            logger.debug(f"[INTENT FILTER] '{mission_id}' blacklist only: {forbidden_pids}")
            return forbidden_pids

        _repo = GraphRepository()
        cart_service = self.cart_generation

        # Scan only METADATA items using the correct boto3 Attr condition expression.
        response = _repo.table.scan(FilterExpression=Attr("SK").eq("METADATA"))
        items = response.get("Items", [])
        while "LastEvaluatedKey" in response:
            response = _repo.table.scan(
                ExclusiveStartKey=response["LastEvaluatedKey"],
                FilterExpression=Attr("SK").eq("METADATA"),
            )
            items.extend(response.get("Items", []))

        for item in items:
            pk = item.get("PK", "")
            sk = item.get("SK", "")
            if not pk.startswith("PRODUCT#") or sk != "METADATA":
                continue
            pid = pk.split("#")[1]
            title = display_title_resolution(pid, item) or pid
            prod_info = dict(item)
            prod_info["title"] = title
            prod_info["id"] = pid
            knowledge = infer_product_knowledge(pid, title)
            traits = set(knowledge.get("traits", []))
            categories = set(knowledge.get("human_categories", []))
            all_tags = traits | categories
            
            # 1. Non-food / pet / cleaning items are forbidden in all food / beverage / party missions
            if mission_id in ("weight_loss_journey", "healthy_lifestyle_start", "chicken_biryani", "family_breakfast", "office_lunch", "weekly_grocery_shopping", "birthday_party", "house_party", "train_journey_essentials", "road_trip"):
                if any(x in all_tags for x in ("non_food", "pet_food", "cleaning_supply", "flammable", "religious_item")):
                    forbidden_pids.add(pid)
                    continue

            # 2. Party missions forbidden items: no cooking ingredients, no raw meats, no detox/supplements
            if mission_id in ("birthday_party", "house_party"):
                if any(x in all_tags for x in ("cooking_ingredient", "raw_meat", "detox", "supplement", "health_supplement", "herbal_juice")):
                    forbidden_pids.add(pid)
                    continue

            # 3. Travel missions forbidden items: no raw, no cooking required, no heavy/bulky, no detox/supplements/herbal juice
            if mission_id in ("train_journey_essentials", "road_trip"):
                if any(x in all_tags for x in ("raw_meat", "requires_cooking", "cooking_ingredient", "detox", "supplement", "health_supplement", "herbal_juice")):
                    forbidden_pids.add(pid)
                    continue

            # 4. Weight loss / healthy lifestyle: no junk food, no chocolate, no dessert, no sugar/processed
            if mission_id in ("weight_loss_journey", "healthy_lifestyle_start"):
                if any(x in all_tags for x in ("chocolate_bar", "chocolate_syrup", "junk_food", "fried", "dessert", "party_food")):
                    forbidden_pids.add(pid)
                    continue

            if set(traits).intersection(forbidden_traits):
                forbidden_pids.add(pid)
                logger.debug(
                    f"[INTENT FILTER] '{pid}' marked forbidden for '{mission_id}' "
                    f"(traits: {set(traits) & forbidden_traits})"
                )

        logger.debug(f"[INTENT FILTER] '{mission_id}' total forbidden pids: {len(forbidden_pids)}")
        return forbidden_pids

    def _filter_list(self, pid_list: list, forbidden_pids: set) -> list:
        """Remove any product id that is in the forbidden set."""
        return [p for p in pid_list if p not in forbidden_pids]

    def _sanitize_reasoning(self, reasoning: list, forbidden_pids: set) -> list:
        """
        Remove any reasoning sentence that mentions a forbidden product id.
        Checks both underscore form (product_id) and space form (product id).
        """
        if not forbidden_pids:
            return reasoning
        sanitized = []
        for sentence in reasoning:
            lower = sentence.lower()
            mentions_forbidden = any(
                pid.lower().replace("_", " ") in lower or pid.lower() in lower
                for pid in forbidden_pids
            )
            if mentions_forbidden:
                logger.debug(f"[REASONING SANITIZE] Dropped: {sentence[:80]}")
            else:
                sanitized.append(sentence)
        return sanitized

    # ------------------------------------------------------------------

    def run_outcome_intelligence(self, query: str) -> Dict[str, Any]:
        logger.info(f"Running Outcome Intelligence for query: '{query}'")

        # STEP 1: Mission Detection
        md_req = MissionDetectionRequest(text=query)
        md_res = self.mission_detection.detect(md_req)

        mission_id = md_res.detected_mission
        params = md_res.parameters

        # Override mission detection based on query text keywords to ensure correct demo mapping
        text_lower = query.lower()
        if "month" in text_lower:
            mission_id = "monthly_grocery_refill"
        elif "week" in text_lower or "family of 4" in text_lower:
            mission_id = "weekly_grocery_shopping"
        elif "eating healthy" in text_lower or "start eating healthy" in text_lower or "start a healthy lifestyle" in text_lower:
            mission_id = "healthy_lifestyle_start"
        elif "lose weight" in text_lower or "diet" in text_lower:
            mission_id = "weight_loss_journey"
        elif "cooking session" in text_lower or "cooking" in text_lower or "biryani" in text_lower:
            if "biryani" in text_lower:
                mission_id = "chicken_biryani"
            else:
                mission_id = "weekend_cooking_session"

        # Build forbidden pid set ONCE for this mission (reused at every filter site).
        # This includes both trait-based and explicitly blacklisted product ids.
        forbidden_pids = self._build_forbidden_pid_set(mission_id)

        # STEP 2: Cart Generation
        cg_req = CartGenerationRequest(mission_id=mission_id, parameters=params, request_text=query)
        cg_res = self.cart_generation.generate_cart(cg_req)

        # Simulate a realistic user cart by starting only with CRITICAL mission items.
        # Dependencies and optional items are "forgotten" by the user.
        cart_products = [p.product_id for p in cg_res.required_products if p.priority == "CRITICAL"]

        # Calculate cost of just the base cart
        cart_cost = sum(p.estimated_cost for p in cg_res.required_products if p.priority == "CRITICAL")

        # STEP 3: Verification
        ver_req = VerificationRequest(mission_id=mission_id, cart_products=cart_products)
        ver_res = self.verification.verify(ver_req)

        # ---- UNIVERSAL ORCHESTRATOR INTENT FILTER (site 1) ----
        # Apply across ALL verification list fields before any downstream consumer sees them.
        if forbidden_pids:
            ver_res.missing_items        = self._filter_list(ver_res.missing_items,        forbidden_pids)
            ver_res.critical_missing     = self._filter_list(ver_res.critical_missing,     forbidden_pids)
            ver_res.important_missing    = self._filter_list(ver_res.important_missing,    forbidden_pids)
            ver_res.optional_missing     = self._filter_list(ver_res.optional_missing,     forbidden_pids)
            ver_res.recommended_products = self._filter_list(ver_res.recommended_products, forbidden_pids)
            if hasattr(ver_res, "required_items"):
                ver_res.required_items   = self._filter_list(ver_res.required_items,       forbidden_pids)

        # Prioritize recommended products (Phase 4 ordering)
        priority_recs = []
        for item in ver_res.critical_missing:
            if item not in priority_recs:
                priority_recs.append(item)
        for item in ver_res.important_missing:
            if item not in priority_recs:
                priority_recs.append(item)
        for item in ver_res.recommended_products:
            if item not in priority_recs:
                priority_recs.append(item)
        for item in ver_res.optional_missing:
            if item not in priority_recs:
                priority_recs.append(item)
        ver_res.recommended_products = priority_recs

        # STEP 4: Risk
        risk_req = RiskRequest(
            mission_id=mission_id,
            cart_products=cart_products,
            total_cost=cart_cost,
            budget=params.get("budget"),
            readiness_score=ver_res.readiness_score,
            critical_missing=ver_res.critical_missing,
            missing_items=ver_res.missing_items,
            guest_count=cg_res.estimated_serving_capacity
        )
        risk_res = self.risk.analyze(risk_req)

        # STEP 5: Regret Prevention
        reg_req = RegretPreventionRequest(mission_id=mission_id, cart_products=cart_products)
        reg_res = self.regret_prevention.evaluate(reg_req)

        # ---- UNIVERSAL ORCHESTRATOR INTENT FILTER (site 2) ----
        # Strip forbidden products from forgotten_items BEFORE they enter the Simulator.
        if forbidden_pids and hasattr(reg_res, "forgotten_items"):
            reg_res.forgotten_items = self._filter_list(reg_res.forgotten_items, forbidden_pids)

        # STEP 6: Simulation
        sim_req = SimulatorRequest(
            mission_id=mission_id,
            readiness_score=ver_res.readiness_score,
            risk_score=risk_res.risk_score,
            recommended_additions=ver_res.recommended_products,
            forgotten_items=reg_res.forgotten_items,
            cart_products=cart_products,
            missing_critical=ver_res.critical_missing,
            missing_important=ver_res.important_missing
        )
        sim_res = self.simulator.run_mission_simulation(sim_req)

        # ---- UNIVERSAL ORCHESTRATOR INTENT FILTER (site 3) ----
        # Simulator merges recommended_additions + forgotten_items internally.
        # Filter output to catch any re-introduced entries.
        if forbidden_pids and hasattr(sim_res, "recommended_additions"):
            sim_res.recommended_additions = self._filter_list(sim_res.recommended_additions, forbidden_pids)

        # STEP 7: Final Recommendation
        final_recommendation = {
            "status": "OPTIMIZED",
            "action": "Proceed to Checkout" if sim_res.optimized_success > 80 else "Review Cart",
            "message": (
                f"Identified {len(sim_res.recommended_additions)} optimizations and "
                f"{len(reg_res.forgotten_items)} forgotten items to improve success probability "
                f"from {sim_res.current_success}% to {sim_res.optimized_success}%."
            )
        }

        # STEP 8: Construct Reasoning List
        reasoning = []

        # Mission Detection Reasoning
        if md_res.matched_keywords:
            kws = ", ".join(md_res.matched_keywords[:4])
            reasoning.append(f"Mission '{mission_id}' detected because the query matched relevant keywords: {kws}.")
        else:
            reasoning.append(
                f"Mission '{mission_id}' detected based on semantic similarity search "
                f"(confidence: {md_res.confidence*100:.1f}%)."
            )

        # Cart Generation Reasoning
        # Only emit reasoning for CRITICAL products that are NOT in the forbidden/blacklisted set.
        for p in cg_res.required_products:
            if p.priority == "CRITICAL" and p.product_id not in forbidden_pids:
                title = p.title
                title_lower = title.lower()
                if "rice" in title_lower:
                    reason = f"'{title}' selected because mission requires staple grains"
                elif "oil" in title_lower or "ghee" in title_lower:
                    reason = f"'{title}' selected because it is a critical cooking medium/ingredient"
                elif "atta" in title_lower or "flour" in title_lower:
                    reason = f"'{title}' selected because it is a staple flour/atta"
                elif "milk" in title_lower or "paneer" in title_lower or "curd" in title_lower or "butter" in title_lower or "cheese" in title_lower:
                    reason = f"'{title}' selected because it is a key dairy/breakfast component"
                elif "masala" in title_lower or "spice" in title_lower or "powder" in title_lower:
                    reason = f"'{title}' selected because it is a key flavoring/masala ingredient"
                elif "cake" in title_lower or "candle" in title_lower or "balloon" in title_lower:
                    reason = f"'{title}' selected because it is a required celebration asset"
                elif "tea" in title_lower or "coffee" in title_lower or "drink" in title_lower:
                    reason = f"'{title}' selected because it is a required beverage/energizer"
                else:
                    reason = f"'{title}' selected because it is a critical requirement for {mission_id.replace('_', ' ')}"
                reasoning.append(reason)

        # Verification Reasoning
        # Use already-filtered lists so forbidden product names never appear in user-facing text.
        clean_critical_missing  = [c for c in ver_res.critical_missing  if c not in forbidden_pids]
        clean_important_missing = [i for i in ver_res.important_missing  if i not in forbidden_pids]

        if ver_res.readiness_score == 100:
            reasoning.append("Readiness score is 100% because all critical and important mission items are present in the cart.")
        else:
            reasoning.append(f"Readiness score is {ver_res.readiness_score}% because some critical and important requirements are missing.")
            if clean_critical_missing:
                missing_titles = [c.replace('_', ' ').title() for c in clean_critical_missing]
                reasoning.append(f"Readiness reduced due to missing critical items: {', '.join(missing_titles[:3])}")
            if clean_important_missing:
                missing_titles = [i.replace('_', ' ').title() for i in clean_important_missing]
                reasoning.append(f"Readiness affected by missing important items: {', '.join(missing_titles[:3])}")

        # Risk Reasoning
        reasoning.append(f"Risk level assessed as {risk_res.risk_level} (score: {risk_res.risk_score}).")
        for r in risk_res.risks[:3]:
            reasoning.append(f"Risk factor: {r.reason}")

        # Simulation Reasoning
        if sim_res.improvement > 0:
            reasoning.append(
                f"Projected success probability can be improved from {sim_res.current_success}% "
                f"to {sim_res.optimized_success}% (+{sim_res.improvement}%) by adding recommended optimizations."
            )
        else:
            reasoning.append("No projected improvement since success probability is already optimized.")

        # ---- UNIVERSAL ORCHESTRATOR INTENT FILTER (site 4) ----
        # Final safety pass: strip any reasoning sentence that still contains a forbidden
        # product name that arrived via risk engine free-text or other sources.
        reasoning = self._sanitize_reasoning(reasoning, forbidden_pids)

        return {
            "mission": {
                "detected_mission": mission_id,
                "parameters": params,
                "confidence": md_res.confidence
            },
            "cart": {
                "estimated_total_cost": cg_res.estimated_total_cost,
                "estimated_serving_capacity": cg_res.estimated_serving_capacity,
                "items_count": len(cg_res.required_products) + len(cg_res.optional_products),
                "mission_coherence_score": cg_res.mission_coherence_score,
                "products": [
                    {
                        "product_id": p.product_id,
                        "title": p.title,
                        "quantity": p.quantity,
                        "estimated_cost": p.estimated_cost,
                        "reason": p.reason
                    }
                    for p in (cg_res.required_products + cg_res.optional_products)
                ]
            },
            "verification": ver_res.dict(),
            "risk": risk_res.dict(),
            "regret_prevention": reg_res.dict(),
            "simulation": sim_res.dict(),
            "final_recommendation": final_recommendation,
            "reasoning": reasoning,
            "mission_coherence_score": cg_res.mission_coherence_score
        }
