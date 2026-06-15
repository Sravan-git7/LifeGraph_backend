"""
Mission Memory V2

Stores and retrieves full mission plans (capabilities, products, explanations, repairs).
Persists to a JSON file so memory survives server restarts.
"""

import os
import json
import time
import logging
from typing import Dict, Any, Optional

logger = logging.getLogger(__name__)

# File-backed store for persistence across restarts
_MEMORY_FILE = os.path.join(os.path.dirname(__file__), "memory_store.json")

_MEMORY_STORE: Dict[str, Any] = {
    "successful_plans": {},
    "failed_plans": {},
    "repaired_plans": {},
    "access_log": []      # records HIT / MISS events with timestamps
}


def rebuild_empty_store():
    """Rebuilds memory store with a clean empty dict and saves it to disk."""
    global _MEMORY_STORE
    logger.warning("Rebuilding empty memory store due to corruption.")
    _MEMORY_STORE = {
        "successful_plans": {},
        "failed_plans": {},
        "repaired_plans": {},
        "access_log": []
    }
    _save_to_disk()


def _load_from_disk():
    """Load the memory store from disk on first import."""
    global _MEMORY_STORE
    if os.path.exists(_MEMORY_FILE):
        try:
            with open(_MEMORY_FILE, "r", encoding="utf-8") as f:
                loaded = json.load(f)
                # Merge — don't overwrite if already in memory
                for section in ("successful_plans", "failed_plans", "repaired_plans"):
                    if section not in _MEMORY_STORE:
                        _MEMORY_STORE[section] = {}
                    _MEMORY_STORE[section].update(loaded.get(section, {}))
                _MEMORY_STORE["access_log"] = loaded.get("access_log", [])
        except json.JSONDecodeError as jde:
            logger.warning(f"JSON decode error loading memory store: {jde}. Rebuilding empty store.")
            rebuild_empty_store()
        except Exception as e:
            logger.warning(f"Failed to load memory store from disk: {e}. Rebuilding empty store.")
            rebuild_empty_store()


def _save_to_disk():
    """Persist the current memory store to disk."""
    try:
        with open(_MEMORY_FILE, "w", encoding="utf-8") as f:
            json.dump(_MEMORY_STORE, f, indent=2)
    except Exception as e:
        logger.error(f"Failed to persist memory store to disk: {e}")


# Load on startup
_load_from_disk()


def retrieve_successful_plan(mission_id: str, audience_hash: str) -> Optional[Dict[str, Any]]:
    """
    Attempts to retrieve a previously successful plan for the exact mission and audience.
    Records a HIT or MISS event in the access log.
    """
    key = f"{mission_id}_{audience_hash}"
    plan = _MEMORY_STORE["successful_plans"].get(key)

    event = {
        "event": "HIT" if plan is not None else "MISS",
        "mission_id": mission_id,
        "audience_hash": audience_hash,
        "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    }
    _MEMORY_STORE["access_log"].append(event)

    # Keep access log bounded (last 200 entries)
    if len(_MEMORY_STORE["access_log"]) > 200:
        _MEMORY_STORE["access_log"] = _MEMORY_STORE["access_log"][-200:]

    if plan is not None:
        # Reconstruct CartProduct objects from dictionaries
        from engines.domains.cart_generation.schemas import CartProduct
        plan_copy = dict(plan)
        plan_copy["required_products"] = [
            CartProduct(**p) if isinstance(p, dict) else p
            for p in plan.get("required_products", [])
        ]
        plan_copy["optional_products"] = [
            CartProduct(**p) if isinstance(p, dict) else p
            for p in plan.get("optional_products", [])
        ]
        plan_copy["_memory_hit"] = True
        plan_copy["_memory_key"] = key
        return plan_copy

    return None


def store_mission_plan(mission_id: str, audience_hash: str, status: str, plan_data: Dict[str, Any]):
    """
    Stores a mission plan based on its final outcome status.
    """
    key = f"{mission_id}_{audience_hash}"
    
    # Convert CartProduct objects to dictionaries for JSON serialization
    serializable_required = []
    for p in plan_data.get("required_products", []):
        if hasattr(p, "dict"):
            serializable_required.append(p.dict())
        elif hasattr(p, "model_dump"):
            serializable_required.append(p.model_dump())
        elif hasattr(p, "__dict__"):
            serializable_required.append(dict(p))
        else:
            serializable_required.append(p)
            
    serializable_optional = []
    for p in plan_data.get("optional_products", []):
        if hasattr(p, "dict"):
            serializable_optional.append(p.dict())
        elif hasattr(p, "model_dump"):
            serializable_optional.append(p.model_dump())
        elif hasattr(p, "__dict__"):
            serializable_optional.append(dict(p))
        else:
            serializable_optional.append(p)

    store_entry = dict(plan_data)
    store_entry["required_products"] = serializable_required
    store_entry["optional_products"] = serializable_optional
    store_entry["_stored_at"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())

    if status == "SUCCESS":
        _MEMORY_STORE["successful_plans"][key] = store_entry
    elif status == "REPAIRED":
        _MEMORY_STORE["repaired_plans"][key] = store_entry
    else:
        _MEMORY_STORE["failed_plans"][key] = store_entry

    _save_to_disk()


def get_memory_stats() -> Dict[str, Any]:
    return {
        "successful_plans": len(_MEMORY_STORE["successful_plans"]),
        "failed_plans": len(_MEMORY_STORE["failed_plans"]),
        "repaired_plans": len(_MEMORY_STORE["repaired_plans"]),
        "recent_access_log": _MEMORY_STORE["access_log"][-10:]  # last 10 events
    }


def get_recent_access_log(limit: int = 20) -> list:
    """Returns recent HIT/MISS events for evidence display."""
    return _MEMORY_STORE["access_log"][-limit:]


def clear_memory():
    """Clear all stored plans — for testing only."""
    _MEMORY_STORE["successful_plans"] = {}
    _MEMORY_STORE["failed_plans"] = {}
    _MEMORY_STORE["repaired_plans"] = {}
    _MEMORY_STORE["access_log"] = []
    _save_to_disk()
