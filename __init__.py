from aqt import mw
from . import events  # noqa: F401 — importing registers all hooks


mw.addonManager.setConfigUpdatedAction(__name__, lambda *_: None)
