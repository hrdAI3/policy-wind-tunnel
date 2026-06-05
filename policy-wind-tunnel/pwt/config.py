# pwt/config.py
"""Run constants for the population/persona foundation."""
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
WVS_DTA_PATH = DATA_DIR / "WVS_Wave_7_United_States_Stata_v5.0.dta"

DEFAULT_K = 25            # archetype count — calibration knob (spec §9 open Q1)
DEFAULT_N_AGENTS = 5000
DEFAULT_PERSONA_MODE = "qa"
