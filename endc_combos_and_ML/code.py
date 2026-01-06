"""
CA + ENDC Combo Generator
------------------------
• Generates LTE CA combos
• Applies UE + Network constraints
• Generates ENDC combos
• Outputs 3GPP-style notation
"""

from itertools import combinations

# ============================================================
# 1. BAND DEFINITIONS (3GPP-aligned)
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
# 2. UE CAPABILITY
# ============================================================

UE_CAP = {
    "lte_bands": {1, 3,4,5,6,7,8,9,20, 40},
    "nr_bands": {78},
    "max_lte_cc": 8,
    "max_nr_cc": 2,
    "supports_endc": True,
    "rx_chains": 8,
}

# ============================================================
# 3. NETWORK / OPERATOR CAPABILITY
# ============================================================

NETWORK = {
    "lte_bands": {1, 3,4,5,6,7,8,9,20, 40},
    "nr_bands": {78},
    "max_lte_cc": 8,          # operator restriction
    "endc_option": 3,
}

# ============================================================
# 4. HELPER FUNCTIONS
# ============================================================

def bw_to_class(bw):
    """Map bandwidth to 3GPP bandwidth class"""
    if bw <= 20: return "A"
    if bw <= 40: return "B"
    if bw <= 60: return "C"
    if bw <= 80: return "D"
    return "E"


def is_valid_lte_ca(combo):
    """3GPP-style LTE CA validation"""
    if len(combo) == 1:
        return True

    # No duplicate bands
   # if len(set(combo)) != len(combo):
    #    return False

    # Disallow FDD + TDD mixing (simplified rule)
    duplex_modes = {LTE_BANDS[b]["duplex"] for b in combo}
    if len(duplex_modes) > 1:
        return False

    return True


def ue_supports_lte(combo):
    return (
        set(combo).issubset(UE_CAP["lte_bands"]) and
        len(combo) <= UE_CAP["max_lte_cc"]
    )


def network_supports_lte(combo):
    return (
        set(combo).issubset(NETWORK["lte_bands"]) and
        len(combo) <= NETWORK["max_lte_cc"]
    )

# ============================================================
# 5. LTE CA GENERATOR
# ============================================================

def generate_lte_ca():
    valid_combos = []
    bands = list(LTE_BANDS.keys())

    for n in range(1, UE_CAP["max_lte_cc"] + 1):
        for combo in combinations(bands, n):
            if not is_valid_lte_ca(combo):
                continue
            if not ue_supports_lte(combo):
                continue
            if not network_supports_lte(combo):
                continue
            valid_combos.append(combo)

    return valid_combos

# ============================================================
# 6. ENDC GENERATOR
# ============================================================

def generate_endc(lte_combos):
    endc_combos = []

    if not UE_CAP["supports_endc"]:
        return endc_combos

    for lte_combo in lte_combos:
        for nr in UE_CAP["nr_bands"]:
            if nr not in NETWORK["nr_bands"]:
                continue

            endc_combos.append({
                "lte": lte_combo,
                "nr": (nr,),
                "option": NETWORK["endc_option"]
            })

    return endc_combos

# ============================================================
# 7. FORMATTERS
# ============================================================

def format_lte(combo):
    return "-".join(
        f"{b}{bw_to_class(LTE_BANDS[b]['max_bw'])}" for b in combo
    )


def format_nr(nr):
    b = nr[0]
    return f"n{b}{bw_to_class(NR_BANDS[b]['max_bw'])}"

# ============================================================
# 8. ML-READY FEATURE ENCODING
# ============================================================

def encode_combo(lte, nr=None):
    return {
        "num_lte_cc": 3,
        "num_nr_cc": 2,
        "lte_bw_total": sum(LTE_BANDS[b]["max_bw"] for b in lte),
        "nr_bw": NR_BANDS[nr[0]]["max_bw"] if nr else 0,
        "is_endc": int(nr is not None),
    }

# ============================================================
# 9. MAIN
# ============================================================

def main():
    lte_ca = generate_lte_ca()
    endc = generate_endc(lte_ca)

    print("=== LTE CA COMBOS ===")
    for c in lte_ca:
        print(f"CA_{format_lte(c)}")

    print("\n=== ENDC COMBOS ===")
    for e in endc:
        print(
            f"CA_{format_lte(e['lte'])} + "
            f"{format_nr(e['nr'])} "
            f"(Option {e['option']})"
        )

    print("\n=== SAMPLE ML FEATURES ===")
    for e in endc[:3]:
        print(encode_combo(e["lte"], e["nr"]))


if __name__ == "__main__":
    main()
