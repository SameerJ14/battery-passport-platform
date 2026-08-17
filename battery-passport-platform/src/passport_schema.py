"""
passport_schema.py

Defines the structure of a Battery Passport, based on the four
data categories required by EU Battery Regulation 2023/1542, Article 77.
"""

from dataclasses import dataclass, field
from typing import List, Optional


@dataclass
class Identity:
    battery_id: str
    model_name: str
    manufacturer: str
    manufacture_date: str
    manufacture_location: str
    batch_number: str
    vehicle_types_compatible: List[str] = field(default_factory=list)


@dataclass
class TechnicalSpecs:
    chemistry: str
    nominal_voltage: float
    nominal_energy_capacity_kWh: float
    min_voltage: float
    max_voltage: float
    rated_power_kW: float
    expected_cycle_life: int
    operating_temp_range_C: List[float] = field(default_factory=lambda: [-20.0, 45.0])


@dataclass
class Sustainability:
    carbon_footprint_kgCO2_per_kWh: float
    carbon_footprint_calc_stage: str
    recycled_content_pct: dict
    due_diligence_verified: bool
    due_diligence_report_ref: Optional[str] = None


@dataclass
class Lifecycle:
    state_of_health_pct: float
    last_soh_update: str
    cycle_count_actual: int
    second_life_suitable: bool
    end_of_life_status: str
    dismantling_instructions_ref: str

    def __post_init__(self):
        allowed_statuses = {"in_use", "second_life", "recycled"}
        if self.end_of_life_status not in allowed_statuses:
            raise ValueError(
                f"end_of_life_status must be one of {allowed_statuses}, "
                f"got '{self.end_of_life_status}'"
            )


@dataclass
class BatteryPassport:
    identity: Identity
    technical_specs: TechnicalSpecs
    sustainability: Sustainability
    lifecycle: Lifecycle