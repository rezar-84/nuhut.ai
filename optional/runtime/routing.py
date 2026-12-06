"""Task-aware model routing, retry escalation, effort resolution, and budget tracking.

Implements Nuhut's opt-in Model Economy Mode for multi-agent workflows (NUHT-077).
Splits work across model tiers (`fast`, `standard`, `frontier`) by work-item risk tier,
lifecycle phase (`plan`, `build`, `repair`, `review`), and retry attempt, while enforcing
per-tier and run-level time/escalation budgets from the project charter.

Zero third-party dependencies (Python 3.8+ stdlib).
NOTE: Must never contain two literal opening curly braces in a row.
"""

import threading
import time

ROUTING_PRESETS = ("off", "economy", "balanced", "quality")
SPEED_PRESETS = ("fast", "balanced", "thorough")
MODEL_TIERS = ("fast", "standard", "frontier")
EFFORT_LEVELS = ("Lean", "Normal", "Beast")
PHASES = ("plan", "build", "repair", "review")

# Relative unit weights used only for transparent estimated-savings telemetry
# (never reported as dollar amounts).
TIER_COST_WEIGHT = {
    "fast": 1.0,
    "standard": 4.0,
    "frontier": 15.0,
}

# Built-in overridable model slot defaults per harness id. Users can override any slot
# via `sdlc.py config --model-slots fast=...,standard=...,frontier=...` or profile.json.
DEFAULT_MODEL_SLOTS = {
    "claude": {
        "fast": "haiku",
        "standard": "sonnet",
        "frontier": "opus",
    },
    "codex": {
        "fast": "gpt-5-mini",
        "standard": "gpt-5",
        "frontier": "gpt-5-pro",
    },
    "gemini": {
        "fast": "gemini-2.5-flash",
        "standard": "gemini-2.5-pro",
        "frontier": "gemini-2.5-pro",
    },
}

# Preset routing tables: (preset, tier, phase) -> (attempt_1_tier, escalated_tier, default_effort)
# `repair` phase or `attempt >= 2` automatically uses `escalated_tier`.
_PRESET_MATRIX = {
    "economy": {
        ("3", "plan"):   ("fast",     "standard", "Lean"),
        ("3", "build"):  ("fast",     "standard", "Lean"),
        ("3", "review"): ("fast",     "standard", "Lean"),
        ("2", "plan"):   ("standard", "frontier", "Lean"),
        ("2", "build"):  ("fast",     "standard", "Lean"),
        ("2", "review"): ("fast",     "standard", "Lean"),
        ("1", "plan"):   ("frontier", "frontier", "Normal"),
        ("1", "build"):  ("standard", "frontier", "Normal"),
        ("1", "review"): ("frontier", "frontier", "Normal"),
    },
    "balanced": {
        ("3", "plan"):   ("fast",     "standard", "Lean"),
        ("3", "build"):  ("fast",     "standard", "Lean"),
        ("3", "review"): ("fast",     "standard", "Lean"),
        ("2", "plan"):   ("standard", "frontier", "Normal"),
        ("2", "build"):  ("standard", "frontier", "Normal"),
        ("2", "review"): ("standard", "frontier", "Normal"),
        ("1", "plan"):   ("frontier", "frontier", "Beast"),
        ("1", "build"):  ("frontier", "frontier", "Normal"),
        ("1", "review"): ("frontier", "frontier", "Beast"),
    },
    "quality": {
        ("3", "plan"):   ("standard", "frontier", "Normal"),
        ("3", "build"):  ("standard", "frontier", "Normal"),
        ("3", "review"): ("standard", "frontier", "Normal"),
        ("2", "plan"):   ("frontier", "frontier", "Normal"),
        ("2", "build"):  ("frontier", "frontier", "Normal"),
        ("2", "review"): ("frontier", "frontier", "Normal"),
        ("1", "plan"):   ("frontier", "frontier", "Beast"),
        ("1", "build"):  ("frontier", "frontier", "Beast"),
        ("1", "review"): ("frontier", "frontier", "Beast"),
    },
}

_SPEED_CONFIG = {
    "fast": {
        "workers_hint": 3,
        "timeout_scale": 0.65,
        "fast_verify_tiers": ("2", "3"),
        "prompt_diet": "compact",
    },
    "balanced": {
        "workers_hint": 2,
        "timeout_scale": 1.0,
        "fast_verify_tiers": ("3",),
        "prompt_diet": "standard",
    },
    "thorough": {
        "workers_hint": 1,
        "timeout_scale": 1.5,
        "fast_verify_tiers": (),
        "prompt_diet": "full",
    },
}

_ESCALATE_STEP = {
    "fast": "standard",
    "standard": "frontier",
    "frontier": "frontier",
}


def default_config():
    """Return a fresh copy of the default model-economy configuration."""
    return {
        "enabled": False,
        "preset": "off",
        "speed": "balanced",
        "escalate_on_retry": True,
        "enforce_budgets": False,
        "max_escalations": 0,
        "max_budget_minutes": 0,
        "models": {},
    }


def load_config(project, rt=None):
    """Read model-economy configuration from profile.json and charter.md."""
    cfg = default_config()
    prof = (getattr(project, "profile", None) or {}) if project is not None else {}
    saved = prof.get("model_economy")
    if isinstance(saved, dict):
        if "enabled" in saved:
            cfg["enabled"] = bool(saved["enabled"])
        preset = str(saved.get("preset") or "").strip().lower()
        if preset in ROUTING_PRESETS:
            cfg["preset"] = preset
        speed = str(saved.get("speed") or "").strip().lower()
        if speed in SPEED_PRESETS:
            cfg["speed"] = speed
        if "escalate_on_retry" in saved:
            cfg["escalate_on_retry"] = bool(saved["escalate_on_retry"])
        if "enforce_budgets" in saved:
            cfg["enforce_budgets"] = bool(saved["enforce_budgets"])
        if isinstance(saved.get("max_escalations"), (int, float)):
            cfg["max_escalations"] = max(0, int(saved["max_escalations"]))
        if isinstance(saved.get("max_budget_minutes"), (int, float)):
            cfg["max_budget_minutes"] = max(0, int(saved["max_budget_minutes"]))
        if isinstance(saved.get("models"), dict):
            cfg["models"] = dict(saved["models"])

    # Also honour an explicit charter row if profile.json has not set it yet.
    if rt is not None and project is not None and getattr(project, "charter", None):
        raw = rt.UNFILLED.sub("", rt.labelled(project.charter, "Model economy") or "").strip().lower()
        if raw and not isinstance(saved, dict):
            if raw in ("economy", "balanced", "quality"):
                cfg["enabled"] = True
                cfg["preset"] = raw
                cfg["enforce_budgets"] = True
            elif raw in ("on", "true"):
                cfg["enabled"] = True
                cfg["preset"] = "economy"
                cfg["enforce_budgets"] = True
            elif raw in ("off", "none", "false"):
                cfg["enabled"] = False
                cfg["preset"] = "off"

    if cfg["enabled"] and cfg["preset"] == "off":
        cfg["preset"] = "economy"
    if not cfg["enabled"]:
        cfg["preset"] = "off"
    return cfg


def parse_model_slots(spec):
    """Parse `fast=m1,standard=m2,frontier=m3` or `harness:fast=m1` into a dict.

    Returns (slots_dict, error_str_or_None).
    """
    if not spec or not str(spec).strip():
        return {}, "model slots cannot be empty (use fast=<model>,standard=<model>,frontier=<model>)"
    out = {}
    for token in str(spec).split(","):
        part = token.strip()
        if not part:
            continue
        if "=" not in part:
            return None, "invalid model slot %r: expected tier=model (e.g. fast=haiku)" % part
        key, val = part.split("=", 1)
        key = key.strip().lower()
        val = val.strip()
        if not val:
            return None, "empty model name for slot %r" % key
        if ":" in key:
            harness, tier_name = key.split(":", 1)
            harness = harness.strip()
            tier_name = tier_name.strip()
            if not harness or tier_name not in MODEL_TIERS:
                return None, "invalid scoped slot %r: tier must be one of %s" % (key, ", ".join(MODEL_TIERS))
            out.setdefault(harness, {})[tier_name] = val
        else:
            if key not in MODEL_TIERS:
                return None, "unknown model slot %r: must be one of %s" % (key, ", ".join(MODEL_TIERS))
            out[key] = val
    if not out:
        return None, "no valid model slots provided"
    return out, None


def resolve_slot_model(harness, model_tier, configured_models=None):
    """Resolve concrete model name for (harness, model_tier), or '' if unconfigured."""
    if model_tier not in MODEL_TIERS:
        return ""
    configured = configured_models if isinstance(configured_models, dict) else {}
    # 1. Per-harness override in profile.json
    if harness and isinstance(configured.get(harness), dict):
        scoped = configured[harness].get(model_tier)
        if scoped:
            return str(scoped)
    # 2. Global slot override in profile.json
    if isinstance(configured.get(model_tier), str) and configured[model_tier]:
        return configured[model_tier]
    # 3. Built-in defaults for known harness families
    if harness and harness in DEFAULT_MODEL_SLOTS:
        return DEFAULT_MODEL_SLOTS[harness].get(model_tier, "")
    return ""


def _normalise_effort(val, fallback="Normal"):
    if not val:
        return fallback
    low = str(val).strip().lower()
    for opt in EFFORT_LEVELS:
        if opt.lower() == low:
            return opt
    return fallback


def resolve_timeout_and_budget(project, rt, tier, explicit_timeout=1800, speed="balanced", enforce=False):
    """Compute effective per-turn timeout and budget metadata from charter + speed preset."""
    tier_str = str(tier or "2")
    spd = _SPEED_CONFIG.get(speed, _SPEED_CONFIG["balanced"])
    scale = spd["timeout_scale"]
    limits = rt.budgets(project) if (rt is not None and project is not None and hasattr(rt, "budgets")) else {}
    tier_limit = limits.get(tier_str) or {}
    budget_minutes = tier_limit.get("minutes")
    budget_tokens = tier_limit.get("tokens")

    base_timeout = max(5, int(explicit_timeout or 1800))
    effective_timeout = base_timeout
    enforced_cap = False

    if enforce and budget_minutes is not None and budget_minutes > 0:
        cap_seconds = max(30, int(round(budget_minutes * 60.0 * scale)))
        if cap_seconds < effective_timeout:
            effective_timeout = cap_seconds
            enforced_cap = True
    elif enforce and scale != 1.0:
        effective_timeout = max(30, int(round(base_timeout * scale)))

    return {
        "timeout_seconds": effective_timeout,
        "budget_minutes": budget_minutes,
        "budget_tokens": budget_tokens,
        "budget_enforced": bool(enforce),
        "capped_by_budget": enforced_cap,
        "speed_scale": scale,
    }


def resolve_route(project, rt, item_meta, harness="", phase="build", attempt=1,
                  explicit_model="", preset_override="", speed_override="",
                  explicit_timeout=1800, enforce_budgets=None, escalate_override=None):
    """Deterministically resolve model, effort, escalation, and timeout for one task turn."""
    cfg = load_config(project, rt)
    preset = str(preset_override or "").strip().lower()
    if preset and preset not in ROUTING_PRESETS:
        preset = cfg["preset"]
    if not preset:
        preset = cfg["preset"]

    economy_enabled = preset != "off"
    speed = str(speed_override or cfg["speed"] or "balanced").strip().lower()
    if speed not in SPEED_PRESETS:
        speed = "balanced"
    spd = _SPEED_CONFIG[speed]

    escalate_on_retry = cfg["escalate_on_retry"] if escalate_override is None else bool(escalate_override)
    do_enforce = (cfg["enforce_budgets"] or economy_enabled) if enforce_budgets is None else bool(enforce_budgets)

    item_id = (item_meta or {}).get("id") or ""
    tier = str((item_meta or {}).get("tier") or "2")
    if tier not in ("1", "2", "3"):
        tier = "2"
    phase_norm = str(phase or "build").strip().lower()
    if phase_norm not in PHASES:
        phase_norm = "build"
    lookup_phase = "build" if phase_norm == "repair" else phase_norm
    attempt_num = max(1, int(attempt or 1))

    # Resolve charter default effort
    charter_effort = "Normal"
    if rt is not None and project is not None and getattr(project, "charter", None):
        eff_val, _ = rt.choice(rt.labelled(project.charter, "Default effort mode"), rt.EFFORT)
        if eff_val:
            charter_effort = eff_val
    item_effort = _normalise_effort((item_meta or {}).get("effort"), fallback="")

    budget_info = resolve_timeout_and_budget(
        project, rt, tier, explicit_timeout=explicit_timeout, speed=speed, enforce=do_enforce
    )

    if not economy_enabled:
        eff = item_effort or charter_effort
        return {
            "item": item_id,
            "tier": tier,
            "phase": phase_norm,
            "attempt": attempt_num,
            "economy_enabled": False,
            "preset": "off",
            "speed": speed,
            "harness": harness or "",
            "model_tier": "override" if explicit_model else "default",
            "model": explicit_model or "",
            "escalated": False,
            "effort": eff,
            "timeout_seconds": budget_info["timeout_seconds"],
            "budget_minutes": budget_info["budget_minutes"],
            "budget_tokens": budget_info["budget_tokens"],
            "budget_enforced": budget_info["budget_enforced"],
            "verify_fast": tier in spd["fast_verify_tiers"],
            "prompt_diet": spd["prompt_diet"],
            "workers_hint": spd["workers_hint"],
            "reason": "model economy off; using %s" % (explicit_model or "harness default"),
        }

    base_tier, esc_tier, preset_effort = _PRESET_MATRIX[preset][(tier, lookup_phase)]
    is_repair_attempt = (phase_norm == "repair") or (attempt_num >= 2)
    escalated = False
    if is_repair_attempt and escalate_on_retry:
        chosen_tier = esc_tier
        if attempt_num >= 3:
            chosen_tier = _ESCALATE_STEP.get(chosen_tier, "frontier")
        escalated = chosen_tier != base_tier
    else:
        chosen_tier = base_tier

    # Apply speed bias to effort only when item has no explicit override
    if item_effort:
        eff = item_effort
    else:
        eff = preset_effort
        if speed == "fast" and tier in ("2", "3"):
            eff = "Lean"
        elif speed == "thorough" and tier == "1":
            eff = "Beast"

    if explicit_model:
        resolved_model = explicit_model
        model_tier_label = "override"
        reason = "explicit --model override (%s); preset=%s effort=%s" % (explicit_model, preset, eff)
    else:
        resolved_model = resolve_slot_model(harness, chosen_tier, cfg.get("models"))
        model_tier_label = chosen_tier
        if escalated:
            reason = "escalated on attempt %d (%s -> %s) under %s preset" % (
                attempt_num, base_tier, chosen_tier, preset
            )
        else:
            reason = "Tier %s %s routed to %s slot under %s preset (%s effort)" % (
                tier, phase_norm, chosen_tier, preset, eff
            )

    return {
        "item": item_id,
        "tier": tier,
        "phase": phase_norm,
        "attempt": attempt_num,
        "economy_enabled": True,
        "preset": preset,
        "speed": speed,
        "harness": harness or "",
        "model_tier": model_tier_label,
        "model": resolved_model,
        "escalated": escalated,
        "effort": eff,
        "timeout_seconds": budget_info["timeout_seconds"],
        "budget_minutes": budget_info["budget_minutes"],
        "budget_tokens": budget_info["budget_tokens"],
        "budget_enforced": budget_info["budget_enforced"],
        "verify_fast": tier in spd["fast_verify_tiers"],
        "prompt_diet": spd["prompt_diet"],
        "workers_hint": spd["workers_hint"],
        "reason": reason,
    }


def effort_cli_args(agent_record, effort):
    """Return optional CLI args for effort if the extension record declares effort_flag + effort_map."""
    if not isinstance(agent_record, dict) or not effort:
        return []
    flag = agent_record.get("effort_flag")
    emap = agent_record.get("effort_map")
    if not flag or not isinstance(emap, dict):
        return []
    mapped = emap.get(effort) or emap.get(str(effort).lower())
    if not mapped:
        return []
    return [str(flag), str(mapped)]


class BudgetTracker(object):
    """Thread-safe run-level budget guardrail and model-economy telemetry tracker."""

    def __init__(self, max_minutes=0, max_escalations=0):
        self.started = time.time()
        self.max_minutes = max(0.0, float(max_minutes or 0))
        self.max_escalations = max(0, int(max_escalations or 0))
        self._lock = threading.Lock()
        self.turns = 0
        self.escalations = 0
        self.tier_counts = {"fast": 0, "standard": 0, "frontier": 0, "override": 0, "default": 0}
        self.model_counts = {}

    def elapsed_minutes(self):
        return (time.time() - self.started) / 60.0

    def can_start_wave(self):
        """Return (ok, reason) checking whether run-level wall-clock budget remains."""
        with self._lock:
            if self.max_minutes > 0 and self.elapsed_minutes() >= self.max_minutes:
                return False, "run budget reached (%.1f / %.1f min)" % (
                    self.elapsed_minutes(), self.max_minutes
                )
            return True, ""

    def can_escalate(self):
        """Return True if another retry escalation is permitted under max_escalations."""
        with self._lock:
            if self.max_escalations > 0 and self.escalations >= self.max_escalations:
                return False
            return True

    def record_turn(self, route):
        """Record one executed model turn for telemetry and guardrails."""
        if not isinstance(route, dict):
            return
        with self._lock:
            self.turns += 1
            if route.get("escalated"):
                self.escalations += 1
            mt = route.get("model_tier") or "default"
            self.tier_counts[mt] = self.tier_counts.get(mt, 0) + 1
            mname = route.get("model") or ("%s-default" % (route.get("harness") or "agent"))
            self.model_counts[mname] = self.model_counts.get(mname, 0) + 1

    def summary(self):
        """Return structured economy & budget telemetry for dispatch reports."""
        with self._lock:
            weighted_actual = 0.0
            routed_turns = 0
            for tname in MODEL_TIERS:
                cnt = self.tier_counts.get(tname, 0)
                weighted_actual += cnt * TIER_COST_WEIGHT[tname]
                routed_turns += cnt
            baseline = routed_turns * TIER_COST_WEIGHT["frontier"]
            est_savings_pct = (
                round((1.0 - (weighted_actual / baseline)) * 100.0, 1)
                if baseline > 0 else 0.0
            )
            return {
                "turns": self.turns,
                "escalations": self.escalations,
                "elapsed_minutes": round(self.elapsed_minutes(), 2),
                "max_budget_minutes": self.max_minutes,
                "max_escalations": self.max_escalations,
                "tier_counts": dict((k, v) for k, v in self.tier_counts.items() if v > 0),
                "model_counts": dict(self.model_counts),
                "estimated_relative_savings_pct": est_savings_pct,
            }
