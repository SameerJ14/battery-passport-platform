"""
generate_data.py

Creates a batch of realistic synthetic (fake but believable) battery
passports using random values within real-world ranges, and saves
them as a JSON file in the data/ folder.
"""

import json
import random
from dataclasses import asdict
from passport_schema import BatteryPassport, Identity, TechnicalSpecs, Sustainability, Lifecycle

random.seed(42)  # keeps results the same every time we run this, for consistency

CHEMISTRIES = ["NMC", "LFP", "NCA"]
MANUFACTURERS = ["ExampleCorp GmbH", "VoltWerk AG", "CellTech Berlin"]
VEHICLE_MODELS = ["Sedan-EV-2026", "SUV-EV-2026", "Hatchback-EV-2025", "Truck-EV-2026"]
STATUSES = ["in_use", "second_life", "recycled"]


def generate_one_passport(index: int) -> BatteryPassport:
    chemistry = random.choice(CHEMISTRIES)
    cycle_life = 1500 if chemistry == "NMC" else 3000  # LFP/NCA last longer, roughly realistic

    return BatteryPassport(
        identity=Identity(
            battery_id=f"EV-2026-{index:05d}",
            model_name=f"PowerCell {random.choice(['X100','X200','X300'])}",
            manufacturer=random.choice(MANUFACTURERS),
            manufacture_date=f"2026-{random.randint(1,8):02d}-{random.randint(1,28):02d}",
            manufacture_location=random.choice(["Berlin, DE", "Munich, DE", "Wroclaw, PL"]),
            batch_number=f"B-{random.randint(1000,9999)}",
            vehicle_types_compatible=random.sample(VEHICLE_MODELS, k=2),
        ),
        technical_specs=TechnicalSpecs(
            chemistry=chemistry,
            nominal_voltage=round(random.uniform(350, 450), 1),
            nominal_energy_capacity_kWh=round(random.uniform(50, 100), 1),
            min_voltage=300.0,
            max_voltage=450.0,
            rated_power_kW=round(random.uniform(100, 200), 1),
            expected_cycle_life=cycle_life,
        ),
        sustainability=Sustainability(
            carbon_footprint_kgCO2_per_kWh=round(random.uniform(40, 90), 1),
            carbon_footprint_calc_stage="declared_value",
            recycled_content_pct={
                "cobalt": round(random.uniform(0, 20), 1),
                "lithium": round(random.uniform(0, 10), 1),
                "nickel": round(random.uniform(0, 15), 1),
            },
            due_diligence_verified=random.choice([True, True, True, False]),  # mostly True, realistic
            due_diligence_report_ref=f"DD-2026-{random.randint(1000,9999)}",
        ),
        lifecycle=Lifecycle(
            state_of_health_pct=round(random.uniform(70, 100), 1),
            last_soh_update="2026-08-10",
            cycle_count_actual=random.randint(0, cycle_life),
            second_life_suitable=random.choice([True, False]),
            end_of_life_status=random.choices(STATUSES, weights=[80, 15, 5])[0],
            dismantling_instructions_ref=f"DIS-{chemistry}-{random.randint(100,999)}",
        ),
    )


if __name__ == "__main__":
    num_batteries = 300
    all_passports = [generate_one_passport(i) for i in range(1, num_batteries + 1)]

    # asdict() converts our class objects into plain dictionaries so json can save them
    data_as_dicts = [asdict(p) for p in all_passports]

    with open("../data/battery_passports.json", "w") as f:
        json.dump(data_as_dicts, f, indent=2)

    print(f"Generated {num_batteries} synthetic battery passports.")
    print("Saved to data/battery_passports.json")