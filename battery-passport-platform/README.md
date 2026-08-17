# Battery Passport & Circular Economy Platform

A working digital battery passport system built to demonstrate compliance with the **EU Battery Regulation (2023/1542)**, Article 77 — the law requiring EV, industrial (>2 kWh), and light means of transport batteries sold in the EU to carry a digital, machine-readable "passport" from **18 February 2027**.

## What this project does

This platform models the full data lifecycle of a battery passport for a synthetic fleet of 300 EV batteries, and checks each one against real regulatory thresholds:

- **Digital passport schema** — structured data model covering identity, technical specs, sustainability, and lifecycle categories, matching the EU regulation's Article 77 requirements.
- **Recycled content compliance checker** — validates each battery against the real 2031 minimum recycled-content thresholds set in Article 8 (cobalt 16%, lithium 6%, nickel 6%), applied only to materials relevant to that battery's actual chemistry.
- **Carbon footprint classifier** — grades each battery's declared carbon footprint (kg CO2 / kWh) into performance bands.
- **State of Health / lifecycle checker** — flags whether a battery is fit for continued EV use, a candidate for second-life reuse (e.g. stationary storage), or due for recycling.
- **Interactive dashboard** — Streamlit app with single-battery lookup and a fleet-wide overview with compliance charts.

## Why this matters

Real EV and battery manufacturers are actively building this exact kind of infrastructure right now, ahead of the February 2027 deadline. Most have not yet solved carbon footprint calculation or supply chain due diligence data collection at scale. This project is a working, simplified model of the compliance and traceability system the regulation demands.

## Tech stack

- Python 3
- Streamlit (dashboard)
- Pandas (data aggregation for charts)
- Synthetic data generation (no real manufacturer data used)

## Project structure