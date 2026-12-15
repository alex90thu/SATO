# SATO: Scheduling SOPs as Work Orders and Assessing Their Energy Use

Yanfei Zhang<sup>1,†</sup>, Tong Zhu<sup>2,†</sup>, Changhui Lv<sup>1</sup>, Zehua Lu<sup>1</sup>, Jiaqi Shen<sup>1,*</sup>, Yuming Lu<sup>1,2,*</sup> and Ze-Hua Guo<sup>1,*</sup>

<sup>1</sup> School of Agriculture and Biology, Shanghai Jiao Tong University, Shanghai, China

<sup>2</sup> College of Life Sciences, South China Agricultural University, Guangzhou, China

<sup>†</sup> Yanfei Zhang and Tong Zhu contributed equally to this work.

<sup>*</sup> Correspondence may be addressed to Jiaqi Shen (shenjiaqi@sjtu.edu.cn), Yuming Lu (luymin@sjtu.edu.cn) or Ze-Hua Guo (sjtu15364534609@sjtu.edu.cn).

Yanfei Zhang (2021zx@sjtu.edu.cn), Tong Zhu (zhutong1@stu.scau.edu.cn), Changhui Lv (l2490192033@sjtu.edu.cn), Zehua Lu (1124lu@sjtu.edu.cn)

## Abstract

Time-of-use electricity tariffs price the same kilowatt-hour differently across peak, flat and valley periods to guide load from peak to valley hours, easing grid stress and absorbing more renewable generation. A schedule that avoids peak and weekend hours therefore lowers the electricity cost attributed to the scheduled work. Standard operating procedures (SOPs) describe individual processes, but assigning work across batches requires decisions about when a worker can switch tasks and where each batch can safely pause. In this work, we developed <u>S</u>OPs through <u>A</u>I <u>T</u>o <u>O</u>rders (SATO), a scheduling harness for general-purpose large language models that assigns one worker's setup phase across batches and assesses the energy implications of alternative schedules. From reviewed SOP nodes and requested batch counts, the harness identifies shift options that preserve a feasible continuation, then translates model selections into batch-specific work orders. We evaluated SATO in a computational case study of setup work assigned to one employee, using solid-state fermentation setup as an example. We scheduled eleven batches comprising 241 setup node instances and 37 h 40 min of hands-on labor. We generated setup work orders for one employee and used each batch's scheduled culture start to anchor its separate collection timetable. Under an eight-hour shift limit, allowing an overnight pause after node 14 of C reduced the modeled schedule from six shifts to five, with three C batches using that checkpoint. Finishing before the weekend also shortened the electricity accounting window from 173 h to 103 h 40 min. Under a scenario with continuous refrigeration and temperature control, the shorter window reduced the modeled electricity cost attributed to the same eleven setups by about 40%, from CNY 666.52–746.11 to CNY 406.67–450.88 across four city tariff scenarios. With a nine-hour elapsed-shift limit, the harness generated a five-shift allocation for the same workload from one recorded run per endpoint, using the pattern IDs selected by DeepSeek in standard and reasoning modes and by Qwen. The published harness reproduces each recorded schedule and its Gantt chart offline from the reviewed node registry and five model selections.

## 1. Introduction

Time-of-use electricity tariffs are widely used in China to guide consumption toward valley hours. The national time-of-use pricing policy [16] sets peak, flat and valley prices to encourage peak shaving and valley filling: because electricity is difficult to store at scale, shifting load away from peak hours eases grid stress and absorbs more wind and solar generation. Energy-efficient production scheduling has been studied in manufacturing [17, 18], and computing–electricity coordination policies extend the same logic to schedulable computing workloads. The same principle applies to laboratory work: a schedule that finishes before the weekend, or that avoids peak and sharp-peak hours, reduces the electricity cost attributed to the scheduled work even when the work itself is unchanged, which makes electricity cost a quantifiable, schedule-sensitive indicator of energy use. Standard operating procedures (SOPs) encode the actions, materials and conditions required to carry out a process. Turning these instructions into daily work orders also requires decisions about task boundaries, resource availability, permissible interruptions and material handovers. When several workflows share operators and equipment, planners must coordinate these requirements across batches while preserving the sequence and provenance of each operation. A workflow graph can make these decisions explicit by linking each task to its source instruction, materials and scheduling constraints.

Resource-constrained project scheduling provides a framework for activities linked by precedence and competing for limited resources [1]. Applying this framework to prose SOPs requires planners to record active labor, equipment occupancy, process-dependent timing and allowable pause points. Industrial work-order research offers two useful points of comparison. Sexton et al. [2] benchmark keyword extraction from maintenance work orders, and Navinchandran et al. [3] connect concepts in maintenance records to operational indicators. Both take existing work orders as input. In the present prototype the work order is an output, assembled prospectively from a schedule. Funk et al. [4] study how workers receive and use in-situ assembly instructions. Our evaluation concerns how instructions are assigned to shifts and linked back to their SOP and material inputs.

Process extraction from prose predates LLMs. Friedrich et al. [5] generate process models from natural-language descriptions, and PET supplies annotated activities, actors, gateways and flows for evaluating extraction [6]. Kourani et al. [7] use LLMs to generate process models and handle invalid outputs. In the laboratory domain, LabOP already supports executable protocol representations, provenance and human-readable protocols [8]. The LabCompiler preprint also describes translation of imperfect protocols into coordinated human and machine workflows [9]. These precedents cover much of the representation and extraction pipeline.

SATO shares representation goals with these precedents but targets a different decision. LabOP [8] specifies executable protocols with provenance and human-readable rendering, and LabCompiler [9] compiles imperfect protocols into coordinated human and machine workflows; neither assigns one worker's setup phase to shifts and batches under an elapsed-shift limit, and neither records per-shift model selections for offline replay. SATO's harness adds three capabilities in addition to the reviewed node registry: (i) a feasibility-checked menu of shift patterns, (ii) recorded, replayable model selections, and (iii) batch-specific work orders and collection clocks. The representation and extraction steps are reused from the precedents rather than re-implemented, and the harness is evaluated on scheduling rather than extraction accuracy.

The remaining challenge is to connect extracted process structure to cross-workflow allocation and operator-facing instructions while preserving task provenance and material dependencies. In this work, we developed a workflow named <u>S</u>OPs through <u>A</u>I <u>T</u>o <u>O</u>rders (SATO), linking SOP text, reviewed function units, typed workflow graphs, single-worker setup schedules and daily work orders. The workflow graph links each node to its source instruction. When that node is scheduled, its work order records the batch run and the individual task assignment. Version records identify changes to workflow units. Domain-specific objects, actions, resources and process rules enter through a node library and structured workflow data. Solid-state fermentation (SSF) serves as an application example for evaluating workflow composition and model-assisted scheduling [10]. Its manual operations, equipment cycles and timed observations exercise the pipeline’s scheduling and traceability requirements.

We evaluate the setup workload of a single employee. The endpoint is the start of culture for each batch. The resulting timestamp anchors a separate timetable for a collection worker. This distinction allows the same setup workload to be compared across allocations even when the cultures mature on different days.

We ask whether a fixed setup workload can be completed in fewer shifts and how that scheduling change affects the amount and timing of electricity use. We distinguish intermittent equipment use during scheduled operations from continuous loads that maintain process conditions between shifts. We report electricity in kWh by tariff period and use time-of-use charges to characterize the timing of consumption. This analysis connects the scheduling decisions to energy use while holding the setup workload fixed.

## 2. Materials and methods

### 2.1. From SOP text to operator work orders

Figure 1 distinguishes SOP preparation from the scheduling harness evaluated in this study. During preparation, an LLM can draft actions, typed ports and links from SOP text. An operator reviews the nodes and supplies timing estimates and permissible overnight checkpoints. The harness takes the reviewed node registry and requested batch counts as input. For each shift, the host enumerates patterns that satisfy the current constraints and admit a feasible continuation through the end of the week. The model selects one offered pattern ID. The host records the choice and carries unfinished batches into the next shift. After the last selection, it expands the plan into batch-specific node executions and validates the complete schedule.

We provide an executable SOP-to-node example in `paper/split_example.py` at the cited repository revision [10]. It converts a controlled English packaging instruction into action nodes with source spans, typed inputs and outputs and a dependency link; running `paper/reproduce.py` regenerates the example graph. The repository also provides an LLM drafting prompt and operator review guidance in `benchmark/setup_harness/SOP_TO_NODE.md`, together with the illustrative node JSON. The archived identifiers accompanying Figure 2a link the illustrated nodes to their source tasks, objects and methods.

![Reviewed SOP nodes enter the SATO scheduling harness, where a host filters shift options and a language model selects one per shift](paper/artwork/Figure_1.png)

**Figure 1. SOP preparation and offline reproduction of SATO work orders from reviewed nodes and recorded shift selections.** The upper row shows how source instructions can be prepared for operator review. Within the harness, each shift selection updates the remaining workload and any batch due to resume. Recorded selections can be replayed offline through the same scheduling checks. The resulting node-level table supplies the work orders and Gantt chart. Each batch's scheduled culture-start time anchors a separate collection timetable.

Following ComfyUI's graph design, we represent each operation as a workflow node that can declare typed inputs and outputs and link to other nodes. In SATO, a source task is an entry in the original SOP identified by a task ID, and a source task can yield several setup nodes within the setup phase. When a setup node is assigned to a specific batch, the corresponding work-order entry is counted as a setup node instance; zero-duration nodes are included in these counts. A node names the material types it accepts and produces, and in an SOP graph each occurrence of a node records its source instruction, material group and timing parameters. An output can feed an input of a compatible type. The batch run, producing task, output port and item number together identify the particular material to collect. Separate links record steps that must occur in sequence even when no material passes between them. This representation aligns with object-centric process intelligence [14]: the material produced by a node is identified by its batch run, producing task, output port and item number rather than by a single case identifier, so one material object can be traced across several setup node instances through the typed ports that name the object types a node consumes and produces.

Each work-order entry identifies its batch, scheduled interval and source unit. A joint assignment retains an execution identifier for each contributing batch, allowing the batches to follow separate downstream instructions. The final setup entry records culture start and initiates the collection clock.

### 2.2. Case data, scheduling rules and reference allocation

We designated the three base SOPs A, B and C. For each, we extracted setup from the reviewed v1.0 workflow from the first preparation task through culture start. A ends when the inoculated plates enter the incubator (source tasks 1001–1008). B ends when that day's five inoculated treatment groups enter the incubator (6001–6006). C ends when the operator records the start of fermentation after vessel preparation and equipment startup (3001–3010). We retained zero-duration setup nodes, counted nodes by their registered duration and tallied setup nodes with external inputs, links from earlier setup nodes and declared outputs. We calculated overlap using distinct operation classes.

During node annotation, operators assigned each node a planning duration that included a 1–2 min allowance above the expected execution time. We used these buffered durations for both the whole-batch reference and the checkpoint-based schedule. Each setup node reserved a single employee timeline for the greater of its registered labor and equipment times, and the shift capacity checks therefore used the full time reserved for each node. Hands-on time was tallied separately from that reservation. Each node remained intact. Work could switch to another ready batch between nodes, with an ordinary within-shift pause of at most four hours. In the reference schedule, each setup began and ended within one shift. Preparation and handling of separate samples retained their individual work records. Culture time, harvest and subsequent assays fell outside the setup allocation.

We selected a case that distinguishes the two scheduling rules under the same workload. With one B batch and at least one batch each of A and C, we searched for workloads that fit within five eight-hour shifts with checkpoint decomposition but did not fit within five shifts when setups remained intact. Among the eligible workloads, we selected the one with the largest registered hands-on labor. All batches were available at the start of the week. The timing inputs were operator-entered estimates.

A dynamic program enumerated feasible shift contents by remaining batch counts. The reference could order whole batches freely. SATO could additionally divide C after node 14 into consecutive segments of 140 and 50 min, with the second segment assigned to the next working shift. All nodes remained intact, and neither allocation merged operations. We checked each batch’s node count, execution order and the eight-hour limit. The search returned a feasible five-shift allocation without optimizing Friday's finish time.

The setup work orders concerned one employee, and each batch's setup ended at culture start. For each allocation, those culture-start timestamps served only as anchors for a separate sample-collection timetable; collection did not constrain the setup schedule. For planning purposes, the timetable listed a collection at 24, 48, ... h after culture start (the same clock time each day), including weekends, up to a 10 d (240 h) horizon. The series ended at the source-defined endpoint where one existed: 58 h for A (culture endpoint) and 7 d (168 h) for B (harvest). Within this horizon, C specified sampling records at 5 d and 10 d but no final endpoint, so its timetable covered the full 10 d horizon. When a source-defined harvest or sampling milestone coincided with a scheduled 24 h collection, the event was listed once with both labels.

### 2.3. Electricity and cost estimation

The modeled calendar began at 08:00 on Monday 7 December 2026. We linked each scheduled setup node to its recorded equipment occupancy and, where identifiable, to the equipment power inventory (Supplementary Table S1). Intermittent device use was modeled from the start of the corresponding node for its recorded equipment occupancy, with the local time-of-use rate applied minute by minute. In a separate scenario, two refrigerators, an ultra-low-temperature freezer and one temperature and humidity chamber contributed a continuous load of approximately 4.10 kW, including nights and weekends; the chamber's 2.2 kW rating served as a proxy for the incubation equipment (the calculated totals cover only the matched devices and the explicitly assumed continuous load). For each city we applied the published time-of-use periods and energy-rate ratios in Supplementary Table S2, with the flat-period rate normalized to CNY 1.00/kWh; weekend hours were priced at the same weekday rates, which follows directly from the cited documents rather than from a separate assumption. Supplementary Table S3 reports the modeled totals and cost differences by city. Figure 3c shows the shares of modeled electricity use and cost by tariff band. Costs were evaluated after the schedules were fixed, so no schedule was optimized against the tariffs.

### 2.4. SOP version comparisons and model-assisted shift selection

We compared seven SOP versions within their families. Within each family, the preceding version in the reconstructed chain served as the comparison parent (Figure 4a). For each version, we counted the workflow nodes whose task IDs fell within its registered setup range. A v1.1 covers two experimental arms (culture-dish and solid-flask preparation) and has two setup ranges (tasks 2001–2007 and 2017–2022); the other non-base versions use 4001–4007 (A v1.2), 5001–5007 (A v1.2-M) and 7001–7006 (B v1.1), while the base versions use 1001–1008 (A v1.0), 6001–6006 (B v1.0) and 3001–3010 (C v1.0). Node counts describe setup scope at the registered granularity, not duration. Figure 4a reports the archived added/replaced and removed/replaced node counts between successive versions.

The three model endpoints (DeepSeek Chat, DeepSeek Reasoner and Qwen3.8-27B) received the same eleven-setup workload as Figure 3b (3 A, 1 B, 7 C), not the Figure 3b schedule. The harness read each ordered setup node's registered duration (its elapsed occupancy of the employee timeline) and hands-on labor time from the reviewed registry. It permitted an overnight handover after node 14 of C and accepted only complete plans with at least one split. For this workload, a split is unavoidable in five shifts: no 540 min shift can hold three whole setups (3 × 190 = 570 min), so five shifts can hold at most ten whole setups. The at-least-one-split condition therefore excluded no feasible five-shift plan. The host offered only shift patterns with 7–9 h of hands-on work and at most 9 h elapsed; weekly hands-on labor was capped at 40 h. The 9 h elapsed limit is looser than the 8 h limit in Figure 3.

Shanghai Jiao Tong University (SJTU) provided the LLM service for the interface test through its [Zhiyuan No. 1 (Reaching the Future No. 1)](https://aic.sjtu.edu.cn/home?currentMenu=intro) platform. The platform lists DeepSeek V4 Flash in standard mode (`deepseek-chat`) and reasoning mode (`deepseek-reasoner`), and Qwen3.8-27B (`qwen3.8-27b`). We used these endpoint aliases as documented in the [SJTU API guide](https://apps.hpc.sjtu.edu.cn/posts/claw-guide-sjtu-api).

For each shift the host enumerated patterns and checked remaining demand, outstanding tails and the existence of a feasible continuation. The menu gave the number of new overnight splits, hands-on minutes and elapsed minutes for each candidate. The model chose one pattern. The host assigned batch identifiers, expanded the five choices into individual nodes, verified coverage and order, and generated the Gantt chart from the node table. All three endpoints used the same scheduling instructions and one workload. For Figure 4 we retained one complete live run per endpoint on 3 December 2026 (Shanghai time), with five successive choices in each run. Each request omitted temperature and top_p, leaving their effective values to the service. Chat and Qwen used a 3,500-token completion limit with no reasoning-effort override. In an earlier development run, Reasoner returned three length-limited responses at the first shift (3,500 completion tokens each). The published Reasoner run used a 16,000-token limit per request and low reasoning effort. The nonstreaming responses recorded API timestamps; for the streamed Reasoner run, the access date comes from the local trace file. The five recorded selections per endpoint are reproduced offline from the release, and the per-response metadata is archived in call_records.csv (Supplementary Table S6).

We evaluated three offline selection policies on the Figure 4 workload using the same feasibility checks and nine-hour shift limit. The first selected the first offered pattern. The greedy policy minimized new overnight splits in the current shift, then minimized the absolute difference between current-shift labor and 452 min, the weekly daily mean; the lowest pattern ID resolved any remaining tie. The random policy selected uniformly among the feasible options at each shift, and we computed its expected outcomes by weighting all 188 feasible five-shift sequences by their probabilities under this policy. The outcome measures were total overnight splits, peak daily labor, and mean absolute deviation of daily labor from 452 min.

### 2.5. Formal statement and the host algorithm

The weekly allocation is a single-resource (one employee timeline) scheduling problem with precedence and a per-shift elapsed-time limit. For the fixed workload in Figure 3, the objective is to minimize the number of shifts required to finish all setup work. The search state (a, b, c, p, d) records the numbers of unstarted A, B and C batches, the number of C tails carried over from the previous shift, and the number of remaining shifts; each shift starts with all p pending tails. The decision (x, y, z, q) gives the numbers of whole A, B and C setups and new C heads, with all counts nonnegative integers, x ≤ a, y ≤ b and z + q ≤ c. A setup job has a registered duration of 220, 300 or 190 min, and family C carries a reviewed overnight checkpoint that partitions it into a head H (nodes 1–14, 140 min) and a tail T (nodes 15–19, 50 min). A nonempty shift satisfies 0 < 50p + 220x + 300y + 190z + 140q ≤ 480 min; the whole-batch reference fixes q = 0. The next state is (a − x, b − y, c − z − q, q, d − 1), and a week is feasible when every job appears exactly once across at most five shifts.

The host does not optimize; it enumerates and filters. The deterministic search tries admissible combinations in descending order of elapsed work, favoring fewer new splits when elapsed times tie, backtracks when the remaining work cannot be completed, and caches the result for each state. For a fixed split policy, at most N = (A + 1)(B + 1)(C + 1)²(D + 1) states can be visited for initial counts A, B and C and a shift limit D; with at most M candidate combinations enumerated per state, the implementation takes O(NM log(M + 1)) time, including sorting. The model sees only the admissible menu for the current shift and returns one pattern ID. For the workload of three A, one B and seven C batches, the whole-batch schedule attains a six-shift lower bound; checkpoint decomposition achieves five shifts, and four 480 min shifts cannot accommodate 2,290 min of setup work.

```
Algorithm 1. Solve(a, b, c, p, days, split)
  if a + b + c + p = 0: return ()
  if days = 0 or 220a + 300b + 190c + 50p > 480 · days: return None
  options ← ∅
  for each (x, y, z, q) with x ≤ min(2, a), y ≤ b, z ≤ min(2, c),
      and q ≤ min(3, c) if split else q = 0:
      t ← 50p + 220x + 300y + 190z + 140q
      if 0 < t ≤ 480 and z + q ≤ c:
          append (t, −q, x, y, z, q) to options
  for each (t, ·, x, y, z, q) in options sorted by (t, −q) descending:
      tail ← Solve(a − x, b − y, c − z − q, q, days − 1, split)
      if tail ≠ None: return ((p, x, y, z, q, t),) + tail
  return None
```

Because every offered pattern already admits a feasible completion, any legal selection yields a valid five-shift schedule; the host guarantees feasibility, and the language model selects among the offered patterns (Section 3.5).

## 3. Results and discussion

### 3.1. Structure and duration of setup

Workflows A, B and C contained 8, 6 and 10 source tasks, yielding 26, 30 and 19 setup nodes, respectively; across the three workflows, 24 source tasks yielded 75 setup nodes (Figure 2). A occupied 220 min across its 26 setup nodes, B occupied 300 min across 30, and C occupied 190 min across 19. Their registered hands-on times were 210, 300 and 190 min, respectively. A included zero-duration records for transfer into the incubator and commencement of timing. Four operation classes appeared in all three workflows. Individual definitions still carried the object and material links for their own batch. The workload of three A batches, one B batch and seven C batches comprised 3 × 26 + 1 × 30 + 7 × 19 = 241 setup node instances, and both schedules contained the same 241 instances.

![Setup boundaries, spans, ports and operation overlap](paper/artwork/Figure_2.png)

**Figure 2. From source text to setup assignments.** (a) Example of SOP decomposition. (b) Per-batch elapsed setup time on one employee timeline. Thin boundaries mark individual positive-duration setup nodes. (c) Number of setup nodes by registered duration. (d) Setup nodes with an external input, a linked setup input or a declared output. Categories can overlap. (e) Exclusive intersections of setup operation classes. Dots indicate the participating base workflows.

### 3.2. Weekly setup allocation and handover

The selected workload contained three A batches, one B batch and seven C batches. B requires five hours and leaves only three hours in its shift. The shortest whole setup, C, requires 3 h 10 min, so B occupies a shift alone. At most two whole batches fit in any other shift. The ten remaining batches therefore require at least five further shifts. Figure 3a attains this six-shift lower bound.

In Figure 3b, C2 and C3 reach their approved pause point on Monday and finish on Tuesday. The schedule assigns the first 2 h 20 min of C6 after B1 on Thursday and the remaining 50 min on Friday. These three overnight pauses preserve all 241 setup node instances. Both allocations reserve 38 h 10 min, including 37 h 40 min of hands-on labor (Table 1). The collection clock starts after the final segment of each setup.

**Table 1.** Fixed workload with whole-batch and checkpoint-based allocation.

| Metric | Whole-batch reference | SATO |
|---|---:|---:|
| Setups scheduled (A / B / C) | 3 / 1 / 7 | 3 / 1 / 7 |
| Setup node instances | 241 | 241 |
| Reserved setup time | 38 h 10 min | 38 h 10 min |
| Registered hands-on labor | 37 h 40 min | 37 h 40 min |
| Working shifts used | 6 | 5 |
| Last culture start | Following Monday 13:00 | Friday 15:40 |
| Calendar window | 173 h | 103 h 40 min |

![Reference and SATO shift schedules for eleven setups, with paired electricity-cost rings for four cities](paper/artwork/Figure_3.png)

**Figure 3. Setup schedules and estimated electricity costs for the same eleven batches.** In the two schedules, each row is one working shift and the horizontal axis gives hours since 08:00. Bar labels identify individual batches: the letter identifies the SOP and the number identifies the batch within that SOP (e.g., C2 is the second batch of C). **(a)** In the reference schedule each bar is a complete, uninterrupted setup. The sixth shift falls on the following Monday. **(b)** SATO allows an overnight pause after node 14 of C. For example, C2a covers nodes 1–14 on Monday and C2b covers nodes 15–19 of the same batch on Tuesday. C3 and C6 use the same convention. All eleven setups finish by Friday. Both schedules retain a separate work-order entry for each setup node instance. **(c)** Each city has two rings side by side: reference on the left and SATO on the right. For each allocation, the outer band gives the share of electricity use and the inner band the share of cost in peak (dark violet), flat (blue) and valley (pale rose) periods. Centers give estimated total cost in CNY, rounded to the nearest yuan. Δ below each pair is reference cost minus SATO cost, calculated before rounding.

### 3.3. Electricity costs over the allocation window

Both allocations start at 08:00 on Monday. SATO finishes at 15:40 on Friday, while the whole-batch reference needs a sixth shift and finishes at 13:00 the following Monday; the 69 h 20 min difference includes the intervening weekend. We applied the time-of-use tariffs from the start of the first setup to the completion of the last in each schedule, so the reference window included a weekend while SATO completed the same workload on Friday.

The two matched intermittent devices (precision balance and clean bench; Supplementary Table S1) used 0.987 kWh under either schedule; their charge differed by only CNY 0.013–0.016 (reported as 0.01–0.02) because the same operations fell in different tariff periods. Adding the assumed 4.10 kW continuous load (refrigeration and the temperature-control chamber proxy; Supplementary Table S1) from Monday 08:00 until setup completion gave 709.98 kWh for the 173 h reference window and 425.84 kWh for the 103 h 40 min SATO window. The roughly 284 kWh gap is the continuous load running during the extra 69 h 20 min, including the weekend. Attributed cost differences ranged from CNY 259.85 to 295.96 across the four cities (Supplementary Table S3): for example, CNY 745.19 versus 449.23 in Beijing. Over a common 173 h window, both schedules use the same 709.98 kWh and incur the same continuous-load charge within each city; only the CNY 0.01–0.02 intermittent-device difference remains. These estimates therefore price the setup allocation window under the assumption that the continuous load accrues until setup completion. The setup-window scenario does not include electricity use after setup completion, and these totals are modeled attributions rather than measured facility costs.

### 3.4. SOP version comparisons and model-assisted shift selection

Across the seven versions, the registered setup-node counts were 26, 56, 26 and 25 for A v1.0, A v1.1, A v1.2 and A v1.2-M; 30 and 32 for B v1.0 and B v1.1; and 19 for C v1.0 (Figure 4a). A v1.1, the two-arm version, had the largest count (56).

![SOP revision history, three model-assisted schedules and daily labor compared with Figure 3b](paper/artwork/Figure_4.png)

**Figure 4. Archived SOP version comparisons and model-assisted schedules generated with the SATO harness. (a)** Arrows link each SOP version to its comparison parent. Red numbers count child units added or replaced (+) and parent units removed or replaced (−). **(b–d)** The SATO host generated five-shift schedules for the same eleven batches from the shift-pattern IDs selected by DeepSeek Chat (b), DeepSeek Reasoner (c), and Qwen3.8-27B (d). Each bar shows an uninterrupted sequence of setup nodes. Letters A–C denote SOP families and numbers identify individual batches. For example, C2a and C2b denote nodes 1–14 and 15–19 of batch C2 on successive working days. **(e)** Daily hands-on labor calculated from the assigned nodes. The Figure 3b schedule allowed up to 8 elapsed hours per shift and the three model-assisted schedules allowed up to 9.

Figure 4 uses the same workload without supplying the reference schedule to the models. Under the nine-hour elapsed-shift limit, the host used the pattern IDs selected by each endpoint to assemble a five-shift schedule for all eleven batches. The harness converted each endpoint's shift selections into batch-specific setup work orders for the specified workload and timing inputs.

Each of the three recorded runs scheduled the eleven requested batches in five shifts. Across the five responses, Chat used 35 completion tokens, Qwen used 37 and Reasoner used 9,601, including 9,523 reported reasoning tokens. All 15 responses ended with the stop status (Supplementary Table S6). Each schedule accounted for the same 241 setup node instances and 37 h 40 min of hands-on labor as Figure 3b. The allocations differed in where the worker stopped overnight. DeepSeek Chat split five batches, while DeepSeek Reasoner, Qwen and the Figure 3b schedule each split three. Reasoner and Qwen exchanged their Monday and Tuesday assignments and selected identical patterns from Wednesday onward (Figure 4c,d). Peak daily labor was 8 h 20 min for Chat, 8 h 10 min for Reasoner and Qwen, and 8 h for Figure 3b (Figure 4e). Offline replay of the five recorded selections per endpoint reconstructed each node-level schedule from the reviewed registry and passed the coverage, shift-length and weekly labor checks [10].

### 3.5. Discussion

Kourani et al. [7] generated process models from text, and Li et al. [9] compiled laboratory protocols into coordinated human and machine workflows. For operator scheduling, a further decision is which source event ends one worker's assignment and starts the next worker's clock. We used incubator transfer or the recorded start of fermentation as the culture-start event that anchors each batch's collection timetable. A five-group batch can have several material identifiers and one culture-start timestamp.

With the same employee and workload, the benefit of decomposition depends on whether a batch fits in the unused part of a shift. B1 leaves three hours on Thursday. An entire C batch exceeds that space by ten minutes, while its approved first segment fits with forty minutes to spare. The effect requires neither faster work nor a batching discount.

We tested five-shift feasibility after increasing or decreasing the registered duration of C and after increasing the duration of B (Supplementary Table S5). The dynamic program found no feasible five-shift checkpoint schedule when C's registered duration increased from 190 to 200 min (+5.3%) or when B's duration increased from 300 to 345 min (+15%). At a C duration of 171 min (−10%), the checkpoint plan remained feasible in five shifts and the whole-batch reference remained infeasible in five shifts. The five-shift result depends on the registered durations used for this workload and the checkpoint used for C.

A separate sensitivity analysis held the shift assignments in Figure 3b fixed and allowed matching ingredient weighings from identical C recipes to share an appointment (Supplementary Figure S1a). For n identical weighings of individual duration t, we modeled the total duration as n × t × 0.9^(n−1), using 0.90 as the assumed factor for joint weighing and associated handling. The reported time differences therefore apply to the assumed factor and the fixed Figure 3b shift assignments. With the Figure 3b shift assignments held fixed, the modeled pairwise weighing scenario reduced weekly hands-on time by 20 min (Supplementary Figure S1b). In the modeled scenario allowing up to three batches per weighing appointment, the estimated saving was 38.5 min. Five three-batch weighings on Monday accounted for 28.5 min, and five pairs on Tuesday accounted for 10 min. The released time fell early in the week. With the remaining assignments fixed, the last setup still finished on Friday at 15:40, so the electricity attribution in Figure 3c was unchanged.

The electricity result follows from the same endpoint, and it admits two distinct readings. The first is accounting: the whole-batch reference window includes Saturday and Sunday, both with zero scheduled setup work. The model attributes the assumed continuous-load charge to those weekend hours in the reference, while the SATO accounting window ends on Friday. In solid-state fermentation, equipment can continue to maintain process conditions during unstaffed hours; when both schedules are evaluated over the same 173 h interval, the continuous loads incur identical charges within each city, and the remaining difference comes from the tariff periods in which matched intermittent devices were used. The reported figures are modeled cost attributions for the matched intermittent devices and the assumed continuous load, not measured facility consumption. The second reading is demand-side. Demand-side management separates load shaping—moving a fixed load across time—from energy conservation—reducing the load itself [11, 12, 13]. The tariff scenarios assign lower energy rates to valley hours, and the SATO schedule has a shorter setup-completion accounting window. The two schedules allocate the same estimated 0.987 kWh of intermittent-device use across different tariff periods. Their setup-completion windows also differ in the hours to which the assumed continuous load is attributed. This schedule-aware placement of a flexible workload against time-of-use prices implements the peak shaving and valley filling that the national time-of-use pricing policy [16] is designed to promote, and it parallels the computing–electricity coordination being promoted for data centers [15], where schedulable computing tasks are matched to price signals so that flexible load follows grid capacity. For each matched device, we modeled its use from the scheduled start of the corresponding setup node for the duration of its recorded equipment occupancy. We applied the time-of-use rates minute by minute to the equipment intervals implied by each fixed setup schedule. We did not measure instrument-grade loads, and we did not assess demand, load-factor or carbon effects.

This eleven-batch mix was selected to expose a packing constraint. For this workload, allowing the reviewed checkpoint after node 14 of C reduced the modeled schedule from six shifts to five. The reported shift difference applies to the selected mix of three A, one B, and seven C batches. The scheduling checks used operator-entered timing estimates and one reviewed overnight checkpoint after node 14 of C.

The harness assigns different decisions to the scheduler and the language model. Before offering a shift pattern, the scheduler checks that the remaining batches can still fit in the remaining shifts. The model chooses among those patterns, and the scheduler expands its choice into ordered, batch-specific work orders. These runs demonstrate that two model families could use the same interface. The unequal completion limits, endpoint-specific reasoning settings and single retained schedule per endpoint preclude a comparison of model performance or run-to-run reliability. The five choices within a run are dependent observations because each choice changes the next menu. Recording the selected pattern at each shift also makes each published schedule reproducible when an API changes or a new run chooses a different allocation. The released example covers one workload and one reviewed overnight checkpoint [10].

The first-offered policy split six batches and peaked at 510 min of daily labor, while uniform random selection yielded an expected 3.86 splits. The greedy policy split three batches, with a peak daily labor of 490 min and a mean absolute daily deviation of 22.4 min (Table 2). These values matched the recorded DeepSeek Reasoner and Qwen3.8-27B schedules, although the selected pattern sequences differed. The recorded DeepSeek Chat schedule split five batches and had a mean absolute daily deviation of 34.4 min.

| Policy | Overnight splits | Peak daily labor (min) | Mean absolute deviation from 452 min (min) |
|---|---:|---:|---:|
| First offered | 6 | 510 | 30.4 |
| Greedy | 3 | 490 | 22.4 |
| Uniform random (expected) | 3.86 | 500.8 | 25.9 |
| DeepSeek Chat | 5 | 500 | 34.4 |
| DeepSeek Reasoner | 3 | 490 | 22.4 |
| Qwen3.8-27B | 3 | 490 | 22.4 |

**Table 2. Offline selection policies and the recorded model runs on the Figure 4 workload.** Overnight splits, peak daily labor and mean absolute deviation from the 452 min daily mean. The random row is the exact expectation over the 188 feasible five-shift sequences; the model rows are the single recorded run per endpoint.

The host therefore establishes schedule feasibility and can generate complete work orders using a deterministic selection policy. The language model serves as a replaceable selector among feasible shift patterns: on the evaluated workload, the greedy policy matched the best observed model schedules on all three metrics, and the recorded model runs completed five-shift schedules through the same selection interface. Table 2 compares three offline selection policies with one recorded run per endpoint on the same eleven-batch workload, using the recorded endpoint-specific settings. We used the three general-purpose endpoints without retraining and supplied the same scheduling instructions for the reviewed SSF workload. Offline replay reconstructs the published schedules and Gantt charts from the reviewed node registry, the five saved pattern IDs per endpoint, and the versioned harness.

The case study used one SSF collection and operator-entered timing estimates. The reported feasibility applies to the reviewed SSF node registry, the operator-entered durations, and the overnight checkpoint used in this case.

### 3.6. Terminology and count hierarchy

The glossary defines the scheduling terms and gives the count hierarchy for the evaluated workload.

- **SOP**: a prose source of instructions for one procedure family (A, B or C).
- **Source task**: a numbered instruction within an SOP version, identified by a task ID (e.g., tasks 1001–1008 delimit A's setup). A source task can yield several setup nodes.
- **Setup node**: a reviewed operation with object, method, typed input/output ports and timing, represented as a workflow node following ComfyUI's graph design. The three base workflows contain 75 setup nodes (26 in A, 30 in B, 19 in C).
- **Setup node instance**: one scheduled execution of a setup node for a specific batch. The eleven-batch plan (3 A, 1 B, 7 C) schedules 241 instances: 26×3 + 30×1 + 19×7 = 241.
- **Workflow node**: a node in an SOP version's graph; in the version comparison (Section 3.4) the term covers the setup or the complete SOP scope, depending on the statistic.

The hierarchy is *source task → setup node → setup node instance*, with the 75 setup nodes expanded to 241 instances by the requested batch mix.

## 4. Conclusions

In the evaluated case, SATO converted reviewed SOP nodes into traceable setup work orders for one employee. The scheduled culture-start times anchored a separate collection timetable. For the eleven-batch workload, the host offered patterns that preserved a feasible continuation and built a five-shift schedule from each endpoint's recorded choices. The deterministic greedy policy matched the recorded DeepSeek Reasoner and Qwen schedules on overnight splits, peak daily labor, and mean absolute deviation from 452 min. The harness preserved the node order and weekly labor requirement across different daily assignments. We compared the estimated amount and timing of electricity use for the same setup workload under the two schedules. With continuous refrigeration and temperature control assumed until each schedule's last setup, the shorter accounting window reduced the modeled cost attributed to setup under all four normalized city tariff scenarios. Over a common 173 h window, the continuous-load charge was the same for both schedules within each city, and the modeled cost difference from intermittent-equipment timing was CNY 0.01–0.02. The comparison used one selected eleven-batch mix from one solid-state fermentation laboratory, with operator-entered planning durations and one reviewed overnight checkpoint.

## Code and data availability

The SATO release [10] includes the reviewed timing registry, graph metadata, version annotations, electricity assumptions, recorded model choices and scripts for rebuilding the quantitative panels. The offline build checks 14 output tables against archived results. An executable SOP-to-node example in `paper/split_example.py` converts a controlled English packaging instruction into action nodes with source spans, typed inputs and outputs and a dependency link, and running `paper/reproduce.py` regenerates the example graph. The repository also provides an LLM drafting prompt and operator review guidance in `benchmark/setup_harness/SOP_TO_NODE.md`, together with the illustrative node JSON; the archived identifiers accompanying Figure 2a link the illustrated nodes to their source tasks, objects and methods. The scheduling prompt (`benchmark/setup_harness/AGENT.md`) and the shift-menu encoding in `benchmark/setup_harness/run.py` are included in the same revision.

## Acknowledgments

We thank members of the Lu laboratory and the BioFoundry Institute, South China Agricultural University, Guangzhou 510642, China for helpful discussions. This work was supported by the project "Reconstruction and Efficient Application of Maize Lipid Synthesis Modules Based on Zero-Carbon-Loss Enzyme Cascade Reactions" (grant No. AF1500150) and by a cooperative project fund with the Shanghai Municipal Agricultural and Rural Committee (grant No. GK1500281).

## Author Contributions

Yanfei Zhang and Tong Zhu contributed equally to this work. Y.Z. and T.Z. jointly designed the study, developed the SATO workflow, curated the SOP data, implemented the case study, analyzed the scheduling results, and drafted the manuscript. C.L. and Z.L. contributed to SOP process organization, workflow development, and experimental data curation. J.S. and Y.L. contributed to research supervision, methodological design, and manuscript revision. Y.Z., T.Z. and Z.-H.G. jointly developed the software and implemented the SATO scheduling harness. All authors reviewed and approved the final manuscript.

## References

[1] Hartmann S and Briskorn D 2010 A survey of variants and extensions of the resource-constrained project scheduling problem Eur. J. Oper. Res. 207 1–14. https://doi.org/10.1016/j.ejor.2009.11.005

[2] Sexton T, Hodkiewicz M, Brundage M P and Smoker T 2018 Benchmarking for keyword extraction methodologies in maintenance work orders Annual Conference of the PHM Society 10(1). https://doi.org/10.36001/phmconf.2018.v10i1.541

[3] Navinchandran M, Sharp M E, Brundage M P and Sexton T B 2022 Discovering critical KPI factors from natural language in maintenance work orders J. Intell. Manuf. 33 1859–1877. https://doi.org/10.1007/s10845-021-01772-5

[4] Funk M, Bächler A, Bächler L, Kosch T, Heidenreich T and Schmidt A 2017 Working with augmented reality? A long-term analysis of in-situ instructions at the assembly workplace Proceedings of the 10th ACM International Conference on Pervasive Technologies Related to Assistive Environments (New York: ACM) pp 222–229. https://doi.org/10.1145/3056540.3056548

[5] Friedrich F, Mendling J and Puhlmann F 2011 Process model generation from natural language text Advanced Information Systems Engineering (CAiSE 2011), Lecture Notes in Computer Science vol 6741 (Berlin, Heidelberg: Springer) pp 482–496. https://doi.org/10.1007/978-3-642-21640-4_36

[6] Bellan P, van der Aa H, Dragoni M, Ghidini C and Ponzetto S P 2023 PET: An annotated dataset for process extraction from natural language text tasks Business Process Management Workshops (BPM 2022), Lecture Notes in Business Information Processing vol 460 (Cham: Springer) pp 315–321. https://doi.org/10.1007/978-3-031-25383-6_23

[7] Kourani H, Berti A, Schuster D and van der Aalst W M P 2024 Process modeling with large language models Enterprise, Business-Process and Information Systems Modeling (BPMDS/EMMSAD 2024), Lecture Notes in Business Information Processing vol 511 (Cham: Springer) pp 229–244. https://doi.org/10.1007/978-3-031-61007-3_18

[8] Bartley B et al 2023 Building an open representation for biological protocols ACM J. Emerg. Technol. Comput. Syst. 19(3) 28, 1–21. https://doi.org/10.1145/3604568

[9] Li J et al 2026 LabCompiler: A framework for verifiable human-machine laboratory execution from imperfect protocols arXiv:2610.19550 (preprint, not yet peer-reviewed). https://doi.org/10.48550/arXiv.2610.19550

[10] Guo Z-H 2026 SATO software and figure data, revision v1.0. Versioned source code, recorded selections and replay instructions: https://github.com/alex90thu/SATO/tree/v1.0

[11] Strbac G 2008 Demand side management: Benefits and challenges Energy Policy 36 4419–4426. https://doi.org/10.1016/j.enpol.2008.09.030

[12] Palensky P and Dietrich D 2011 Demand side management: Demand response, intelligent energy systems, and smart loads IEEE Trans. Ind. Inform. 7 381–388. https://doi.org/10.1109/TII.2011.2158841

[13] Siano P 2014 Demand response and smart grids—a survey Renew. Sustain. Energy Rev. 30 461–478. https://doi.org/10.1016/j.rser.2013.10.022

[14] van der Aalst W M P and Berti A 2020 Discovering object-centric Petri nets Fundamenta Informaticae 175 1–40. https://doi.org/10.3233/FI-2020-1946

[15] National Development and Reform Commission, National Data Administration, Cyberspace Administration of China, Ministry of Industry and Information Technology and National Energy Administration 2023 Opinions on deepening the implementation of the 'East Data, West Computing' project and accelerating the construction of a nationally integrated computing power network, Fa Gai Shu Ju [2023] No. 1779 (in Chinese). https://www.gov.cn/zhengce/zhengceku/202401/content_6924596.htm

[16] National Development and Reform Commission 2021 Notice on further improving the time-of-use electricity pricing mechanism (in Chinese). https://www.ndrc.gov.cn/xxgk/zcfb/tz/202107/t20210729_1292067.html

[17] Gahm C, Denz F, Dirr M and Tuma A 2016 Energy-efficient scheduling in manufacturing companies: A review and research framework European Journal of Operational Research 248(3) 744–757. https://doi.org/10.1016/j.ejor.2015.07.017

[18] Shrouf F, Ordieres-Meré J, García-Sánchez A and Ortega-Mier M 2014 Optimizing the production scheduling of a single machine to minimize total energy consumption costs Journal of Cleaner Production 67 197–207. https://doi.org/10.1016/j.jclepro.2013.12.024

## Supplementary material

### Equipment power assumptions

**Supplementary Table S1.** Equipment power assumptions used in Figure 3c. Intermittent devices were matched to scheduled setup nodes through their recorded equipment occupancy; the continuous-load scenario assumes refrigeration and temperature control remain energized throughout nights and weekends.

| Equipment (intermittent) | Rated power | Matched occupancy | Modeled energy |
|---|---:|---:|---:|
| Precision balance | 20 W | 460 min | 0.153 kWh |
| Clean bench | 500 W | 100 min | 0.833 kWh |
| **Total intermittent** | | | **0.987 kWh** |

| Equipment (continuous) | Assumed continuous load (kW) |
|---|---:|
| Four-door refrigerator | 0.226 |
| Six-door refrigerator | 0.472 |
| Ultra-low-temperature freezer | 1.200 |
| Temperature and humidity chamber (proxy for incubation) | 2.200 |
| **Total continuous** | **4.10** |

Both schedules contain the same 241 setup node instances. The only instruments with a setup node whose recorded equipment occupancy could be matched to a power rating were the precision balance (460 min) and the clean bench (100 min); the other listed instruments had no identifiable positive-occupancy setup node. The continuous-load scenario uses the two refrigerators, the ultra-low-temperature freezer and the temperature and humidity chamber; the chamber's 2.2 kW rating proxies the incubation equipment.

### Time-of-use tariffs and SATO electricity costs

**Supplementary Table S2.** Modeled December time-of-use energy rates in CNY per kWh at a normalized flat rate of 1.0000. Clock intervals use local time and exclude the end time. Beijing uses the peak–valley price ratios published for two-part industrial customers in 京发改规〔2023〕11号; Shanghai uses those in 沪发改价管〔2022〕50号; Guangzhou uses the provincial ratios in 粤发改价格〔2021〕331号; and Shenzhen uses the 10 kV high-supply/high-metering ratios for large industrial and commercial users (101–3,000 kVA). Only the energy-rate component is modeled; demand charges, taxes and other bill components are outside the calculation. The cited documents divide every day into the same peak, flat and valley periods with no weekend or holiday variation, so weekend hours are priced at the same weekday rates.

| City | Band | Local hours | CNY/kWh |
|---|---|---|---:|
| Beijing | Sharp peak | 18:00–21:00 | 1.9200 |
| Beijing | Peak | 10:00–13:00, 17:00–18:00, 21:00–22:00 | 1.6000 |
| Beijing | Flat | 07:00–10:00, 13:00–17:00, 22:00–23:00 | 1.0000 |
| Beijing | Valley | 00:00–07:00, 23:00–24:00 | 0.4000 |
| Shanghai | Sharp peak | 19:00–21:00 | 2.2500 |
| Shanghai | Peak | 08:00–11:00, 18:00–19:00 | 1.8000 |
| Shanghai | Flat | 06:00–08:00, 11:00–18:00, 21:00–22:00 | 1.0000 |
| Shanghai | Valley | 00:00–06:00, 22:00–24:00 | 0.4000 |
| Guangzhou | Peak | 10:00–12:00, 14:00–19:00 | 1.7000 |
| Guangzhou | Flat | 08:00–10:00, 12:00–14:00, 19:00–24:00 | 1.0000 |
| Guangzhou | Valley | 00:00–08:00 | 0.3800 |
| Shenzhen | Peak | 10:00–12:00, 14:00–19:00 | 1.5445 |
| Shenzhen | Flat | 08:00–10:00, 12:00–14:00, 19:00–24:00 | 1.0000 |
| Shenzhen | Valley | 00:00–08:00 | 0.3142 |

Sources for the modeled rates and periods are four public tariff documents, accessed December 2026: 京发改规〔2023〕11号, 北京市发展和改革委员会关于进一步完善本市分时电价机制等有关事项的通知 ([Beijing notice](https://www.beijing.gov.cn/zhengce/zhengcefagui/202308/t20230822_3227443.html)); 沪发改价管〔2022〕50号, 关于进一步完善我市分时电价机制有关事项的通知 ([Shanghai notice](https://www.shanghai.gov.cn/gwk/search/content/e2652e3ab7ee49438d6e82af8880b160)); 粤发改价格〔2021〕331号, 广东省发展和改革委员会关于进一步完善我省峰谷分时电价政策有关问题的通知 ([Guangdong notice for Guangzhou](https://www.jiangmen.gov.cn/attachment/0/198/198774/2444829.pdf)); and the Shenzhen peak–valley price-ratio table for industrial and commercial electricity (深圳市工商业及其他用电峰谷比价关系表), published on the Shenzhen Municipal Development and Reform Commission website ([Shenzhen tariff ratios](https://fgw.sz.gov.cn/attachment/1/1460/1460239/11394935.pdf)). The modeled month is December 2026. These documents divide every day into the same periods with no weekend or holiday variation, so weekend hours are priced at the same weekday rates, and only the energy-rate component is modeled (demand, taxes and other bill components are outside the calculation). These normalized rates describe the Figure 3 scenario.

**Supplementary Table S3.** Estimated electricity cost attributed to setup by city and schedule. The totals include the matched intermittent equipment (0.987 kWh under each schedule) and the assumed 4.10 kW continuous load up to each schedule's setup completion. Costs use the normalized time-of-use rates in Table S2; totals are computed before rounding.

| City | Reference (CNY) | SATO (CNY) | Difference (CNY) |
|---|---:|---:|---:|
| Beijing | 745.19 | 449.23 | 295.96 |
| Shanghai | 746.11 | 450.88 | 295.22 |
| Guangzhou | 714.16 | 435.52 | 278.64 |
| Shenzhen | 666.52 | 406.67 | 259.85 |

### Sensitivity of the attributed cost to the accounting window

**Supplementary Table S4.** Sensitivity of the attributed cost to the accounting window. When the assumed continuous load is counted over a common 173 h window for both schedules, the continuous-load cost is identical within each city and only the intermittent-equipment timing difference remains.

| Accounting window | Beijing difference (CNY) | Range across the four cities (CNY) |
|---|---:|---:|
| Setup-completion window | 295.96 | 259.85–295.96 |
| Common 173 h window | 0.02 | 0.01–0.02 |

Over the common 173 h window the assumed continuous load incurs the same charge under both schedules within each city; the CNY 0.01–0.02 remainder reflects the time-of-use periods in which the matched intermittent devices were used.

### Sensitivity of the six-versus-five-shift result to timing error

**Supplementary Table S5.** Sensitivity of the six-versus-five-shift result to timing error. The durations of the binding family C (and of B) were scaled, and the five-shift feasibility of the whole-batch reference and the checkpoint-based SATO plan was re-evaluated with the dynamic program of Section 2.5. The "Five shifts feasible only with checkpoint" column indicates whether the checkpoint plan is feasible in five shifts and the whole-batch reference is infeasible in five shifts.

| Perturbation | Whole-batch 5-shift | Checkpoint 5-shift | Five shifts feasible only with checkpoint |
|---|---:|---:|---:|
| C registered (190 min) | No | Yes | Yes |
| C −10% (171 min) | No | Yes | Yes |
| C +5.3% (200 min) | No | No | No |
| B +15% (345 min) | No | No | No |

### LLM call records for Figure 4

**Supplementary Table S6.** The 15 accepted shift selections behind Figure 4, with access date, completion limit, token usage and termination status. The 15 accepted requests omitted temperature and top_p, and all 15 responses ended with the stop status. The access date was 3 December 2026 (Asia/Shanghai), based on API timestamps for nonstreaming responses and the local trace for the streamed Reasoner run. Per-request detail is archived in `benchmark/setup_harness/call_records.csv` in the release. Totals: Chat 35 completion tokens, Qwen 37, Reasoner 9,601 (including 9,523 reported reasoning tokens).

| Endpoint | Shift | Pattern | Completion limit | Reasoning effort | Completion tokens | Reasoning tokens |
|---|---|---|---:|---:|---:|---:|
| DeepSeek Chat | 1 | BC | 3,500 | — | 7 | — |
| DeepSeek Chat | 2 | AA | 3,500 | — | 7 | — |
| DeepSeek Chat | 3 | HHH | 3,500 | — | 7 | — |
| DeepSeek Chat | 4 | TTTHH | 3,500 | — | 7 | — |
| DeepSeek Chat | 5 | TTAC | 3,500 | — | 7 | — |
| DeepSeek Reasoner | 1 | BC | 16,000 | low | 4,844 | 4,817 |
| DeepSeek Reasoner | 2 | AA | 16,000 | low | 4,438 | 4,409 |
| DeepSeek Reasoner | 3 | CHH | 16,000 | low | 152 | 146 |
| DeepSeek Reasoner | 4 | TTCH | 16,000 | low | 148 | 139 |
| DeepSeek Reasoner | 5 | TAC | 16,000 | low | 19 | 12 |
| Qwen3.8-27B | 1 | AA | 3,500 | — | 7 | — |
| Qwen3.8-27B | 2 | BC | 3,500 | — | 7 | — |
| Qwen3.8-27B | 3 | CHH | 3,500 | — | 7 | — |
| Qwen3.8-27B | 4 | TTCH | 3,500 | — | 8 | — |
| Qwen3.8-27B | 5 | TAC | 3,500 | — | 8 | — |

### Joint weighing under fixed shift assignments

![Joint weighing across C batches on Monday and Tuesday, and hands-on minutes saved by merge size](paper/artwork/Figure_S1.png)

**Supplementary Figure S1. Joint weighing with the shift assignments from Figure 3b held fixed. (a)** Each row shows one employee shift. Batch identifiers follow Figure 3. The red bars show the modeled joint weighing operations. C1/2/3 denotes the five ingredient weighings shared by C1, C2 and C3 on Monday, and C4/5 denotes the corresponding operations shared by C4 and C5 on Tuesday. Each batch then continues under its own identifier. **(b)** Bars give modeled hands-on minutes saved relative to checkpoint splitting alone. “Splits only” allows no joint weighing, “Pairs” allows two batches per weighing, and “Up to three” allows two or three. The corresponding savings are 0, 20 and 38.5 min.
