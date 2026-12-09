import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

"""Use individual stages independently."""

from llm_privacy_kit.stages.local_first import LocalFirstStage
from llm_privacy_kit.stages.privy import PrivyStage

lf = LocalFirstStage()
local, _ = lf.extract("substance=methyl acrylate, temp=180")
print("features:", [f.name for f in local.features])

privy = PrivyStage(noise_ratio=0.05, n_decoys=1)
_, shards, _ = privy.shard(lf.feature_prompt(local))
print("n_shards:", len(shards), "n_real:", len([s for s in shards if not s.is_decoy]))
