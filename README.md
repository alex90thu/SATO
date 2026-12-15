# SATO: A Scheduling Harness for Turning SOPs into Single-Worker Work Orders

Yanfei Zhang<sup>†</sup>, Tong Zhu<sup>†</sup>, Changhui Lv, Zehua Lu, Jiaqi Shen<sup>&#42;</sup>, Yuming Lu<sup>&#42;</sup>, Ze-Hua Guo<sup>&#42;</sup>

<sup>†</sup> Equal contribution. <sup>&#42;</sup> Corresponding authors.

**arXiv:2612.14434 · Preprint v1 · 9 December 2026**

[Preprint PDF](https://arxiv.org/pdf/2612.14434) · [Read online (HTML)](https://arxiv.org/html/2612.14434v1) · [Manuscript](SATO.md) · [Reproduce the figures](paper/README.md) · [Scheduling harness](benchmark/setup_harness/README.md)

Standard operating procedures describe individual processes, but do not by themselves determine how one worker should allocate setup tasks across batches and shifts. SATO takes reviewer-approved SOP nodes and requested batch counts, offers shift options with feasible continuations, and turns model selections into validated, batch-specific work orders.

![SATO workflow from SOP text and operator review through feasible shift selection to validated work orders](paper/artwork/Figure_1.png)

**Figure 1.** Reviewed SOP nodes and batch counts enter the SATO scheduling harness. The host filters shift options for feasibility, a language model selects an offered option, and the saved selections can be replayed to generate validated work orders.

## Case study

Figure 3 compares whole-batch scheduling with SATO for eleven solid-state fermentation setup batches. With an approved overnight pause after node 14 of workflow C, the same workload fits into five rather than six shifts under an eight-hour shift limit. The electricity comparison is a time-of-use scenario using an assumed continuous equipment load, not a measurement of energy savings.

![Whole-batch reference and SATO schedules for eleven setup batches, with scenario-based electricity costs](paper/artwork/Figure_3.png)

**Figure 3.** Whole-batch reference (a) and checkpoint-based SATO allocation (b), with estimated electricity costs over each schedule's calendar window (c).

## Reproduce the paper

From the repository root, use Python 3.10+ and Poppler `pdftoppm` on `PATH`:

```bash
python -m pip install -r benchmark/setup_harness/requirements-plot.txt
python paper/split_example.py "Inspect the shipping carton and label it."
python paper/reproduce.py
python benchmark/setup_harness/test_replay.py
python -m unittest scheduler.test_single_worker
```

The offline reproduction checks 14 archived tables and requires no API credentials. See [paper reproduction details](paper/README.md) and the [single-worker scheduling harness](benchmark/setup_harness/README.md).

The reviewer response adds two offline calculations. The first compares shift selection policies on the Figure 4 workload. The second estimates electricity use from scheduled equipment occupancy.

```bash
python benchmark/setup_harness/baseline.py
python paper/node_energy/recalculate.py
```

## Repository

Paths below are relative to the repository root. For the source data and calculation behind each figure panel, see the [paper reproduction guide](paper/README.md).

```text
.
├── README.md                          # Project overview, preprint links, and reproduction commands
├── .gitignore                         # Excludes local data, caches, environments, and archives
├── paper/                             # Manuscript figures, tables, and analyses
│   ├── README.md                      # Panel-by-panel inputs, calculations, and provenance
│   ├── .gitignore                     # Excludes generated paper results
│   ├── reproduce.py                   # Rebuilds figures and tables and checks archived table hashes
│   ├── search.py                      # Searches whole-batch and checkpoint schedules for Figure 3
│   ├── merge.py                       # Reproduces the joint-weighing scenario in Figure S1
│   ├── split_example.py               # Converts a controlled English instruction into typed nodes
│   ├── tariff.py                      # Maps city and local time to tariff band and rate
│   ├── tariff_tables.md               # Preprint tariff assumptions and itemized electricity tables
│   ├── artwork/                       # Archived figure layouts included with the release
│   │   ├── Figure_1.png                # SATO pipeline overview
│   │   ├── Figure_2.png                # Setup nodes, timings, typed ports, and operation overlap
│   │   ├── Figure_3.png                # Reference and SATO schedules with the preprint cost panel
│   │   ├── Figure_4.png                # SOP versions and the three recorded model schedules
│   │   └── Figure_S1.png               # Joint-weighing scenario
│   ├── inputs/                        # Archived inputs and checksums for paper reproduction
│   │   ├── ports.json                 # Workflow port types and links used in Figure 2
│   │   ├── power.json                 # Equipment inventory and rated loads
│   │   ├── result_hashes.json         # Expected hashes for the 14 reproduced tables
│   │   ├── source_hashes.json         # Checksums identifying the source export snapshots
│   │   ├── versions.json              # Archived SOP setup definitions and change annotations
│   │   └── workload_candidates.csv    # Eligible one-B batch mixes screened for Figure 3
│   └── node_energy/                   # Equipment occupancy analysis for the revision
│       ├── README.md                  # Recalculation command, inputs, and assumptions
│       ├── recalculate.py             # Prices matched intermittent and continuous loads by minute
│       ├── setup_work_orders.csv     # Scheduled node instances for the two Figure 3 plans
│       ├── node_mapping.csv           # Node-to-equipment matches, occupancy, and power inputs
│       ├── comparison.csv             # Archived four-city energy and cost comparison
│       └── tariff_breakdown.csv       # Archived energy and cost by tariff band and scenario
├── benchmark/                         # Model and selection policy evaluation
│   └── setup_harness/                 # Figure 4 workflows, requests, selections, and replay
│       ├── README.md                  # Input schema and commands for live calls, replay, and plots
│       ├── .gitignore                 # Excludes generated harness results
│       ├── AGENT.md                   # System prompt used for shift selection
│       ├── run.py                     # Builds feasible menus, handles choices, and writes schedules
│       ├── registry.csv               # Reviewed setup nodes with timings and checkpoint eligibility
│       ├── first_shift_messages.json  # Archived message bodies from the first DeepSeek Chat shift
│       ├── call_records.csv           # Settings and token counts for the 15 accepted API responses
│       ├── decisions.json             # Ordered pattern IDs used for offline replay
│       ├── selections.csv             # Archived pattern selections, menu sizes, and token usage
│       ├── reference.csv              # Figure 3b daily labor used for comparison in Figure 4e
│       ├── baseline.py                # Runs deterministic policies and evaluates random selection
│       ├── baseline_results.csv       # Archived selection policy metrics and recorded model results
│       ├── test_replay.py             # Verifies the three recorded schedules offline
│       ├── plot.py                   # Draws Figure 4 from lineage artwork and schedule outputs
│       ├── requirements-plot.txt      # Python plotting dependencies
│       ├── Figure_4.png               # Archived Figure 4 preview for the harness guide
│       ├── lineage.pdf                # Archived SOP lineage panel used by the Figure 4 plotter
│       ├── lineage.svg                # Vector copy of the SOP lineage panel
│       ├── SOP_TO_NODE.md             # Example LLM drafting prompt and operator review guidance
│       └── draft_nodes.json           # Illustrative node JSON for the drafting example
└── scheduler/                         # Shared single-worker scheduling code
    ├── __init__.py                    # Initializes the scheduler package
    ├── single_worker.py               # Schedules setup and derives follow-up collection times
    └── test_single_worker.py          # Checks scheduling behavior and collection time calculations
```

Generated files go to `paper/results/` for paper reproduction, `paper/results/node_energy/` for the revision electricity analysis, and `benchmark/setup_harness/results/` for standalone harness runs.

## Cite this work

Zhang, Y., Zhu, T., Lv, C., Lu, Z., Shen, J., Lu, Y., & Guo, Z.-H. (2026). *SATO: A Scheduling Harness for Turning SOPs into Single-Worker Work Orders*. arXiv:2612.14434. https://arxiv.org/abs/2612.14434
