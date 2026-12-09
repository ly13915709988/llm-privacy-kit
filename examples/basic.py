import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

"""Basic end-to-end run in stub mode."""

from llm_privacy_kit import run_pipeline

result = run_pipeline("substance=methyl acrylate, temp=180, pressure=2.5")
print(result.final_answer)
print("confidence:", result.confidence)
