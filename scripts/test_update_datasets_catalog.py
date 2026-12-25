#!/usr/bin/env python3
from __future__ import annotations

import importlib.util
from pathlib import Path
import unittest

import yaml

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("update_datasets_catalog", ROOT / "scripts" / "update_datasets_catalog.py")
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(MODULE)


class DatasetCatalogAutomationTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.config = yaml.safe_load((ROOT / "config" / "dataset-taxonomy.yaml").read_text(encoding="utf-8"))
        cls.doc = yaml.safe_load((ROOT / "datasets-list.yaml").read_text(encoding="utf-8"))

    def test_strong_title_classification_normalizes_hyphens(self):
        result = MODULE.classify_hf({
            "id": "example/verifiable-instruction",
            "description": "Instruction following constraints for language models",
            "tags": ["task_categories:text-generation"],
        }, self.config)
        self.assertTrue(result["accepted"])
        self.assertEqual(result["categories"][0]["category"], "instruction_following")
        self.assertGreaterEqual(result["categories"][0]["score"], 6.0)

    def test_out_of_scope_media_generation_is_quarantined_out(self):
        result = MODULE.classify_hf({
            "id": "example/text-to-image-reasoning-traces",
            "description": "Synthetic prompts for text-to-image generation",
        }, self.config)
        self.assertFalse(result["accepted"])
        self.assertEqual(result["reason"], "negative_keywords")

    def test_multimodal_reasoning_is_discoverable(self):
        result = MODULE.classify_hf({
            "id": "example/multimodal-reasoning-dataset",
            "description": "Multimodal reasoning dataset with visual reasoning traces for instruction tuning",
            "tags": ["modality:image"],
        }, self.config)
        self.assertTrue(result["accepted"])
        self.assertIn("multimodal_reasoning", {item["category"] for item in result["categories"]})

    def test_metadata_merge_is_idempotent_and_keeps_history(self):
        current = MODULE.normalize_hf({
            "id": "example/math-reasoning",
            "lastModified": "2026-11-01T00:00:00.000Z",
            "sha": "abc",
            "downloads": 10,
            "likes": 2,
            "cardData": {"license": "apache-2.0"},
        })
        record, changes = MODULE.merge_metadata(None, current, ["math_asset"], "2026-11-09T00:00:00Z")
        self.assertEqual(changes, {})
        record, changes = MODULE.merge_metadata(record, current, ["math_asset"], "2026-11-09T01:00:00Z")
        self.assertEqual(changes, {})
        self.assertEqual(record["history"], [])
        updated = dict(current, last_modified="2026-11-09T00:00:00.000Z", downloads=11)
        record, changes = MODULE.merge_metadata(record, updated, ["math_asset"], "2026-11-09T02:00:00Z")
        self.assertEqual(set(changes), {"last_modified", "downloads"})
        self.assertEqual(len(record["history"]), 1)
        self.assertEqual(record["current"]["downloads"], 11)

    def test_known_repository_mapping_and_canonical_validation(self):
        known = MODULE.known_repositories(self.doc)
        self.assertIn("allenai/tulu-3-sft-mixture", known)
        self.assertEqual(known["allenai/tulu-3-sft-mixture"], ["tulu3_sft_mixture"])
        errors, warnings, summary = MODULE.validate(ROOT / "datasets-list.yaml")
        self.assertEqual(errors, [])
        self.assertEqual(warnings, [])
        self.assertEqual(summary["total_assets"], len(self.doc["datasets"]))

    def test_candidate_reconciliation_follows_human_curation(self):
        state = {"candidates": {
            "example/accepted": {"repo_id": "example/accepted", "status": "pending_review"},
            "example/rejected": {"repo_id": "example/rejected", "status": "pending_review"},
            "example/pending": {"repo_id": "example/pending", "status": "pending_review"},
        }}
        MODULE.reconcile_candidates(state, {"example/accepted": ["accepted_asset"]}, {"example/rejected"})
        self.assertEqual(state["candidates"]["example/accepted"]["status"], "accepted")
        self.assertEqual(state["candidates"]["example/rejected"]["status"], "rejected")
        self.assertEqual(state["candidates"]["example/pending"]["status"], "pending_review")

    def test_markdown_table_names_and_ids_link_to_official_sources(self):
        from dataset_markdown_links import link_dataset_table_entries
        item = self.doc["datasets"][0]
        assets = {item["id"]: item}
        row = f"| {item['name']}<br>`{item['id']}` |"
        linked = link_dataset_table_entries(row, assets)
        if item["source"]["url"].startswith("https://"):
            self.assertIn(f"[{item['name']}]({item['source']['url']})", linked)
            self.assertIn(f"[`{item['id']}`]({item['source']['url']})", linked)
        self.assertEqual(link_dataset_table_entries(linked, assets), linked)

    def test_markdown_linker_preserves_code_and_uses_explicit_aliases(self):
        from dataset_markdown_links import link_dataset_table_entries
        assets = {item["id"]: item for item in self.doc["datasets"]}
        row = "| `nvidia/OpenMathReasoning` | HelpSteer3 或 HelpSteer2；Dolly；M2Lingual |"
        linked = link_dataset_table_entries(row, assets)
        self.assertIn("`nvidia/OpenMathReasoning`", linked)
        self.assertNotIn("`nvidia/[", linked)
        self.assertIn("[HelpSteer3](https://huggingface.co/datasets/nvidia/HelpSteer3)", linked)
        self.assertIn("[Dolly](https://huggingface.co/datasets/databricks/databricks-dolly-15k)", linked)
        self.assertIn("[M2Lingual](https://huggingface.co/datasets/ServiceNow-AI/M2Lingual)", linked)
        self.assertEqual(link_dataset_table_entries(linked, assets), linked)

    def test_candidates_default_to_pending_review(self):
        state = {"candidates": {"example/new-data": {
            "repo_id": "example/new-data", "status": "pending_review",
        }}}
        rendered = yaml.safe_load(MODULE.render_candidates(state, "2026-11-09T00:00:00Z"))
        self.assertFalse(rendered["policy"]["auto_training_allowed"])
        self.assertEqual(rendered["candidates"][0]["status"], "pending_review")

    def test_classify_normalizes_hyphens_and_underscores_in_keywords(self):
        cases = [
            ("demo/vision-language-preference-dataset", "A vision-language preference dataset for VLM alignment", "multimodal_preference"),
            ("demo/audio-language-instruction", "An audio-language instruction dataset", "audio_sft"),
            ("demo/spa-vl-extension", "Based on spa-vl safety preference", "multimodal_safety"),
        ]
        for repo_id, description, expected_category in cases:
            result = MODULE.classify_hf({"id": repo_id, "description": description}, self.config)
            self.assertTrue(result["accepted"], repo_id)
            categories = {item["category"] for item in result["categories"]}
            self.assertIn(expected_category, categories, (repo_id, categories))

    def test_volatile_only_changes_do_not_append_history_and_prune(self):
        base = MODULE.normalize_hf({
            "id": "example/repo",
            "lastModified": "2026-11-01T00:00:00.000Z",
            "sha": "a" * 40,
            "downloads": 10,
            "likes": 1,
            "gated": False,
            "cardData": {"license": "apache-2.0"},
        })
        record, _ = MODULE.merge_metadata(None, base, ["repo"], "2026-11-09T00:00:00Z")
        volatile = dict(base, downloads=25, likes=3)
        record, changes = MODULE.merge_metadata(record, volatile, ["repo"], "2026-11-10T00:00:00Z")
        self.assertEqual(set(changes), {"downloads", "likes"})
        self.assertEqual(record["history"], [])
        self.assertEqual(record["current"]["downloads"], 25)
        substantive = dict(volatile, sha="b" * 40, last_modified="2026-11-11T00:00:00.000Z")
        record, changes = MODULE.merge_metadata(record, substantive, ["repo"], "2026-11-11T00:00:00Z")
        self.assertIn("sha", changes)
        self.assertEqual(len(record["history"]), 1)
        self.assertNotIn("tags", record["history"][0]["previous"])
        # Legacy state pruning removes volatile-only snapshots while preserving substantive ones.
        record["history"].insert(0, {"observed_at": "2026-11-09T12:00:00Z", "changes": {"downloads": {"old": 1, "new": 2}}, "previous": base})
        state = {"repositories": {"example/repo": record}}
        removed = MODULE.prune_state_history(state, history_keep=30)
        self.assertEqual(removed, 1)
        self.assertEqual(len(state["repositories"]["example/repo"]["history"]), 1)
        self.assertIn("sha", state["repositories"]["example/repo"]["history"][0]["changes"])

    def test_candidate_review_migrates_and_preserves_flags(self):
        review = MODULE.normalize_candidate_review({
            "text_modality_confirmed": True,
            "license_approved": True,
        })
        self.assertEqual(review, {
            "modality_confirmed": True,
            "license_approved": True,
            "revision_pinned": False,
            "decontaminated": False,
            "sample_inspected": False,
        })

    def test_classify_deduplicates_normalized_keywords_and_prefers_specific_categories(self):
        dup_cfg = {
            "automation": {"weights": {"strong": {"title": 6.0, "body": 3.0}, "medium": {"title": 3.0, "body": 1.5}, "weak": {"title": 1.0, "body": 0.5}}, "min_score": 6.0, "require_strong": True},
            "negative": [],
            "categories": {"reasoning": {"keywords": {"strong": ["chain-of-thought", "chain of thought"]}}},
        }
        dup_res = MODULE.classify_hf({"id": "demo/x", "description": "uses chain-of-thought"}, dup_cfg)
        self.assertFalse(dup_res["accepted"])  # body score must be 3.0, not double-counted to 6.0
        cases = [
            ("kfkas/visual_instruction_dataset", "visual instruction dataset", "vision_sft"),
            ("mesolitica/AudioSet-Audio-Instructions", "audio instruction dataset", "audio_sft"),
            ("hanngao/visual_human_preferences", "human preference pairs", "multimodal_preference"),
            ("multimodal-reasoning-lab/Zebra-CoT", "reasoning traces chain-of-thought", "multimodal_reasoning"),
            ("nvidia/Nemotron-RL-Instruction-Following-MultiTurnChat-v1", "chat conversation language model", "rlvr_if"),
            ("Elfsong/musicai-background-music-audio-llm-benchmark", "benchmark evaluation", "audio_evaluation"),
        ]
        for repo_id, description, expected in cases:
            result = MODULE.classify_hf({"id": repo_id, "description": description}, self.config)
            self.assertTrue(result["accepted"], repo_id)
            self.assertEqual(result["categories"][0]["category"], expected, (repo_id, result["categories"]))

    def test_triage_candidates_buckets_without_mutating(self):
        triage_spec = importlib.util.spec_from_file_location("triage_candidates", ROOT / "scripts" / "triage_candidates.py")
        triage_mod = importlib.util.module_from_spec(triage_spec)
        assert triage_spec.loader is not None
        triage_spec.loader.exec_module(triage_mod)
        sample = [
            {"repo_id": "org/great-data", "status": "pending_review", "suggested_category": "math", "score": 12.0, "metadata": {"downloads": 5000, "likes": 20, "license": "apache-2.0", "tags": []}},
            {"repo_id": "user/xlam-function-calling-60k-copy", "status": "pending_review", "suggested_category": "tool", "score": 9.0, "metadata": {"downloads": 300, "likes": 0, "license": None, "tags": []}},
            {"repo_id": "org/medical-qa-data", "status": "pending_review", "suggested_category": "reasoning", "score": 8.0, "metadata": {"downloads": 1200, "likes": 2, "license": "mit", "tags": ["medical"]}},
            {"repo_id": "user/tiny-no-lic", "status": "pending_review", "suggested_category": "tool", "score": 6.0, "metadata": {"downloads": 5, "likes": 0, "license": None, "tags": []}},
            {"repo_id": "org/already-accepted", "status": "accepted", "suggested_category": "math", "score": 12.0, "metadata": {"downloads": 99999, "likes": 99, "license": "mit", "tags": []}},
        ]
        buckets = triage_mod.triage(sample)
        self.assertEqual([r["repo_id"] for r in buckets["high_signal"]], ["org/great-data"])
        self.assertEqual([r["repo_id"] for r in buckets["probable_reuploads"]], ["user/xlam-function-calling-60k-copy"])
        self.assertEqual([r["repo_id"] for r in buckets["scope_review"]], ["org/medical-qa-data"])
        self.assertEqual([r["repo_id"] for r in buckets["low_signal"]], ["user/tiny-no-lic"])


if __name__ == "__main__":
    unittest.main()
