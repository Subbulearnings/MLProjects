"""
CA + ENDC Combo Generator with XGBoost Ranking
----------------------------------------------
• Generates valid LTE CA + ENDC combos
• Extracts ML features
• Trains XGBoost learning-to-rank model
• Ranks combos for a given radio snapshot
"""

from itertools import combinations
import numpy as np
import xgboost as xgb
from sklearn.model_selection import train_test_split

# ============================================================
# 1. BAND DEFINITIONS
# ============================================================

LTE_BANDS = {
    1: {"duplex": "FDD", "max_bw": 100},
    3: {"duplex": "FDD", "max_bw": 100},
    4: {"duplex": "FDD", "max_bw": 20},
    5: {"duplex": "FDD", "max_bw": 20},
    6: {"duplex": "FDD", "max_bw": 20},
    7: {"duplex": "FDD", "max_bw": 20},
    8: {"duplex": "FDD", "max_bw": 20},
    9: {"duplex": "FDD", "max_bw": 20},
    20: {"duplex": "FDD", "max_bw": 20},
    40: {"duplex": "TDD", "max_bw": 20},
}

NR_BANDS = {
    78: {"duplex": "TDD", "max_bw": 100},
}

# ============================================================
# 2. UE + NETWORK CAPABILITY
# ============================================================

UE_CAP = {
    "lte_bands": {1, 3,4,5,6,7,8,9,20, 40},
    "nr_bands": {78},
    "max_lte_cc": 8,
    "max_nr_cc": 1,
    "supports_endc": True,
}

NETWORK = {
    "lte_bands": {1, 3,4,5,6,7,8,9,20, 40},
    "nr_bands": {78},
    "max_lte_cc": 8,
    "endc_option": 3,
}

# ============================================================
# 3. HELPERS
# ============================================================

def bw_to_class(bw):
    if bw <= 20: return A
    if bw <= 40: return B
    if bw <= 60: return C
    if bw <= 80: return D
    return 4

def is_valid_lte_ca(combo):
    duplex = {LTE_BANDS[b]["duplex"] for b in combo}
    return len(duplex) == 1

# ============================================================
# 4. COMBO GENERATION
# ============================================================

def generate_lte_ca():
    combos = []
    for n in range(1, UE_CAP["max_lte_cc"] + 1):
        for c in combinations(LTE_BANDS, n):
            if not is_valid_lte_ca(c):
                continue
            if len(c) > NETWORK["max_lte_cc"]:
                continue
            combos.append(c)
    return combos

def generate_endc(lte_combos):
    out = []
    for lte in lte_combos:
        for nr in UE_CAP["nr_bands"]:
            if nr in NETWORK["nr_bands"]:
                out.append((lte, (nr,)))
    return out

# ============================================================
# 5. FEATURE ENCODING
# ============================================================

def encode_features(lte, nr, radio):
    """
    radio = snapshot from logs (or simulated)
    """
    features = []

    # Structure
    features.append(len(lte))              # num LTE CC
    features.append(1 if nr else 0)         # ENDC flag

    # Band presence
    for b in [1, 3, 40]:
        features.append(int(b in lte))

    features.append(int(nr is not None))    # n78 presence

    # Bandwidth
    features.append(sum(LTE_BANDS[b]["max_bw"] for b in lte))
    features.append(NR_BANDS[nr[0]]["max_bw"] if nr else 0)

    # RF snapshot (from QXDM later)
    features += [
        radio["lte_sinr"],
        radio["nr_sinr"],
        radio["lte_load"],
        radio["nr_load"],
    ]

    return features

# ============================================================
# 6. SYNTHETIC TRAINING DATA (PLACEHOLDER)
# ============================================================

def generate_training_data():
    X, y, group = [], [], []
    time_id = 0

    lte_ca = generate_lte_ca()
    endc = generate_endc(lte_ca)

    for _ in range(200):  # time snapshots
        time_id += 1
        radio = {
            "lte_sinr": np.random.uniform(0, 30),
            "nr_sinr": np.random.uniform(0, 30),
            "lte_load": np.random.uniform(0, 100),
            "nr_load": np.random.uniform(0, 100),
        }

        combos = [(c, None) for c in lte_ca] + endc
        group.append(len(combos))

        for lte, nr in combos:
            feat = encode_features(lte, nr, radio)
            X.append(feat)

            # Synthetic "throughput" label
            score = (
                feat[0] * 40 +
                (200 if nr else 0) +
                radio["nr_sinr"] * (2 if nr else 0) -
                radio["lte_load"] * 0.3
            )
            y.append(score)

    return np.array(X), np.array(y), group

# ============================================================
# 7. TRAIN XGBOOST RANKER
# ============================================================

def train_ranker(X, y, group):
    dtrain = xgb.DMatrix(X, label=y)
    dtrain.set_group(group)

    params = {
        "objective": "rank:pairwise",
        "eta": 0.1,
        "max_depth": 6,
        "subsample": 0.9,
        "tree_method": "hist",
    }

    model = xgb.train(params, dtrain, num_boost_round=100)
    return model

# ============================================================
# 8. ONLINE RANKING (REAL USE)
# ============================================================

def rank_combos(model, radio):
    lte_ca = generate_lte_ca()
    endc = generate_endc(lte_ca)

    combos = [(c, None) for c in lte_ca] + endc
    X = np.array([encode_features(lte, nr, radio) for lte, nr in combos])

    scores = model.predict(xgb.DMatrix(X))
    ranked = sorted(zip(combos, scores), key=lambda x: -x[1])
    return ranked

# ============================================================
# 9. MAIN
# ============================================================

def main():
    X, y, group = generate_training_data()
    model = train_ranker(X, y, group)

    radio_now = {
        "lte_sinr": 12,
        "nr_sinr": 22,
        "lte_load": 70,
        "nr_load": 30,
    }

    ranked = rank_combos(model, radio_now)

    print("\n=== TOP RANKED COMBOS ===")
    for (lte, nr), score in ranked[:5]:
        print(f"LTE={lte}, NR={nr}, score={score:.2f}")

if __name__ == "__main__":
    main()
