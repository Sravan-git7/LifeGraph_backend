"""
Human Planner Loop

The intelligence layer inside CartGenerationService.
Generates plans, resolves capabilities, simulates mission success,
and performs up to 3 repair iterations if the simulation fails.

Priority 2: Every selected product has capability_fulfilled + evidence logged.
Priority 4: Repair loop records actual execution trace per iteration.
"""

from typing import Dict, Any, List

from intelligence.human_intelligence.audience_inference import infer_audience
from intelligence.human_intelligence.goal_engine import get_mission_goals, get_hard_constraints
from intelligence.human_intelligence.audience_engine import adapt_capabilities_for_audience
from intelligence.human_intelligence.recovery_engine import recover_capabilities
from intelligence.human_intelligence.simulation_engine import simulate_mission_outcome
from intelligence.human_intelligence.root_cause_engine import analyze_root_cause
from intelligence.human_intelligence.explanation_engine_v2 import generate_explanation_v2
from intelligence.human_intelligence.memory_layer_v2 import retrieve_successful_plan, store_mission_plan
from intelligence.human_intelligence.serving_capacity import calculate_quantity
from intelligence.human_intelligence.sanity_validator import validate_cart_sanity, get_missing_mandatory_capabilities

from engines.domains.cart_generation.schemas import CartProduct

DEBUG_TRACE = True


def _safe_print(*args, **kwargs):
    """Print with unicode safety for Windows cp1252 consoles."""
    import sys
    try:
        print(*args, **kwargs)
    except UnicodeEncodeError:
        safe_args = []
        for a in args:
            s = str(a)
            safe_args.append(s.encode(sys.stdout.encoding or 'utf-8', errors='replace').decode(sys.stdout.encoding or 'utf-8', errors='replace'))
        print(*safe_args, **kwargs)


class HumanPlanner:
    def __init__(self, all_products_full: dict):
        self.all_products_full = all_products_full

    def generate_plan(
        self,
        mission_id: str,
        guest_count: int,
        request_text: str,
        request_params: dict
    ) -> Dict[str, Any]:
        """
        Executes the Human Planner Loop with full repair trace and capability evidence.
        """

        audience = infer_audience(mission_id, request_text, request_params)
        audience_hash = "_".join(sorted(audience))

        # 1b. Determine planning mode
        planning_mode = request_params.get("planning_mode") or request_params.get("budget_mode") or request_params.get("mode") or "standard"
        planning_mode = planning_mode.lower()
        if planning_mode not in ["budget", "standard", "premium"]:
            planning_mode = "standard"
            
        # Also check request text for clues
        if "planning_mode" not in request_params and "budget_mode" not in request_params and "mode" not in request_params:
            req_lower = request_text.lower()
            if any(k in req_lower for k in ["budget", "cheap", "affordable", "low cost", "economical"]):
                planning_mode = "budget"
            elif any(k in req_lower for k in ["premium", "luxury", "expensive", "high end", "organic", "pure"]):
                planning_mode = "premium"

        # Check if debug trace is requested/needed for this query
        is_debug_query = (
            "lose 10kg" in request_text.lower() or 
            request_params.get("debug_trace") or 
            request_params.get("debug")
        )

        # 1. Check Memory V2 (HIT path) - include planning_mode in cache key
        audience_hash_with_mode = f"{audience_hash}_{planning_mode}"
        cached_plan = None if is_debug_query else retrieve_successful_plan(mission_id, audience_hash_with_mode)
        if cached_plan:
            cached_plan["_memory_source"] = "CACHE_HIT"
            return cached_plan

        # 2. Get Capabilities
        mission_goals = get_mission_goals(mission_id)
        base_capabilities = mission_goals.get("capabilities", {"critical": [], "important": [], "optional": []})
        adapted_capabilities = adapt_capabilities_for_audience(mission_id, base_capabilities, audience)

        target_capabilities = adapted_capabilities["critical"] + adapted_capabilities["important"] + adapted_capabilities["optional"]
        target_capabilities = list(dict.fromkeys(target_capabilities))  # deduplicate

        # Repair Loop state
        max_iterations = 3
        current_iteration = 0
        final_status = "FAILED"
        repair_attempts = []
        iteration_traces = []  # Full per-iteration execution traces for Priority 4
        best_plan: Dict[str, Any] = {}
        used_product_ids: set = set()

        while current_iteration < max_iterations:
            current_iteration += 1
            iter_trace = {
                "iteration": current_iteration,
                "target_capabilities": list(target_capabilities),
                "resolved": [],
                "recovered": [],
                "unrecoverable": [],
                "simulation_status": None,
                "failure_reason": None,
                "repair_actions": []
            }

            # Resolve & Recover
            resolution_result = recover_capabilities(mission_id, target_capabilities, self.all_products_full, audience, planning_mode)
            resolved = resolution_result["resolved_capabilities"]
            recovered = resolution_result["recovered_capabilities"]
            unrecoverable = resolution_result["unrecoverable_capabilities"]

            iter_trace["resolved"] = list(resolved.keys())
            iter_trace["recovered"] = list(recovered.keys())
            iter_trace["unrecoverable"] = list(unrecoverable)

            # Build Cart Products list for simulation & final output
            cart_products = []
            required_products = []
            optional_products = []
            total_cost = 0.0

            # Priority 2: Capability coverage evidence per product
            capability_evidence = []

            all_successful_caps = {**resolved, **recovered}

            # Generate the structured human plan
            from intelligence.human_intelligence.plan_engine import generate_human_plan
            plan_structure = generate_human_plan(mission_id, target_capabilities)

            # Deduplication: track which products and classes are already in the cart.
            used_product_ids.clear()
            used_classes: set = set()

            # Capability item limits configuration mapping
            CAPABILITY_ITEM_LIMITS = {
                "protein_source":        {"min_items": 2, "max_items": 4},
                "fiber_source":          {"min_items": 2, "max_items": 3},
                "healthy_snack":         {"min_items": 2, "max_items": 3},
                "party_snack":           {"min_items": 2, "max_items": 4},
                "savory_snack":          {"min_items": 2, "max_items": 3},
                "sweet_snack":           {"min_items": 2, "max_items": 3},
                "party_beverage":        {"min_items": 2, "max_items": 4},
                "portable_snack":        {"min_items": 2, "max_items": 3},
                "ready_to_eat_food":     {"min_items": 2, "max_items": 3},
                "bulk_staple":           {"min_items": 2, "max_items": 4},
                "grain_or_flour":        {"min_items": 2, "max_items": 3},
                "cooking_ingredient":    {"min_items": 2, "max_items": 4},
            }

            # Map capability name to nice short name for plan explanation
            CAP_SHORT_NAMES = {
                "protein_source": "protein",
                "fiber_source": "fiber",
                "low_calorie_food": "calorie control",
                "lean_protein": "protein",
                "healthy_snack": "healthy snack",
                "healthy_fat": "healthy fat",
                "green_tea": "green tea",
                "oats": "breakfast oats",
                "fresh_produce": "fresh produce",
                "protein_bar": "protein bar",
                "nuts_and_seeds": "nuts and seeds",
                "hydration": "hydration",
                "cake": "birthday cake",
                "dessert": "dessert",
                "party_snack": "party snack",
                "party_beverage": "party beverage",
                "savory_snack": "savory snack",
                "sweet_snack": "sweet snack",
                "decoration": "decoration",
                "candle": "candles",
                "disposable_tableware": "tableware",
                "portable_snack": "portable snack",
                "ready_to_eat_food": "ready-to-eat food",
                "portable_food": "portable food",
                "wet_wipes": "hygiene wipes",
                "sanitizer": "sanitizer",
                "bulk_staple": "staples",
                "cooking_oil": "cooking oil",
                "grain_or_flour": "grains/flour",
                "cleaning_supply": "cleaning supply",
                "personal_care_product": "personal care",
                "spice": "spice",
                "condiment": "condiment",
                "chicken": "chicken",
                "basmati_rice": "basmati rice",
                "biryani_masala": "biryani masala",
                "ghee": "ghee",
                "onion": "onion",
                "tomato": "tomato",
                "ginger_garlic_paste": "ginger-garlic paste",
                "yogurt": "yogurt",
                "mint": "mint",
                "coriander": "coriander",
                "saffron": "saffron",
                "cashew": "cashews",
                "raisin": "raisins",
            }

            # Build human plan explanation lines
            explanation_lines = []
            explanation_lines.append("Plan:")
            for s_idx, stage in enumerate(plan_structure["plan"], 1):
                stage_desc = stage.get("description", "")
                stage_name_str = stage["stage"].replace("_", " ").title()
                explanation_lines.append(f"{s_idx}. {stage_name_str}: {stage_desc}")
            explanation_lines.append("\nProducts:")

            # Process products resolved from the plan structure
            for stage in plan_structure["plan"]:
                stage_name = stage["stage"]
                stage_name_friendly = stage_name.replace("_", " ").title()

                for cap in stage["objectives"]:
                    if cap not in all_successful_caps:
                        continue

                    res = all_successful_caps[cap]

                    # Determine item limits for capability bundle resolution
                    if cap in CAPABILITY_ITEM_LIMITS:
                        min_items = CAPABILITY_ITEM_LIMITS[cap]["min_items"]
                        max_items = CAPABILITY_ITEM_LIMITS[cap]["max_items"]
                    else:
                        min_items = 1
                        max_items = 1

                    # Gather candidates
                    choices = []
                    if res.get("primary_candidate"):
                        choices.append(res["primary_candidate"])
                    if res.get("alternative_candidates"):
                        choices.extend(res["alternative_candidates"])

                    # Apply duplicate penalty if product has already been selected for another capability
                    for choice in choices:
                        pid = choice["product_id"]
                        if pid in used_product_ids:
                            # Apply strong duplicate penalty: score *= 0.5
                            choice["preference_score"] = choice.get("preference_score", 0) * 0.5

                    # Re-sort choices based on penalized preference scores
                    choices.sort(key=lambda x: x.get("preference_score", 0), reverse=True)

                    selected_for_cap = []

                    # Pass 1: Select products keeping same-product AND same-class diversity
                    for choice in choices:
                        pid = choice["product_id"]
                        pclass = choice.get("knowledge", {}).get("product_class", "")
                        if pid not in used_product_ids:
                            if not pclass or pclass not in used_classes:
                                selected_for_cap.append(choice)
                                used_product_ids.add(pid)
                                if pclass:
                                    used_classes.add(pclass)
                                if len(selected_for_cap) >= max_items:
                                    break

                    # Pass 2: Fallback to same-product diversity only if we haven't selected at least min_items
                    if len(selected_for_cap) < min_items:
                        for choice in choices:
                            pid = choice["product_id"]
                            pclass = choice.get("knowledge", {}).get("product_class", "")
                            if pid not in used_product_ids:
                                selected_for_cap.append(choice)
                                used_product_ids.add(pid)
                                if pclass:
                                    used_classes.add(pclass)
                                if len(selected_for_cap) >= min_items:
                                    break

                    # Pass 3: If we still haven't met min_items, allow duplicate products (since they are penalized and re-sorted)
                    if len(selected_for_cap) < min_items:
                        for choice in choices:
                            pid = choice["product_id"]
                            pclass = choice.get("knowledge", {}).get("product_class", "")
                            selected_for_cap.append(choice)
                            used_product_ids.add(pid)
                            if pclass:
                                used_classes.add(pclass)
                            if len(selected_for_cap) >= min_items:
                                break

                    # If we still have nothing, skip
                    if not selected_for_cap:
                        continue

                    # Process selected candidates for this capability
                    for cand in selected_for_cap:
                        pid = cand["product_id"]
                        pclass = cand.get("knowledge", {}).get("product_class", "")

                        qty = calculate_quantity(pid, cand["title"], cand.get("knowledge", {}), guest_count, mission_id)
                        price = float(cand["prod_info"].get("price", 0.0))
                        cost = qty * price
                        total_cost += cost

                        goal = "General Requirement"
                        if mission_goals.get("goals"):
                            goal = mission_goals["goals"][0]

                        # We pass cand and the rest of choices as alternatives for explanation
                        other_choices = [c for c in choices if c["product_id"] != pid]
                        explanation = generate_explanation_v2(
                            mission_id, cap, goal, cand, other_choices
                        )

                        # Evidence record for Priority 2
                        from intelligence.human_intelligence.human_relevance import CAPABILITY_ALLOWED_TRAITS
                        knowledge = cand["knowledge"]
                        all_tags = set(knowledge.get("human_categories", [])) | set(knowledge.get("traits", []))
                        allowed_tags = CAPABILITY_ALLOWED_TRAITS.get(cap, [])
                        matched_evidence = next((t for t in allowed_tags if t in all_tags), "indirect_match")

                        evidence_entry = {
                            "selected_product": cand["title"],
                            "capability_fulfilled": cap,
                            "evidence": f"trait={matched_evidence}",
                            "score": res.get("preference_score", cand.get("preference_score", 0))
                        }
                        capability_evidence.append(evidence_entry)

                        # Format explanation as string for orchestrator compatibility
                        alts = explanation.get("alternatives_considered", [])
                        alts_str = " / ".join(alts[:2]) if alts else "None"
                        reason_str = (
                            f"Capability: {explanation['capability_fulfilled']} | "
                            f"Goal: {explanation['goal_supported']} | "
                            f"Why Selected: {explanation['why_selected']} | "
                            f"Evidence: trait={matched_evidence} | "
                            f"Alternatives: {alts_str} | "
                            f"Reason Preferred: {explanation['reason_preferred']}"
                        )

                        cp = CartProduct(
                            product_id=pid,
                            title=cand["title"],
                            quantity=qty,
                            priority="CRITICAL" if cap in adapted_capabilities["critical"] else (
                                "IMPORTANT" if cap in adapted_capabilities["important"] else "OPTIONAL"
                            ),
                            estimated_cost=cost,
                            reason=reason_str
                        )

                        if cp.priority in ["CRITICAL", "IMPORTANT"]:
                            required_products.append(cp)
                        else:
                            optional_products.append(cp)

                        # Full internal representation for simulation
                        cart_products.append({
                            "product_id": pid,
                            "title": cand["title"],
                            "knowledge": cand["knowledge"],
                            "priority": cp.priority
                        })

                        # Plan-focused explanation line
                        short_name = CAP_SHORT_NAMES.get(cap, cap.replace("_", " "))
                        explanation_lines.append(f"* {cand['title']} selected for {stage_name_friendly} {short_name}")

            # ── Hard Constraint Enforcement ────────────────────────────────────
            hard_constraints = get_hard_constraints(mission_id)
            must_have_caps   = hard_constraints.get("must_have", [])
            must_not_tags    = set(hard_constraints.get("must_not_have_tags", []))

            # Check must_have: critical capabilities that MUST be in cart
            resolved_caps_set = set(all_successful_caps.keys())
            hard_missing = [cap for cap in must_have_caps if cap not in resolved_caps_set]

            # Check must_not_have_tags: scan every selected product
            hard_violations = []
            for cp_dict in cart_products:
                cp_tags = set(cp_dict.get("knowledge", {}).get("human_categories", []))
                cp_tags |= set(cp_dict.get("knowledge", {}).get("traits", []))
                violated = must_not_tags & cp_tags
                if violated:
                    hard_violations.append(f"{cp_dict['title'][:40]}: {violated}")

            # Enforce Hard Common-Sense Rules
            from intelligence.human_intelligence.human_common_sense import verify_cart_common_sense
            passed_common_sense, common_sense_errors = verify_cart_common_sense(mission_id, cart_products)
            if not passed_common_sense:
                hard_violations.extend(common_sense_errors)

            # ── Build Capability Audit ─────────────────────────────────────────
            capability_audit = []
            for cap, res in all_successful_caps.items():
                primary = res.get("primary_candidate")
                alts    = res.get("alternative_candidates", [])
                rejected = res.get("rejected_candidates", [])
                audit_entry = {
                    "capability":       cap,
                    "selected_product": primary["title"][:60] if primary else "NONE",
                    "selected_score":   primary.get("preference_score", 0) if primary else 0,
                    "selected_reason":  primary.get("preference_reason", "")[:80] if primary else "",
                    "top_alternatives": [
                        {"title": a["title"][:50],
                         "score": a.get("preference_score", 0)}
                        for a in alts[:4]
                    ],
                    "top_rejected": [
                        {"title":  r["title"][:50],
                         "reason": r["rejection_reason"][:80]}
                        for r in rejected[:5]
                    ],
                }
                capability_audit.append(audit_entry)

            # ── Sanity check BEFORE simulation ────────────────────────────────
            resolved_caps_set = set(all_successful_caps.keys())
            missing_mandatory = get_missing_mandatory_capabilities(mission_id, resolved_caps_set)
            sanity_ok, sanity_reason = validate_cart_sanity(mission_id, all_successful_caps)

            # Simulate Outcome
            sim_result = simulate_mission_outcome(mission_id, resolved, recovered, cart_products)

            iter_trace["simulation_status"] = sim_result["status"]

            # Calculate coverage metrics
            critical_total = len(adapted_capabilities["critical"])
            important_total = len(adapted_capabilities["important"])
            optional_total = len(adapted_capabilities["optional"])
            resolved_set = set(all_successful_caps.keys())

            critical_resolved = sum(1 for c in adapted_capabilities["critical"] if c in resolved_set)
            important_resolved = sum(1 for c in adapted_capabilities["important"] if c in resolved_set)
            optional_resolved = sum(1 for c in adapted_capabilities["optional"] if c in resolved_set)

            coverage_metrics = {
                "critical_resolved": critical_resolved,
                "critical_total": critical_total,
                "critical_pct": (critical_resolved / critical_total * 100) if critical_total > 0 else 100.0,
                "important_resolved": important_resolved,
                "important_total": important_total,
                "important_pct": (important_resolved / important_total * 100) if important_total > 0 else 100.0,
                "optional_resolved": optional_resolved,
                "optional_total": optional_total,
                "optional_pct": (optional_resolved / optional_total * 100) if optional_total > 0 else 100.0,
                "total_resolved": len(resolved_set),
                "total_capabilities": len(target_capabilities),
                "total_pct": (len(resolved_set) / len(target_capabilities) * 100) if len(target_capabilities) > 0 else 100.0
            }

            # Package current plan
            current_plan = {
                "mission_id":             mission_id,
                "required_products":      required_products,
                "optional_products":      optional_products,
                "estimated_total_cost":   total_cost,
                "resolved_capabilities":  list(resolved.keys()),
                "recovered_capabilities": list(recovered.keys()),
                "unrecoverable_capabilities": unrecoverable,
                "simulation_status":      sim_result["status"],
                "simulation_trace":       sim_result["simulation_trace"],
                "repair_attempts":        list(repair_attempts),
                "iteration_traces":       list(iteration_traces),
                "capability_evidence":    capability_evidence,
                "capability_audit":       capability_audit,
                "missing_mandatory":      missing_mandatory,
                "hard_missing":           hard_missing,
                "hard_violations":        hard_violations,
                "sanity_check":           {"passed": sanity_ok, "reason": sanity_reason},
                "failure_reasons":        [],
                "coverage_metrics":       coverage_metrics,
                "planning_mode":          planning_mode,
                "human_explanation":      "\n".join(explanation_lines),
            }

            best_plan = current_plan

            # SUCCESS: sanity passes AND simulation passes AND no hard violations
            if sim_result["status"] == "SUCCESS" and sanity_ok and not hard_missing and not hard_violations:
                final_status = "SUCCESS"
                iter_trace["simulation_status"] = "SUCCESS"
                iteration_traces.append(iter_trace)
                break
            else:
                # Root Cause Diagnosis & Repair
                diagnosis = analyze_root_cause(mission_id, sim_result)
                failure_detail = diagnosis["failure_reason"]

                # Also capture sanity failure in the reason
                if not sanity_ok:
                    failure_detail = f"{failure_detail} | Sanity: {sanity_reason}"

                current_plan["failure_reasons"].append(failure_detail)
                iter_trace["failure_reason"] = failure_detail
                iter_trace["repair_actions"] = diagnosis["repair_actions"]

                repair_desc = (
                    f"Iter {current_iteration}: "
                    f"Failed — {failure_detail}. "
                    f"Actions: {', '.join(diagnosis['repair_actions'])}"
                )
                repair_attempts.append(repair_desc)
                iteration_traces.append(iter_trace)

                # Apply repairs — add missing caps to resolution queue
                if diagnosis["failure_capabilities"]:
                    for fc in diagnosis["failure_capabilities"]:
                        if fc not in target_capabilities:
                            target_capabilities.append(fc)

                if current_iteration == max_iterations:
                    # Exhausted all repair attempts
                    final_status = "PARTIAL" if (sanity_ok and sim_result["status"] != "SUCCESS") else sim_result["status"]
                    break

        # Store result in memory (with trace for debugging)
        best_plan["final_status"] = final_status
        best_plan["iteration_traces"] = iteration_traces
        store_mission_plan(mission_id, audience_hash_with_mode, final_status, best_plan)

        if DEBUG_TRACE or is_debug_query:
            from intelligence.human_intelligence.contradiction_engine import detect_contradiction
            from intelligence.human_intelligence.human_relevance import evaluate_human_preference
            from intelligence.human_intelligence.product_knowledge import infer_product_knowledge

            _safe_print("\nMISSION")
            _safe_print(f"Query: \"{request_text}\"")
            _safe_print(f"Mission ID: {mission_id}")

            _safe_print("\nGOALS")
            for goal in mission_goals.get("goals", []):
                _safe_print(goal)

            _safe_print("\nCAPABILITIES")
            _safe_print("Critical:")
            for c in adapted_capabilities.get("critical", []):
                _safe_print(f"- {c}")
            _safe_print("Important:")
            for c in adapted_capabilities.get("important", []):
                _safe_print(f"- {c}")
            _safe_print("Optional:")
            for c in adapted_capabilities.get("optional", []):
                _safe_print(f"- {c}")

            # For every capability print candidate, contradiction, and relevance trace
            for cap in target_capabilities:
                _safe_print(f"\nCAPABILITY: {cap}")
                
                # Evaluate all candidates in the catalog for this capability
                candidates_all = []
                
                for pid, prod_info in self.all_products_full.items():
                    title = prod_info.get("title", "")
                    knowledge = infer_product_knowledge(pid, title)
                    price = float(prod_info.get("price", 0.0))
                    
                    is_con, con_reason = detect_contradiction(mission_id, cap, knowledge)
                    pref = evaluate_human_preference(mission_id, cap, knowledge, audience, price, planning_mode)
                    score = pref["preference_score"]
                    reason = pref["preference_reason"]
                    
                    is_dup = pid in used_product_ids
                    effective_score = score
                    if is_dup and score > 0:
                        effective_score = score * 0.5
                        
                    candidates_all.append({
                        "product_id": pid,
                        "title": title,
                        "is_con": is_con,
                        "con_reason": con_reason,
                        "score": score,
                        "effective_score": effective_score,
                        "reason": reason,
                        "is_dup": is_dup
                    })
                    
                # Sort candidates: not contradicted first, then by effective score desc
                def sort_key(x):
                    if x["is_con"]:
                        return (0, 0, x["title"])
                    return (1, x["effective_score"], x["title"])
                candidates_all.sort(key=sort_key, reverse=True)
                
                _safe_print("TOP 10 CANDIDATES")
                for idx, c_info in enumerate(candidates_all[:10], 1):
                    status_str = "rejected" if (c_info["is_con"] or c_info["score"] == 0) else "accepted"
                    reason_val = c_info["con_reason"] if c_info["is_con"] else c_info["reason"]
                    _safe_print(f"{(idx)}: {c_info['title']} ({c_info['product_id']})")
                    _safe_print(f"   score={c_info['effective_score']}")
                    if c_info['is_dup'] and c_info['score'] > 0:
                        _safe_print(f"   duplicate_penalty_applied=True (original_score={c_info['score']})")
                    _safe_print(f"   status={status_str}")
                    if c_info['is_con'] or c_info['score'] == 0:
                        _safe_print(f"   reason={reason_val}")
                
                _safe_print("CONTRADICTION RESULT")
                con_items = [c for c in candidates_all if c["is_con"]]
                if con_items:
                    for c_info in con_items[:10]:
                        _safe_print(f"- {c_info['title']} ({c_info['product_id']}): rejected | reason={c_info['con_reason']}")
                else:
                    _safe_print("None")
                    
                _safe_print("RELEVANCE SCORE")
                rel_items = [c for c in candidates_all if not c["is_con"] and c["score"] > 0]
                if rel_items:
                    for c_info in rel_items[:10]:
                        _safe_print(f"- {c_info['title']} ({c_info['product_id']}): score={c_info['effective_score']} | reason={c_info['reason']}")
                else:
                    _safe_print("None")
                    
                _safe_print("FINAL WINNER")
                winners = []
                for p in best_plan.get("required_products", []) + best_plan.get("optional_products", []):
                    for ev in best_plan.get("capability_evidence", []):
                        if ev["capability_fulfilled"] == cap and ev["selected_product"] == p.title:
                            winners.append(p)
                            break
                if winners:
                    for w in winners:
                        _safe_print(f"- {w.title} ({w.product_id}) | Qty: {w.quantity} | Cost: Rs{w.estimated_cost:.2f} | {w.reason}")
                else:
                    _safe_print("None")

        return best_plan

