"""
CA + NR CA + ENDC Combo Generator
--------------------------------
• Generates LTE CA combos
• Generates NR CA combos
• Applies UE + Network constraints
• Generates ENDC combos
• Outputs 3GPP-style notation
• ML-ready feature encoding
"""

from itertools import combinations_with_replacement, combinations

# ============================================================
# 1. BAND DEFINITIONS (3GPP-aligned)
# ============================================================

LTE_BANDS = {
    1: {"duplex": "FDD", "max_bw": 100},
    3: {"duplex": "FDD", "max_bw": 60},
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
    77: {"duplex": "TDD", "max_bw": 100},
    78: {"duplex": "TDD", "max_bw": 100},
}

# ============================================================
# 2. UE CAPABILITY
# ============================================================

UE_CAP = {
    "lte_bands": {1, 3,4,5,6,7,8,9,20, 40},
    "nr_bands": {77, 78},
    "max_lte_cc": 8,
    "max_nr_cc": 2,        # 🔹 NR CA enabled
    "supports_endc": True,
    "rx_chains": 8,
}

# ============================================================
# 3. NETWORK CAPABILITY
# ============================================================

NETWORK = {
    "lte_bands": {1, 3,4,5,6,7,8,9,20, 40},
    "nr_bands": {77, 78},
    "max_lte_cc": 8,
    "max_nr_cc": 2,
    "endc_option": 3,
}

# ============================================================
# 4. HELPER FUNCTIONS
# ============================================================

def bw_to_class(bw):
    if bw <= 20: return "A"
    if bw <= 40: return "B"
    if bw <= 60: return "C"
    if bw <= 80: return "D"
    return "E"


def same_duplex(bands, band_db):
    duplex = {band_db[b]["duplex"] for b in bands}
    return len(duplex) == 1


# ============================================================
# 5. LTE CA VALIDATION
# ============================================================

def is_valid_lte_ca(combo):
    if len(set(combo)) != len(combo):
        return False
    return same_duplex(combo, LTE_BANDS)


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
# 6. NR CA VALIDATION
# ============================================================

def is_valid_nr_ca(combo):
    return same_duplex(combo, NR_BANDS)


def ue_supports_nr(combo):
    return (
        set(combo).issubset(UE_CAP["nr_bands"]) and
        len(combo) <= UE_CAP["max_nr_cc"]
    )


def network_supports_nr(combo):
    return (
        set(combo).issubset(NETWORK["nr_bands"]) and
        len(combo) <= NETWORK["max_nr_cc"]
    )

# ============================================================
# 7. LTE CA GENERATOR
# ============================================================

def generate_lte_ca():
    valid = []
    bands = list(LTE_BANDS.keys())

    for n in range(1, UE_CAP["max_lte_cc"] + 1):
        for combo in combinations(bands, n):
            if not is_valid_lte_ca(combo): continue
            if not ue_supports_lte(combo): continue
            if not network_supports_lte(combo): continue
            valid.append(combo)

    return valid

# ============================================================
# 8. NR CA GENERATOR
# ============================================================

def generate_nr_ca():
    valid = []
    bands = list(NR_BANDS.keys())

    for n in range(1, UE_CAP["max_nr_cc"] + 1):
        for combo in combinations_with_replacement(bands, n):
            if not is_valid_nr_ca(combo): continue
            if not ue_supports_nr(combo): continue
            if not network_supports_nr(combo): continue
            valid.append(combo)

    return valid

# ============================================================
# 9. ENDC GENERATOR
# ============================================================

def generate_endc(lte_combos):
    endc = []

    if not UE_CAP["supports_endc"]:
        return endc

    for lte in lte_combos:
        for nr in generate_nr_ca():
            endc.append({
                "lte": lte,
                "nr": nr,
                "option": NETWORK["endc_option"]
            })

    return endc

# ============================================================
# 10. FORMATTERS
# ============================================================

def format_lte(combo):
    return "-".join(f"{b}{bw_to_class(LTE_BANDS[b]['max_bw'])}" for b in combo)


def format_nr(combo):
    return "-".join(f"n{b}{bw_to_class(NR_BANDS[b]['max_bw'])}" for b in combo)

# ============================================================
# 11. ML FEATURE ENCODING
# ============================================================

def encode_combo(lte=None, nr=None):
    return {
        "num_lte_cc": len(lte) if lte else 0,
        "num_nr_cc": len(nr) if nr else 0,
        "lte_bw_total": sum(LTE_BANDS[b]["max_bw"] for b in lte) if lte else 0,
        "nr_bw_total": sum(NR_BANDS[b]["max_bw"] for b in nr) if nr else 0,
        "is_endc": int(lte is not None and nr is not None),
        "is_nr_ca": int(nr is not None and len(nr) > 1),
    }

# ============================================================
# 12. MAIN
# ============================================================

def main():
    lte_ca = generate_lte_ca()
    nr_ca  = generate_nr_ca()
    endc   = generate_endc(lte_ca)

    print("=== LTE CA ===")
    for c in lte_ca:
        print(f"CA_{format_lte(c)}")

    print("\n=== NR CA ===")
    for c in nr_ca:
        print(f"NR_CA_{format_nr(c)}")

    print("\n=== ENDC ===")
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
