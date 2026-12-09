import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

"""Inject a judgeguard judge."""

from judgeguard import make_stub_judge, Sample, Candidate
from llm_privacy_kit import run_pipeline, PipelineConfig

judge = make_stub_judge(seed=7)
samples = [Sample(prompt="q", candidates=[Candidate(text="answer")])]
result = run_pipeline(
    "data=abc",
    config=PipelineConfig(),
    judge=judge,
    samples=samples,
)
print("trust:", result.judge_trust_score, "passed:", result.judge_passed)
