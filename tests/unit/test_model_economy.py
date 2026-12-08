"""NUHT-077: Model economy mode — task-aware model routing, retry escalation, budget enforcement, and speed/effort presets."""

import json
import os
import shutil
import tempfile
import unittest

import _paths  # noqa: F401
import dispatch
import routing
import sdlc


CHARTER_BASE = """# Project charter — EconomyTest

## Commands

| Stage | Command |
| --- | --- |
| `checks.lint` | python3 -c "print('ok')" |

## Risk defaults

| | |
| --- | --- |
| **Default effort mode** | `Normal` |
| **Independent review required for** | `none` |
| **Tier rules** | `Standard` |
| **Decision style** | `Guide` |
| **Development method** | `Item` |
| **Agent budget per tier** | Tier 3: 5 min, 20k tokens; Tier 2: 20 min, 100k tokens; Tier 1: 60 min, 500k tokens |
| **Staleness threshold** | 365 days |
"""


class ModelEconomyTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="nuhut-econ-")
        os.makedirs(os.path.join(self.tmp, "handbook", "project", "items"), exist_ok=True)
        os.makedirs(os.path.join(self.tmp, ".ai-sdlc", "bin"), exist_ok=True)
        with open(os.path.join(self.tmp, "handbook", "project", "charter.md"), "w", encoding="utf-8") as fh:
            fh.write(CHARTER_BASE)
        with open(os.path.join(self.tmp, ".ai-sdlc", "profile.json"), "w", encoding="utf-8") as fh:
            fh.write(json.dumps({"docs_dir": "handbook", "prefix": "TEST"}) + "\n")
        self.proj = sdlc.Project(self.tmp)

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_off_by_default_preserves_harness_default(self):
        cfg = routing.load_config(self.proj, sdlc)
        self.assertFalse(cfg["enabled"])
        self.assertEqual(cfg["preset"], "off")

        r = routing.resolve_route(self.proj, sdlc, {"id": "TEST-1", "tier": "2"}, harness="claude")
        self.assertFalse(r["economy_enabled"])
        self.assertEqual(r["model_tier"], "default")
        self.assertEqual(r["model"], "")
        self.assertEqual(r["effort"], "Normal")

    def test_undecided_charter_effort_falls_back_through_profile_to_lean(self):
        undecided = CHARTER_BASE.replace(
            "| **Default effort mode** | `Normal` |",
            "| **Default effort mode** | `Lean` · `Normal` · `Beast` _(default: Lean)_ |",
        )
        with open(os.path.join(self.tmp, "handbook", "project", "charter.md"), "w", encoding="utf-8") as fh:
            fh.write(undecided)
        # No profile effort_mode -> Lean
        p_none = sdlc.Project(self.tmp)
        self.assertEqual(sdlc.default_effort_mode(p_none), "Lean")
        self.assertEqual(routing.resolve_route(p_none, sdlc, {"id": "TEST-1", "tier": "2"}, harness="claude")["effort"], "Lean")
        # Profile effort_mode = lean -> Lean
        with open(os.path.join(self.tmp, ".ai-sdlc", "profile.json"), "w", encoding="utf-8") as fh:
            fh.write(json.dumps({"docs_dir": "handbook", "prefix": "TEST", "effort_mode": "lean"}) + "\n")
        p_lean = sdlc.Project(self.tmp)
        self.assertEqual(routing.resolve_route(p_lean, sdlc, {"id": "TEST-1", "tier": "2"}, harness="claude")["effort"], "Lean")
        # Profile effort_mode = normal (existing upgraded install) -> Normal
        with open(os.path.join(self.tmp, ".ai-sdlc", "profile.json"), "w", encoding="utf-8") as fh:
            fh.write(json.dumps({"docs_dir": "handbook", "prefix": "TEST", "effort_mode": "normal"}) + "\n")
        p_norm = sdlc.Project(self.tmp)
        self.assertEqual(sdlc.default_effort_mode(p_norm), "Normal")
        self.assertEqual(routing.resolve_route(p_norm, sdlc, {"id": "TEST-1", "tier": "2"}, harness="claude")["effort"], "Normal")

    def test_economy_preset_splits_by_tier_phase_and_escalates_on_retry(self):
        item_t3 = {"id": "TEST-3", "tier": "3"}
        item_t2 = {"id": "TEST-2", "tier": "2"}
        item_t1 = {"id": "TEST-1", "tier": "1"}

        r3 = routing.resolve_route(self.proj, sdlc, item_t3, harness="claude", phase="build",
                                   attempt=1, preset_override="economy")
        self.assertEqual(r3["model_tier"], "fast")
        self.assertEqual(r3["model"], "haiku")
        self.assertEqual(r3["effort"], "Lean")
        self.assertFalse(r3["escalated"])
        # Tier 3 budget is 5 min = 300s, which caps the 1800s default timeout.
        self.assertEqual(r3["timeout_seconds"], 300)

        r2_att1 = routing.resolve_route(self.proj, sdlc, item_t2, harness="claude", phase="build",
                                        attempt=1, preset_override="economy")
        self.assertEqual(r2_att1["model_tier"], "fast")
        self.assertEqual(r2_att1["model"], "haiku")
        self.assertFalse(r2_att1["escalated"])

        r2_att2 = routing.resolve_route(self.proj, sdlc, item_t2, harness="claude", phase="repair",
                                        attempt=2, preset_override="economy")
        self.assertEqual(r2_att2["model_tier"], "standard")
        self.assertEqual(r2_att2["model"], "sonnet")
        self.assertTrue(r2_att2["escalated"])

        r2_att3 = routing.resolve_route(self.proj, sdlc, item_t2, harness="claude", phase="repair",
                                        attempt=3, preset_override="economy")
        self.assertEqual(r2_att3["model_tier"], "frontier")
        self.assertEqual(r2_att3["model"], "opus")
        self.assertTrue(r2_att3["escalated"])

        r2_no_esc = routing.resolve_route(self.proj, sdlc, item_t2, harness="claude", phase="repair",
                                          attempt=2, preset_override="economy", escalate_override=False)
        self.assertEqual(r2_no_esc["model_tier"], "fast")
        self.assertFalse(r2_no_esc["escalated"])

        r1_plan = routing.resolve_route(self.proj, sdlc, item_t1, harness="claude", phase="plan",
                                        attempt=1, preset_override="economy")
        self.assertEqual(r1_plan["model_tier"], "frontier")
        self.assertEqual(r1_plan["model"], "opus")

    def test_speed_preset_and_item_effort_override(self):
        item_t2 = {"id": "TEST-2", "tier": "2"}
        r_fast = routing.resolve_route(self.proj, sdlc, item_t2, harness="codex", phase="build",
                                       preset_override="balanced", speed_override="fast")
        self.assertEqual(r_fast["effort"], "Lean")
        # 20 min * 60 * 0.65 = 780s
        self.assertEqual(r_fast["timeout_seconds"], 780)

        item_override = {"id": "TEST-2", "tier": "2", "effort": "Beast"}
        r_ov = routing.resolve_route(self.proj, sdlc, item_override, harness="codex", phase="build",
                                     preset_override="economy", speed_override="fast")
        self.assertEqual(r_ov["effort"], "Beast")

    def test_parse_model_slots_and_custom_override(self):
        slots, err = routing.parse_model_slots("fast=flash-mini,standard=pro-mid,claude:frontier=opus-custom")
        self.assertIsNone(err)
        self.assertEqual(slots["fast"], "flash-mini")
        self.assertEqual(slots["standard"], "pro-mid")
        self.assertEqual(slots["claude"]["frontier"], "opus-custom")

        self.assertEqual(routing.resolve_slot_model("claude", "frontier", slots), "opus-custom")
        self.assertEqual(routing.resolve_slot_model("gemini", "fast", slots), "flash-mini")

        bad, bad_err = routing.parse_model_slots("unknown=foo")
        self.assertIsNone(bad)
        self.assertIn("unknown model slot", bad_err)

    def test_budget_tracker_guardrails_and_savings(self):
        tr = routing.BudgetTracker(max_minutes=60, max_escalations=1)
        ok, _ = tr.can_start_wave()
        self.assertTrue(ok)
        self.assertTrue(tr.can_escalate())

        tr.record_turn({"model_tier": "fast", "model": "haiku", "escalated": False})
        tr.record_turn({"model_tier": "standard", "model": "sonnet", "escalated": True})
        self.assertFalse(tr.can_escalate())

        summary = tr.summary()
        self.assertEqual(summary["turns"], 2)
        self.assertEqual(summary["escalations"], 1)
        # actual weight = 1 + 4 = 5 vs frontier baseline 15 * 2 = 30 -> 83.3% relative savings
        self.assertAlmostEqual(summary["estimated_relative_savings_pct"], 83.3, places=1)

    def test_configure_kit_model_economy_roundtrip(self):
        res, err = sdlc.configure_kit(self.proj, {
            "model_economy": "on",
            "routing_preset": "balanced",
            "speed_preset": "fast",
            "model_slots": "fast=my-fast,frontier=my-frontier",
            "max_budget_minutes": 45,
            "max_escalations": 3,
        })
        self.assertIsNone(err)
        me = res["kit"]["model_economy"]
        self.assertTrue(me["enabled"])
        self.assertEqual(me["preset"], "balanced")
        self.assertEqual(me["speed"], "fast")
        self.assertEqual(me["max_budget_minutes"], 45)
        self.assertEqual(me["max_escalations"], 3)
        self.assertEqual(me["models"]["fast"], "my-fast")

        # Charter updated with Model economy row
        charter_text = sdlc.read(self.proj.path(self.proj.charter_path))
        self.assertIn("**Model economy**", charter_text)

        # Turn off cleanly
        res_off, err_off = sdlc.configure_kit(self.proj, {"model_economy": "off"})
        self.assertIsNone(err_off)
        self.assertFalse(res_off["kit"]["model_economy"]["enabled"])
        self.assertEqual(res_off["kit"]["model_economy"]["preset"], "off")

    def test_format_dispatch_report_shows_economy_summary(self):
        dry_rep = {
            "dry_run": True,
            "workers": 2,
            "allowed_tiers": ["2", "3"],
            "routing_preset": "economy",
            "speed_preset": "fast",
            "waves": [["TEST-1"]],
            "routes": {
                "TEST-1": {
                    "economy_enabled": True,
                    "model_tier": "fast",
                    "model": "haiku",
                    "effort": "Lean",
                    "timeout_seconds": 300,
                }
            },
        }
        txt = dispatch.format_dispatch_report(dry_rep)
        self.assertIn("routing=economy", txt)
        self.assertIn("slot=fast", txt)
        self.assertIn("model=haiku", txt)


if __name__ == "__main__":
    unittest.main()
