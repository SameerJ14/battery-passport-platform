"""
fleet_summary.py

Aggregates compliance results across the ENTIRE fleet of batteries,
instead of looking at just one at a time. Reuses the checker functions
we already built - no duplicate logic.
"""

import json
from compliance_checker import check_recycled_content, THRESHOLDS_2031, is_fully_compliant
from carbon_footprint_checker import classify_footprint
from state_of_health_checker import classify_lifecycle_status


def build_fleet_summary(data_path: str) -> dict:
    with open(data_path, "r") as f:
        all_batteries = json.load(f)

    total = len(all_batteries)
    recycled_compliant_count = 0
    carbon_class_counts = {"A - Low footprint": 0, "B - Moderate footprint": 0, "C - High footprint": 0}
    lifecycle_counts = {}
    chemistry_counts = {}

    for battery in all_batteries:
        # Recycled content compliance
        recycled_result = check_recycled_content(battery, THRESHOLDS_2031)
        if is_fully_compliant({"2031_thresholds": recycled_result}):
            recycled_compliant_count += 1

        # Carbon footprint class
        footprint = battery["sustainability"]["carbon_footprint_kgCO2_per_kWh"]
        carbon_class_counts[classify_footprint(footprint)] += 1

        # Lifecycle status
        soh = battery["lifecycle"]["state_of_health_pct"]
        second_life_flag = battery["lifecycle"]["second_life_suitable"]
        status = classify_lifecycle_status(soh, second_life_flag)
        lifecycle_counts[status] = lifecycle_counts.get(status, 0) + 1

        # Chemistry breakdown
        chem = battery["technical_specs"]["chemistry"]
        chemistry_counts[chem] = chemistry_counts.get(chem, 0) + 1

    return {
        "total_batteries": total,
        "recycled_content_compliant": recycled_compliant_count,
        "recycled_content_compliant_pct": round(recycled_compliant_count / total * 100, 1),
        "carbon_footprint_classes": carbon_class_counts,
        "lifecycle_status_breakdown": lifecycle_counts,
        "chemistry_breakdown": chemistry_counts,
    }


if __name__ == "__main__":
    summary = build_fleet_summary("../data/battery_passports.json")
    print(json.dumps(summary, indent=2))