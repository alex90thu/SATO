# Electricity estimates from scheduled equipment occupancy

Run from the repository root with Python 3.10 or later.

    python paper/node_energy/recalculate.py

The script reads the schedules for Figure 3a and 3b from setup_work_orders.csv, matches them to the public setup registry and checks the recorded equipment assignments in node_mapping.csv. The schedule IDs are synthetic case identifiers. Power ratings come from ../inputs/power.json. Each matched intermittent load starts at the beginning of its node and runs for the recorded equipment occupancy.

The continuous-load scenarios include refrigeration and, in a separate scenario, one 2.2 kW temperature and humidity chamber as a proxy for incubation. The actual incubator, aeration pump, heating tape, and controller have no separately matched ratings in this analysis. The comparison reports costs over each setup window and, for scenarios with continuous load, over a common 173 h window.

The model applies the clock-based rates in ../tariff.py to ordinary weekdays and weekends and normalizes the flat-period rate to CNY 1/kWh. Run with assertions enabled. Generated results go to paper/results/node_energy/. The checked-in comparison.csv and tariff_breakdown.csv are the archived outputs for this scenario.
