from __future__ import annotations

import json
import os
import random

from aqt import gui_hooks, mw
from aqt.qt import QTimer

from .session import tracker
from .sound import play_sound

PAIRS_PATH = os.path.join(os.path.dirname(__file__), "pairs.json")
IMAGES_DIR = os.path.join(os.path.dirname(__file__), "resources", "images")


def get_config() -> dict:
    return mw.addonManager.getConfig(__name__) or {}


def _load_pairs() -> dict:
    if not os.path.isfile(PAIRS_PATH):
        return {}
    with open(PAIRS_PATH, encoding="utf-8") as f:
        return json.load(f).get("pairs", {})


def _resolve_image(relative_path: str) -> str:
    return os.path.join(IMAGES_DIR, relative_path)


def _show_for_event(event_key: str, **fmt_kwargs) -> None:
    """Pick a random predefined pair for event_key, play its sound, and show the popup."""
    pairs = _load_pairs()
    options = pairs.get(event_key, [])
    if not options:
        return
    chosen = random.choice(options)
    image_path = _resolve_image(chosen["image"])
    text = chosen["text"].format(**fmt_kwargs)
    play_sound(event_key)
    from .overlay import show_popup
    show_popup(image_path, text)


# ---------------------------------------------------------------------------
# Hook callbacks
# ---------------------------------------------------------------------------

def _on_reviewer_did_answer_card(reviewer, card, ease) -> None:
    cfg = get_config()
    milestones = cfg.get("milestones", [10, 25, 50, 100, 200])
    hit = tracker.increment_and_check(milestones)
    if hit is not None:
        _show_for_event(f"milestone_{hit}", count=hit)


def _on_reviewer_will_end() -> None:
    cfg = get_config()
    if cfg.get("session_end_popup", True) and tracker.count > 0:
        _show_for_event("session_end", count=tracker.count)
    tracker.reset()


def _on_profile_did_open() -> None:
    QTimer.singleShot(500, _check_due_threshold)


def _check_due_threshold() -> None:
    cfg = get_config()
    threshold = cfg.get("due_card_threshold", 100)
    if threshold <= 0 or not mw.col:
        return
    try:
        counts = mw.col.sched.counts()
        total = sum(counts)
        if total >= threshold:
            _show_for_event("due_high", count=total)
    except Exception:
        pass


# ---------------------------------------------------------------------------
# Register hooks
# ---------------------------------------------------------------------------

def _on_reviewer_did_init(reviewer) -> None:
    """Monkey-patch Reviewer.onLeech to intercept leech events."""
    original_on_leech = reviewer.__class__.onLeech

    def patched_on_leech(self, suspended: bool = False) -> None:
        original_on_leech(self, suspended)
        cfg = get_config()
        if cfg.get("leech_popup", True):
            _show_for_event("leech")

    reviewer.__class__.onLeech = patched_on_leech


gui_hooks.reviewer_did_answer_card.append(_on_reviewer_did_answer_card)
gui_hooks.reviewer_will_end.append(_on_reviewer_will_end)
gui_hooks.reviewer_did_init.append(_on_reviewer_did_init)
gui_hooks.profile_did_open.append(_on_profile_did_open)
