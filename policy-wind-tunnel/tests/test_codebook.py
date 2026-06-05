# tests/test_codebook.py
from pwt.codebook import SEED_CODES, CODEBOOK, WEIGHT_COL

def test_seed_codes_are_the_locked_mvp_set():
    # Locked in spec §L1 MVP seed vector
    expected = {
        "Q69", "Q71", "Q72", "Q73",                  # trust
        "Q235", "Q236", "Q237", "Q238", "Q239", "Q250",  # regime
        "Q240",                                        # ideology
        "Y002",                                        # postmaterialism
        "Q57", "Q18", "Q22",                           # morality/tolerance proxy
        "Q260", "Q262", "Q275R", "Q288", "Q171", "Q172", "Q289",  # demographics
        "N_REGION_ISO",
    }
    assert set(SEED_CODES) == expected

def test_every_seed_code_has_text_scale_theme():
    for code in SEED_CODES:
        entry = CODEBOOK[code]
        assert entry["text"], f"{code} missing text"
        assert entry["theme"], f"{code} missing theme"
        assert "scale" in entry, f"{code} missing scale"

def test_weight_col_is_w_weight():
    assert WEIGHT_COL == "W_WEIGHT"

def test_q240_marked_numeric_continuous():
    # left-right 1-10 must be treated as a numeric clustering feature
    assert CODEBOOK["Q240"]["numeric"] is True
