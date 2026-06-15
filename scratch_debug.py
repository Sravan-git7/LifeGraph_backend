import sys, os
sys.path.insert(0, os.path.join(os.getcwd(), 'src'))
from orchestration.master_orchestrator import OutcomeOrchestrator

orch = OutcomeOrchestrator()
res = orch.run_outcome_intelligence("Need grocery refill for the month")
print("Cart:", res['cart'])
print("Reasoning:", res.get('reasoning'))
print("Recommended:", res['verification']['recommended_products'])
