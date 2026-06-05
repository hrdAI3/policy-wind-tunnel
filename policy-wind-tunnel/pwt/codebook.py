# pwt/codebook.py
"""Single source of truth for the WVS Wave 7 seed variables (spec §L1).

Direction of confidence scales (Q69-Q73) is TENTATIVE: official WVS coding is
commonly 1=a great deal ... 4=none at all. Verify against the released v5.0/v6.0
US variable report before trusting the numeric direction (spec §9 open Q3).
"""

WEIGHT_COL = "W_WEIGHT"

# code -> {text, theme, scale, numeric}
# numeric=True  -> used directly as a clustering feature (ordinal/continuous)
# numeric=False -> categorical (one-hot before clustering)
CODEBOOK = {
    # --- trust / institutional confidence (4-pt) ---
    "Q69":  {"text": "信任警察",   "theme": "trust", "scale": "1=很多..4=完全没有", "numeric": True},
    "Q71":  {"text": "信任政府",   "theme": "trust", "scale": "1=很多..4=完全没有", "numeric": True},
    "Q72":  {"text": "信任政党",   "theme": "trust", "scale": "1=很多..4=完全没有", "numeric": True},
    "Q73":  {"text": "信任议会",   "theme": "trust", "scale": "1=很多..4=完全没有", "numeric": True},
    # --- regime preference (1=very good .. 4=very bad) ---
    "Q235": {"text": "强人领袖(不受议会选举约束)", "theme": "regime", "scale": "1=很好..4=很坏", "numeric": True},
    "Q236": {"text": "专家治国",       "theme": "regime", "scale": "1=很好..4=很坏", "numeric": True},
    "Q237": {"text": "军队统治",       "theme": "regime", "scale": "1=很好..4=很坏", "numeric": True},
    "Q238": {"text": "民主政治制度",   "theme": "regime", "scale": "1=很好..4=很坏", "numeric": True},
    "Q239": {"text": "宗教法治国",     "theme": "regime", "scale": "1=很好..4=很坏", "numeric": True},
    "Q250": {"text": "民主重要性",     "theme": "regime", "scale": "1(不重要)..10(绝对重要)", "numeric": True},
    # --- ideology ---
    "Q240": {"text": "左右自我定位",   "theme": "ideology", "scale": "1(左)..10(右)", "numeric": True},
    # --- postmaterialism (precomputed index) ---
    "Y002": {"text": "后物质主义指数(4项)", "theme": "postmat", "scale": "0=物质..2=后物质", "numeric": True},
    # --- morality / tolerance proxy ---
    "Q57":  {"text": "普遍信任",  "theme": "morality", "scale": "1=多数可信,2=需小心", "numeric": True},
    "Q18":  {"text": "不想要的邻居:吸毒者",   "theme": "morality", "scale": "1=提及,2=未提及", "numeric": True},
    "Q22":  {"text": "不想要的邻居:同性恋者", "theme": "morality", "scale": "1=提及,2=未提及", "numeric": True},
    # --- demographics ---
    "Q260": {"text": "性别",        "theme": "demo", "scale": "1=男,2=女", "numeric": False},
    "Q262": {"text": "年龄",        "theme": "demo", "scale": "岁", "numeric": True},
    "Q275R":{"text": "教育(4组)",  "theme": "demo", "scale": "1=低..4=高", "numeric": True},
    "Q288": {"text": "收入十分位",  "theme": "demo", "scale": "1..10", "numeric": True},
    "Q171": {"text": "参加宗教仪式频率", "theme": "demo", "scale": "1=每周以上..7=从不", "numeric": True},
    "Q172": {"text": "祈祷频率",    "theme": "demo", "scale": "1=每天..8=从不", "numeric": True},
    "Q289": {"text": "宗教派别",    "theme": "demo", "scale": "类别", "numeric": False},
    "N_REGION_ISO": {"text": "地区(ISO 3166-2)", "theme": "demo", "scale": "类别", "numeric": False},
}

SEED_CODES = tuple(CODEBOOK.keys())

# WVS negative codes denote missing / no-answer / not-applicable
SENTINELS = (-1, -2, -3, -4, -5)
