# API Fix Report

## GET /carts
* **Exact Exception:** `AttributeError: 'CartGenerationController' object has no attribute 'list_carts'`
* **Exact Failing File:** `d:\LifeGraph-Integration\backend\src\local_app.py`
* **Exact Failing Line:** 447, 455, 465 (the `cart_ctrl` references inside `generate_cart`, `get_benchmark`, `get_debug`)
* **Root Cause:** A variable shadowing issue occurred on line 70 where `cart_ctrl = CartGenerationController()` overwrote the global `cart_ctrl` which was supposed to be `CartController()` (which contains `list_carts`). This caused the `/carts` route to invoke `list_carts` on `CartGenerationController`, throwing the `AttributeError`.
* **Fix Implemented:** Renamed `cart_ctrl = CartGenerationController()` to `cart_gen_ctrl = CartGenerationController()` and updated the three route functions (`generate_cart`, `benchmark_cart_generation`, `debug_cart_generation`) to use `cart_gen_ctrl`.

## GET /relationships
* **Exact Exception:** `400 Bad Request - VALIDATION_ERROR`
* **Exact Failing File:** `d:\LifeGraph-Integration\backend\src\foundation\shared\schemas\relationship_schemas.py` and `d:\LifeGraph-Integration\backend\src\foundation\domains\relationships\schemas.py`
* **Exact Failing Line:** Enum definitions for `RelationshipType`
* **Root Cause:** The client request payload was sending `"USES_PARAMETER"` and `"INDICATES"` as a `relationship_type`, but the Pydantic Enum `RelationshipType` did not define these values, causing Pydantic to throw a validation error before the controller could process the request.
* **Fix Implemented:** Added `USES_PARAMETER` and `INDICATES` to the `RelationshipType` enum in both schema files.

## Re-run Results
* `GET /carts` now returns `200 OK` and a valid JSON list of carts.
* `GET /relationships` now returns `200 OK` (the 400 validation error is resolved).
