import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

"""Quickstart example for llm-privacy-kit."""

from llm_privacy_kit import run_pipeline

text = "substance=methyl acrylate, temp=180, pressure=2.5, catalyst=Pt"
result = run_pipeline(text)

print("final_answer:", result.final_answer)
print("confidence:", result.confidence)
print("judge_trust_score:", result.judge_trust_score)
print("judge_passed:", result.judge_passed)
print("n_shards:", len(result.shards))
print("n_features:", len(result.features))
for log in result.logs:
    print(f"  - {log.stage}: {log.confidence.value}")
