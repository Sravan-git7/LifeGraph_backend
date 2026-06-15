import os
import sys

sys.path.insert(0, os.path.join(os.getcwd(), 'src'))
from orchestration.master_orchestrator import OutcomeOrchestrator

print("Starting OutcomeOrchestrator run...")
orch = OutcomeOrchestrator()
res = orch.run_outcome_intelligence("I want to lose 10 kg and improve my diet")
print("Finished OutcomeOrchestrator run successfully.")
