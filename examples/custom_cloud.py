import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

"""Inject a custom cloud caller."""

from llm_privacy_kit import PrivacyPipeline, PipelineConfig
from llm_privacy_kit.cloud import CloudCaller


def my_cloud(prompt: str) -> str:
    return f"custom-reply::{prompt[:40]}"


pipeline = PrivacyPipeline(
    config=PipelineConfig(cloud_mode="custom"),
    cloud_caller=CloudCaller(mode="custom", cloud_fn=my_cloud),
)
result = pipeline.run("data=abc")
print(result.cloud_answers)
