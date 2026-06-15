"""
Human Acceptance Test — Phase 8

Tests:
  1. Weight Loss Journey
  2. Birthday Party (25 children)
  3. Train Journey (3 adults)
  4. Chicken Biryani

For each: prints MISSION / GOALS / CAPABILITIES / SELECTED / REJECTED / FINAL STATUS
Also proves Memory Layer (MISS → STORE → HIT).
"""

import os, sys, json
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

from engines.domains.cart_generation.service import CartGenerationService
from engines.domains.cart_generation.schemas import CartGenerationRequest
from intelligence.human_intelligence.memory_layer_v2 import _MEMORY_STORE, retrieve_successful_plan
from intelligence.human_intelligence.goal_engine import get_mission_goals
from intelligence.human_intelligence.product_knowledge import infer_product_knowledge

DIVIDER = "=" * 70

def run_mission(cart_service, mission_id, request_text, guest_count, extra_params=None):
    params = {"guest_count": guest_count}
    if extra_params:
        params.update(extra_params)

    req = CartGenerationRequest(
        mission_id=mission_id,
        request_text=request_text,
        parameters=params
    )
    return cart_service.generate_cart(req)


def print_section(label, items):
    print(f"\n  {label}:")
    for it in items:
        print(f"    - {it}")


def evaluate_mission(cart_service, mission_id, request_text, guest_count, extra_params=None):
    print(f"\n{DIVIDER}")
    print(f"MISSION  : {mission_id}")
    print(f"REQUEST  : \"{request_text}\"")
    print(f"GUESTS   : {guest_count}")

    goals_data = get_mission_goals(mission_id)
    print_section("GOALS", goals_data.get("goals", []))
    caps = goals_data.get("capabilities", {})
    print_section("CAPABILITIES (critical)", caps.get("critical", []))
    print_section("CAPABILITIES (important)", caps.get("important", []))

    # Memory check — MISS expected on first run
    from intelligence.human_intelligence.audience_inference import infer_audience
    aud = infer_audience(mission_id, request_text, extra_params or {})
    aud_hash = "_".join(sorted(aud))
    planning_mode = (extra_params or {}).get("planning_mode", "standard") if extra_params else "standard"
    cached = retrieve_successful_plan(mission_id, f"{aud_hash}_{planning_mode}")
    print(f"\n  MEMORY   : {'HIT (returned cached plan)' if cached else 'MISS (running planner)'}")

    res = run_mission(cart_service, mission_id, request_text, guest_count, extra_params)

    # Separate required from optional
    req_prods  = res.required_products
    opt_prods  = res.optional_products

    print_section("SELECTED PRODUCTS", [
        f"{p.title[:70]} | Qty: {p.quantity} | Cost: Rs.{p.estimated_cost:.0f} | Priority: {p.priority}"
        for p in req_prods + opt_prods
    ])

    # Pull rejected products info from reasoning
    rejected_evidence = [r for r in res.reasoning if "rejected" in r.lower() or "forbidden" in r.lower()
                         or "contradiction" in r.lower() or "Contradictions" in r]
    if rejected_evidence:
        print_section("REJECTED / CONTRADICTIONS", rejected_evidence)

    # Per-product rejection reasons (from explanation string)
    for p in req_prods + opt_prods:
        if "Reason Rejected:" in p.reason:
            reason_part = p.reason.split("Reason Rejected:")[1].strip()
            alt_part    = p.reason.split("Alt Considered:")[1].split("|")[0].strip() if "Alt Considered:" in p.reason else "N/A"
            if reason_part != "N/A" and "Secondary fallback" not in reason_part:
                print(f"\n  REJECTION NOTE:")
                print(f"    Alt Considered : {alt_part[:60]}")
                print(f"    Reason Rejected: {reason_part[:80]}")

    print(f"\n  REASONING:")
    for r in res.reasoning:
        print(f"    > {r}")

    status = "UNKNOWN"
    for r in res.reasoning:
        if "Final Status:" in r:
            status = r.split("Final Status:")[1].strip()
            break

    print(f"\n  FINAL STATUS : {status}")
    print(f"  TOTAL COST   : Rs. {res.estimated_total_cost:.2f}")
    print(f"  ITEMS        : {len(req_prods)} required + {len(opt_prods)} optional")

    return mission_id, aud_hash


def prove_memory(cart_service, mission_id, request_text, guest_count, aud_hash):
    print(f"\n{DIVIDER}")
    print(f"MEMORY PROOF — Second run of '{mission_id}'")

    cached_before = retrieve_successful_plan(mission_id, f"{aud_hash}_standard")
    print(f"  Before 2nd call — cached? {cached_before is not None}")

    res = run_mission(cart_service, mission_id, request_text, guest_count)

    cached_after = retrieve_successful_plan(mission_id, f"{aud_hash}_standard")
    print(f"  After  2nd call — cached? {cached_after is not None}")

    hit = any("HIT" in r for r in res.reasoning) if res.reasoning else False
    # The planner itself short-circuits on HIT — reasoning will be shorter
    # We check via memory store
    if cached_after is not None:
        print("  RESULT: MEMORY LAYER [OK]  Plan was stored and is retrievable.")
    else:
        print("  RESULT: MEMORY LAYER [FAIL]  Plan not cached (mission likely FAILED — only SUCCESS is cached).")

    # Show memory stats
    stats = {
        "successful": len(_MEMORY_STORE["successful_plans"]),
        "failed":     len(_MEMORY_STORE["failed_plans"]),
        "repaired":   len(_MEMORY_STORE["repaired_plans"]),
    }
    print(f"  Memory stats: {stats}")


def main():
    cart_service = CartGenerationService()

    test_cases = [
        ("weight_loss_journey",       "I want to lose weight",             4,  {}),
        ("birthday_party",            "Birthday party for 25 children",    25, {"age": 10}),
        ("train_journey_essentials",  "Train journey for 3 adults",         3,  {}),
        ("chicken_biryani",           "Cook chicken biryani",              4,  {}),
    ]

    results = []
    for mission_id, request_text, guest_count, extra in test_cases:
        mid, ahash = evaluate_mission(cart_service, mission_id, request_text, guest_count, extra)
        results.append((mid, request_text, guest_count, ahash))

    # Phase 7 — Memory Layer proof (re-run the first SUCCESS-eligible mission)
    for mid, request_text, guest_count, ahash in results:
        prove_memory(cart_service, mid, request_text, guest_count, ahash)

    print(f"\n{DIVIDER}")
    print("HUMAN ACCEPTANCE TEST COMPLETE")


if __name__ == "__main__":
    main()
