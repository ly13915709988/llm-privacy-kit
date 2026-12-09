import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

"""Batch process multiple inputs and write results."""

import json
from pathlib import Path
from llm_privacy_kit import run_pipeline

inputs = ["substance=methyl acrylate, temp=180", "temp=85, pressure=2.5", "hello world"]
out = []
for t in inputs:
    r = run_pipeline(t)
    out.append({"input": t, "answer": r.final_answer, "confidence": r.confidence})
Path("batch.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
print("done:", len(out))
