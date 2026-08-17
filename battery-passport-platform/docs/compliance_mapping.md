# Compliance Mapping — Battery Passport Fields to EU Regulation 2023/1542

This document maps every field in this project's data schema to the specific
article of the EU Battery Regulation (2023/1542) it satisfies. This is the
kind of traceability a real compliance audit would require.

## Category 1: Identity
| Field | Regulation Reference | Requirement |
|---|---|---|
| `battery_id` | Article 77(3) | Unique identifier assigned at individual battery unit level |
| `model_name`, `manufacturer` | Article 77, Annex XIII | Battery model identifier, manufacturer's legal name |
| `manufacture_date`, `manufacture_location` | Annex XIII | Manufacturing date and location |
| `batch_number` | Annex XIII | Batch/serial number tracking |
| `vehicle_types_compatible` | Annex XIII | Vehicle integration data for EV batteries |

## Category 2: Technical Specs
| Field | Regulation Reference | Requirement |
|---|---|---|
| `chemistry` | Annex XIII | Battery chemistry declaration |
| `nominal_voltage`, `min_voltage`, `max_voltage` | Annex XIII | Voltage range specifications |
| `nominal_energy_capacity_kWh` | Annex XIII | Rated energy capacity |
| `rated_power_kW` | Annex XIII | Rated power |
| `expected_cycle_life` | Annex XIII | Expected cycle life at defined conditions |

## Category 3: Sustainability
| Field | Regulation Reference | Requirement |
|---|---|---|
| `carbon_footprint_kgCO2_per_kWh` | Article 7(1) | Carbon footprint declared value, kg CO2e per kWh |
| `carbon_footprint_calc_stage` | Article 7(1)-(3) | Tracks which phase of carbon footprint stringency applies (declared value / performance class / maximum threshold) |
| `recycled_content_pct` | Article 8(1) | Recycled content declaration per material (cobalt, lithium, nickel, lead) |
| `due_diligence_verified`, `due_diligence_report_ref` | Article 48(1) | Supply chain due diligence policy for critical raw materials |

## Category 4: Lifecycle
| Field | Regulation Reference | Requirement |
|---|---|---|
| `state_of_health_pct` | Article 77, Annex XIII | Updatable State of Health data for EV batteries |
| `last_soh_update` | Article 77(3) | Registry version history / data freshness requirement |
| `second_life_suitable` | Recital context (secondary market enablement) | Supports secondary battery market decision-making |
| `end_of_life_status` | Article 77(8) | Passport lifecycle status; passport ceases to exist once battery is recycled |
| `dismantling_instructions_ref` | Annex XIII | End-of-life and dismantling information |

## Compliance Logic Implemented in This Project
1. **Recycled content compliance** (`compliance_checker.py`) — checks each battery's recycled content against the real Article 8 thresholds effective 18 August 2031 (cobalt 16%, lithium 6%, nickel 6%, lead 85%), applied only to materials relevant to that battery's chemistry.
2. **Carbon footprint classification** (`carbon_footprint_checker.py`) — classifies batteries into performance bands, in the spirit of the Article 7(2) "performance class" requirement.
3. **Lifecycle / State of Health assessment** (`state_of_health_checker.py`) — determines whether a battery is fit for continued use, second-life reuse, or recycling, using the updatable SoH data required under Article 77.

## Known Limitations
- This project uses synthetic data, not real supply chain or manufacturer data.
- The carbon footprint "performance class" bands used here are illustrative, not the official methodology (which is defined in a separate implementing act under Article 7 that specifies exact calculation rules).
- The recycled content thresholds implemented are the confirmed 2031 figures; the stricter 2036 thresholds are defined in the codebase but not yet wired into the active compliance check.