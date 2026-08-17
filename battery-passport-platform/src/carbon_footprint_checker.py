"""
carbon_footprint_checker.py

Checks each battery's declared carbon footprint against a benchmark
"good/bad" range for lithium-ion EV batteries, based on published
industry figures. This doesn't check a hard legal limit yet (the EU's
own "maximum threshold" phase isn't in force until 2028-2033, and the
exact number isn't published yet), but classifies batteries into
performance bands - similar in spirit to the "performance class"
requirement (Article 7(2)) mentioned in the regulation.
"""

import json

# Rough industry benchmark bands for lithium-ion EV battery carbon
# footprint, in kg CO2 per kWh of capacity. Lower is better.
def classify_footprint(value_kgco2_per_kwh: float) -> str:
    if value_kgco2_per_kwh < 50:
        return "A - Low footprint"
    elif value_kgco2_per_kwh < 70:
        return "B - Moderate footprint"
    else:
        return "C - High footprint"


def run_carbon_report(data_path: str) -> list:
    with open(data_path, "r") as f:
        all_batteries = json.load(f)

    report = []
    for battery in all_batteries:
        footprint = battery["sustainability"]["carbon_footprint_kgCO2_per_kWh"]
        report.append({
            "battery_id": battery["identity"]["battery_id"],
            "chemistry": battery["technical_specs"]["chemistry"],
            "carbon_footprint_kgCO2_per_kWh": footprint,
            "performance_class": classify_footprint(footprint),
        })

    return report


if __name__ == "__main__":
    results = run_carbon_report("../data/battery_passports.json")

    total = len(results)
    class_counts = {"A - Low footprint": 0, "B - Moderate footprint": 0, "C - High footprint": 0}
    for r in results:
        class_counts[r["performance_class"]] += 1

    print(f"Classified {total} batteries by carbon footprint performance class:")
    for cls, count in class_counts.items():
        print(f"  {cls}: {count} ({count/total*100:.1f}%)")

    with open("../data/carbon_report.json", "w") as f:
        json.dump(results, f, indent=2)
    print("Full report saved to data/carbon_report.json")