"""
compliance_checker.py

Reads the battery passport data and checks each battery against real
EU Battery Regulation thresholds - the actual legal numbers from
Article 8 (recycled content minimums).

Only checks materials that are actually relevant to a battery's
chemistry - e.g. lead thresholds don't apply to lithium-ion batteries
(NMC/LFP/NCA), since lead is a lead-acid-battery material, not a
lithium-battery material. Applying an irrelevant threshold would give
a false "non-compliant" reading, which is worse than useless in a
real compliance tool.
"""

import json

# Real thresholds from EU Battery Regulation Article 8, effective 18 August 2031
THRESHOLDS_2031 = {
    "cobalt": 16.0,
    "lead": 85.0,
    "lithium": 6.0,
    "nickel": 6.0,
}

# Which materials are actually relevant per chemistry type.
# Lithium-ion chemistries (NMC, LFP, NCA) never contain lead.
# Lead-acid batteries (not in our synthetic dataset, but real in the
# market) would only be checked against "lead".
RELEVANT_MATERIALS_BY_CHEMISTRY = {
    "NMC": ["cobalt", "lithium", "nickel"],
    "NCA": ["cobalt", "lithium", "nickel"],
    "LFP": ["lithium"],  # LFP = Lithium Iron Phosphate, no cobalt or nickel at all
}


def check_recycled_content(battery: dict, thresholds: dict) -> dict:
    """
    Compares one battery's recycled_content_pct values against the
    thresholds, but ONLY for materials relevant to its chemistry.
    Irrelevant materials are marked "not_applicable" instead of failed.
    """
    recycled = battery["sustainability"]["recycled_content_pct"]
    chemistry = battery["technical_specs"]["chemistry"]
    relevant_materials = RELEVANT_MATERIALS_BY_CHEMISTRY.get(chemistry, [])

    results = {}
    for material, minimum_required in thresholds.items():
        if material not in relevant_materials:
            results[material] = {"status": "not_applicable"}
            continue

        actual_value = recycled.get(material, 0.0)
        results[material] = {
            "status": "checked",
            "actual_pct": actual_value,
            "required_pct": minimum_required,
            "compliant": actual_value >= minimum_required,
        }

    return results


def run_compliance_report(data_path: str) -> list:
    with open(data_path, "r") as f:
        all_batteries = json.load(f)

    report = []
    for battery in all_batteries:
        result = {
            "battery_id": battery["identity"]["battery_id"],
            "chemistry": battery["technical_specs"]["chemistry"],
            "2031_thresholds": check_recycled_content(battery, THRESHOLDS_2031),
        }
        report.append(result)

    return report


def is_fully_compliant(battery_result: dict) -> bool:
    """
    A battery is fully compliant if every CHECKED material passes.
    "not_applicable" materials are ignored - they don't count against it.
    """
    checked = [
        m for m in battery_result["2031_thresholds"].values()
        if m["status"] == "checked"
    ]
    return all(m["compliant"] for m in checked)


if __name__ == "__main__":
    results = run_compliance_report("../data/battery_passports.json")

    total = len(results)
    fully_compliant = sum(1 for r in results if is_fully_compliant(r))

    print(f"Checked {total} batteries against 2031 recycled-content thresholds.")
    print(f"Fully compliant: {fully_compliant} ({fully_compliant/total*100:.1f}%)")
    print(f"Non-compliant: {total - fully_compliant}")

    with open("../data/compliance_report.json", "w") as f:
        json.dump(results, f, indent=2)
    print("Full report saved to data/compliance_report.json")