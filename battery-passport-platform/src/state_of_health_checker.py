"""
state_of_health_checker.py

Checks each battery's current State of Health (SoH) and classifies it
into a lifecycle recommendation - still fine for EV use, suitable for
second-life reuse, or due for recycling. Based on the general industry
convention that ~80% SoH is roughly where a battery becomes less ideal
for demanding EV use but is often still very usable for stationary
storage (like a home battery), which needs less peak power.
"""

import json


def classify_lifecycle_status(soh_pct: float, second_life_suitable_flag: bool) -> str:
    if soh_pct >= 80:
        return "Healthy - fit for continued EV use"
    elif soh_pct >= 60:
        if second_life_suitable_flag:
            return "Degraded - recommend second-life reuse"
        else:
            return "Degraded - flagged unsuitable for second life, recommend inspection"
    else:
        return "End of life - recommend recycling"


def run_lifecycle_report(data_path: str) -> list:
    with open(data_path, "r") as f:
        all_batteries = json.load(f)

    report = []
    for battery in all_batteries:
        soh = battery["lifecycle"]["state_of_health_pct"]
        second_life_flag = battery["lifecycle"]["second_life_suitable"]
        current_status = battery["lifecycle"]["end_of_life_status"]

        recommendation = classify_lifecycle_status(soh, second_life_flag)

        report.append({
            "battery_id": battery["identity"]["battery_id"],
            "chemistry": battery["technical_specs"]["chemistry"],
            "state_of_health_pct": soh,
            "current_recorded_status": current_status,
            "recommended_action": recommendation,
        })

    return report


if __name__ == "__main__":
    results = run_lifecycle_report("../data/battery_passports.json")

    total = len(results)
    action_counts = {}
    for r in results:
        action = r["recommended_action"]
        action_counts[action] = action_counts.get(action, 0) + 1
        # .get(action, 0) means: look up the current count for this action,
        # or start at 0 if we haven't seen this action before

    print(f"Assessed {total} batteries for lifecycle status:")
    for action, count in action_counts.items():
        print(f"  {action}: {count} ({count/total*100:.1f}%)")

    with open("../data/lifecycle_report.json", "w") as f:
        json.dump(results, f, indent=2)
    print("Full report saved to data/lifecycle_report.json")