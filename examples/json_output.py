import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

"""Run pipeline and dump JSON result."""

import json
from llm_privacy_kit import run_pipeline, PipelineConfig

cfg = PipelineConfig(noise_ratio=0.1, n_decoys=2)
result = run_pipeline("temp=85, pressure=2.5", config=cfg)
print(json.dumps(result.to_dict(), ensure_ascii=False, indent=2))
