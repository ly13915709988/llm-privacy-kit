import unittest
from llm_privacy_kit.pipeline import run_pipeline
from llm_privacy_kit.core import PipelineConfig

class TestPipeline(unittest.TestCase):
    def test_basic_run(self):
        r = run_pipeline("substance=methyl acrylate, temp=180, pressure=2.5")
        self.assertTrue(r.restored)
        self.assertIsNotNone(r.final_answer)
        self.assertGreaterEqual(r.confidence, 0.0)
        self.assertLessEqual(r.confidence, 1.0)
        self.assertGreater(len(r.logs), 0)

    def test_stages_present(self):
        r = run_pipeline("temp=85, pressure=2.5")
        stages = [l.stage for l in r.logs]
        self.assertIn("local_first.extract", stages)
        self.assertIn("privy.shard", stages)
        self.assertIn("cloud_llm.call", stages)
        self.assertIn("aggregation.restore", stages)
        self.assertIn("judge_audit.trust", stages)

    def test_json_serializable(self):
        import json
        r = run_pipeline("hello world")
        payload = r.to_dict()
        s = json.dumps(payload, ensure_ascii=False)
        self.assertIn("final_answer", s)

    def test_custom_config(self):
        cfg = PipelineConfig(noise_ratio=0.1, n_decoys=2, verbose=False)
        r = run_pipeline("data=abc", config=cfg)
        self.assertEqual(len(r.shards), 3)  # 1 real + 2 decoys (1 real shard from privy)

if __name__ == "__main__":
    unittest.main()
