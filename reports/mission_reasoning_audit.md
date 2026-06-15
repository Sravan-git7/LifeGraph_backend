# Mission Reasoning Audit

## Current Mission Reasoning Logic
Reasoning is generated in `OutcomeOrchestrator.run_outcome_intelligence()` (Step 8).

### 1. Hardcoded Explanations
* The system checks the product title against hardcoded keywords.
    * If `"rice"` is in the title: `reason = "'{title}' selected because mission requires staple grains"`
    * If `"oil"` or `"ghee"`: `reason = "...critical cooking medium/ingredient"`
    * If `"cake"` or `"candle"`: `reason = "...required celebration asset"`
* If none match, it falls back to a generic: `reason = "'{title}' selected because it is a critical requirement for {mission_id}"`

### 2. Fake Confidence
* `MissionDetectionService` computes a confidence score by artificially scaling the margin between the top 1 and top 2 candidates:
    * `confidence_val = top1.final_score * 2 + margin * 3`
    * `confidence = 1 / (1 + math.exp(-confidence_val))`
* This is a manufactured logistic function, not a true probabilistic confidence.

### 3. Lack of True Semantic Reasoning
* When the user asks for "birthday party", the system selects products because they are linked to the `MISSION#birthday_party` node in DynamoDB, not because it conceptually understands what a birthday party needs. 
* The system cannot answer "why was this selected" with contextual nuance. It cannot say "Chocolate is good for sharing at a party." It can only say "Selected because it is a required celebration asset" (because "chocolate" might fall into the generic fallback or dessert category).

## How to Fix It
We must move to Explainable Reasoning based on the Human Relevance Engine and Semantic Mission understanding. Each recommendation must be paired with an exact, dynamically constructed `why_selected` list detailing the exact alignment of product traits, use cases, and mission constraints.
