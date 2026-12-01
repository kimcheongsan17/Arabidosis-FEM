# Methods: elastoplastic-diagnostic softening

## 1. Structural solution

- Start from the case-local `Job-3.inp` and generate regional AZ sections. Keep this source input unchanged; it supplies the geometry and diagnostic material tables.
- Use linear elasticity for every main structural solve. Run a separate elastoplastic diagnostic to determine when each AZ region should use softened elastic moduli. Diagnostic geometry and stress do not replace the main result.
- Control each AZ region independently using an equivalent-lambda completion band of 0.95–1.05. When a region first reaches this band in an accepted state, record its completion and request remeshing. Hold its accepted pressure on the same mesh; after remeshing, retain that pressure in the loading history and hold its additional pressure at zero while other regions continue loading.

The table gives initial source AZ section thicknesses. In the existing folder and file names, `WT` denotes wild type and `MT` denotes *abcg1 abcg16*. The folders `MT17-3/` and `MT17-12/` correspond to *abcg1 abcg16* 17-3 and *abcg1 abcg16* 17-12, respectively. Existing names are retained so that scripts and result links continue to work.

| Case | Cell wall (µm) | Cuticle (µm) |
|---|---:|---:|
| wild type 17-12 | 0.412 | 0.194 |
| *abcg1 abcg16* 17-12 | 0.409 | 0.086 |
| wild type 17-3 | 0.249 | 0.148 |
| *abcg1 abcg16* 17-3 | 0.223 | 0.018 |

In all four cases, the PEDI section starts with 0.412 µm of cell wall and 0.194 µm of cuticle. The inner cell walls, AZ internal walls and rigid-top sections each start at 0.412 µm.

### 1.1 Material sequence and regional switching

| State of an AZ region | Main structural law | Diagnostic law | Cell-wall E (MPa) | Cuticle E (MPa) |
|---|---|---|---:|---:|
| Before its switching criterion is met | Linear elastic | Linear elastic + plastic | 15.48 | 61.50 |
| After its accepted switch is applied at remeshing | Linear elastic | Linear elastic, without plasticity | 5.5728 | 27.675 |

- **Material values:** Both layers use Poisson's ratio 0.49. The softened moduli retain 36% and 45% of the initial cell-wall and cuticle values. PEDI and internal walls retain their original moduli; the rigid-top material uses E = 60 MPa and ν = 0.49. No hyperelastic law is used.
- **Main and diagnostic pair:** The two inputs use the same starting geometry, loads, boundary conditions and current elastic moduli. Plastic tables are present only in the diagnostic assignments for unsoftened AZ elements. All `*Plastic` blocks are removed from the submitted main input.
- **Diagnostic yield:** The source tables use `σy/E = 0.175`, giving initial yield stresses of 2.709 MPa for the cell wall and 10.7625 MPa for the cuticle. This 17.5% is the source diagnostic yield strain, not the AZ completion target. The remaining yield allowance is updated from element history as described below.
- **Regional criterion:** For each element, take the maximum cumulative diagnostic PEEQ across its matching layer/section points. An AZ region becomes ready when at least 50% of its elements have this value strictly greater than 0.01. The 50% is an element fraction, not a strain value.
- **Independent switch:** Assess AZ01–AZ15 separately. A ready region switches both layers in the next remeshed main solve, without waiting for other regions. Its diagnostic assignments also become elastic-only. A region can finish its pressure-loading cycle without meeting the softening criterion.
- **Final completion:** A recorded readiness decision and an applied material change are separate states. Any accepted-ready region must complete its material handoff before the case is declared finished. This does not require every AZ region to soften.

### 1.2 Element history used by the diagnostic

1. **Accumulate at matching points.** For each element and layer/section point, use `cumulative PEEQ = segment-start baseline + current-segment diagnostic PEEQ`. Take the element maximum after this pointwise addition. Preserve values below 0.01 as well as values above it. Alternative trials on the same mesh replace the current-segment contribution; retries are not summed.
2. **Update deformation history from the main solve.** Record each element's accepted stretch relative to the original geometry. Update it from the segment-start stretch and the ratio of accepted main-element length to segment-start length.
3. **Rebase diagnostic yield after remeshing.** For each unsoftened element, set `remaining = max(0.175 − max(εacc, 0), 10⁻⁵)`, where `εacc` is its accepted original-reference engineering strain. Set each layer's diagnostic yield stress to `E × remaining`. Compression does not increase the original yield allowance.
4. **Retain the hardening-table shape.** Yield rebasing preserves the current carrier table's PEEQ coordinates and stress offsets from first yield. The initial diagnostic uses the source tables. Where continuation generates a new table, its configured slope is `H = 0.3E` on the stress-versus-plastic-strain axis.
5. **Transfer through physical parents.** When a parent segment is subdivided, each child inherits the history of its actual parent segment. Its new length becomes the next segment reference; its accumulated stretch and pointwise PEEQ remain associated with that parent.
6. **Update accepted history.** Update history and regional readiness from accepted main–diagnostic frame pairs at matching time and loading.

This is scalar-history transfer for the switching rule, not a full constitutive restart. Remeshing resets the solver stress field. Main-solve geometry, pressure history, thickness and stress remain the inputs to continuation and membrane-tension reconstruction.

## 2. Remeshing and constraints

- Use an accepted main structural frame for geometry and pressure/length history, with the verified diagnostic history described in Section 1.2.
- Preserve source polyline vertices while splitting shell segments. Carry section, layer, load-surface and boundary-set identity through the remesh.
- For AZ01–AZ15, update each layer's thickness as `t = t₀ × (L₀/L)²`, where `t₀` is its initial thickness, `L₀` is the corresponding initial length and `L` is the length in the accepted deformed geometry. Reset the solver stress field at a new mesh reference.
- Transfer each element's accepted diagnostic history through the recorded parent-child mapping. Apply the softened moduli to accepted-ready regions at this handoff; retain previously applied switches.
- Retain the equal-Y top boundary and downward-resisting connector.
- After remeshing, constrain the two outer endpoints of each AZ region whose additional applied pressure is zero within 10⁻¹² MPa:

  - **X-direction:** Set `U1(top) = U1(bottom) = 0` relative to their positions in the accepted remesh.
  - **Y-direction:** Set `U2(top) = U2(bottom)` to preserve their height difference while allowing both endpoints to move up or down together.

**Rationale.**

We drew on the deformed-geometry remeshing approach described by Lee and Bathe (1994) in *Error indicators and adaptive remeshing in large deformation finite element analysis*. We subdivided AZ wall segments on the accepted deformed geometry and recorded the parent of each new element. Although each remesh reset the solver stress field, these parent records linked successive meshes for the subsequent reconstruction of layer stresses and membrane tension (Section 3).

## 3. Cumulative membrane tension

- Select the final accepted ODB from the controller's terminal record and trace its recorded remeshing frames.
- Follow accepted parent-element and layer/section-point lineage to the final mesh.
- Sum signed meridional stress contributions from the main solve at accepted reference-segment endpoints; do not sum every pressure trial or frame. Exclude diagnostic stress and geometry from this reconstruction.
- Multiply each reconstructed layer stress by the corresponding final-input ply thickness. Add the two layer contributions.
- We estimated meridional membrane tension per unit width from the reconstructed layer stresses and final-input thicknesses, and stored the result as `N11_ACC_APPROX` (MPa × µm = N/m).
- `CUMULATIVE/PEDI1_AZ_OUTER_MEMBRANE_NPM/` contains the generated membrane ODBs and element CSVs after successful postprocessing.

**Rationale.**

Estimating the final membrane tension required accounting for stress carried by each layer before and after remeshing. In our simulations, however, each remesh reset the stress field. To reconstruct stress across mesh resets, we drew on the incremental approach described by Pourboghrat et al. (2000) in *A hybrid membrane/shell method for calculating springback of anisotropic sheet metals undergoing axisymmetric loading*. We treated the signed meridional stress (`S11`) at each accepted segment endpoint as that segment's contribution and summed these values at matching points within each layer.

**Reference comparison.** The median aggregation described in the [comparison table](../CUMULATIVE/PEDI1_AZ_OUTER_MEMBRANE_NPM/COMPARISON_NPM_KO.md) applies only to that reference table. Those summary values were used only for a rough comparison between cases and were not used as data in the study's analyses.

## 4. Code implementation and handoffs

### 4.1 Folder hierarchy

All paths below are relative to `01_EP/`. The four case folders have the same layout. Each contains its own starting input, configuration and solver code. Postprocessing code is shared under the set-level `CUMULATIVE/` folder.

```text
01_EP/
├─ README.md                              Results, run instructions and code summary
├─ docs/METHODS.md                        Methods and detailed code connections
├─ RUN_ALL.bat                           Set entry point
├─ RUN_ALL.ps1                           Four-case runner and postprocessing
├─ WT17-12/                              Same layout for MT17-12, WT17-3 and MT17-3
│  ├─ Job-3.inp                          Starting geometry, materials, loads and BCs
│  ├─ V58_CONFIG.json                    Controller and runtime settings
│  ├─ 00_RUN_LINESEARCH_KEEP_OPEN.bat     Case entry point
│  ├─ V58_MAIN.py                        Loading and remeshing coordinator
│  ├─ V58_FEEDBACK.py                    Trial solves and accepted-state decisions
│  ├─ V58_REMESH.py                      Command dispatcher
│  ├─ V58_COMMON.py                      Shared mesh, input and ODB operations
│  └─ run/                               Generated solver files and history
│     ├─ INITIAL_ANALYSIS_Job-3_local.inp Regional starting input
│     ├─ A31/                            Initial-mesh loading trials
│     ├─ B69/chain/stage_###/             Remeshed continuation stages
│     ├─ B69/SERIAL_AZ/                   Serial regional-loading trials
│     ├─ B69/chain/FINAL/                 Final status and solver INP/ODB copies
│     └─ V77_FINAL_RESULT.json           Terminal controller record
└─ CUMULATIVE/
   ├─ V58_FINAL_CUMULATIVE_ODB.py         Final-result selection and ODB construction
   ├─ V58_WHOLE_HISTORY.py               Parent tracing and stress reconstruction
   ├─ OUTPUT/                            Generated cumulative results
   │  ├─ POSTPROCESS_MANIFEST.json       Source/output paths and completion records
   │  └─ <case>/                         Cumulative ODB, component CSVs and history audit
   ├─ PEDI1_AZ_OUTER_S11_ONLY/
   │  └─ CREATE_S11_OUTER.py             Outer-wall selection helper
   └─ PEDI1_AZ_OUTER_MEMBRANE_NPM/
      ├─ CREATE_MEMBRANE_NPM.py          Membrane-tension calculation
      ├─ SET_MEMBRANE_GRAY_IN_CAE.py     Optional CAE display helper
      ├─ MEMBRANE_NPM_AUDIT.json         Generated checks and output hashes
      └─ <case>/                        Generated tension ODB and element CSV
```

- **Case sources:** Each case has one solver BAT, one JSON configuration, one starting INP and four runtime Python files.
- **Intermediate results:** `run/A31/` contains trials on the initial mesh. `run/B69/chain/stage_###/` contains continuation inputs and remesh records. Serial regional trials are also stored under `run/B69/SERIAL_AZ/`. Their `rf/` folders contain solver jobs and accepted-state records.
- **Diagnostic files:** A trial directory contains `DIAGNOSTIC_<main_job>.json` and `PEEQ_DIAGNOSTIC/<main_job>/`. The latter contains `DIAG_<main_job>_EP.inp/.odb` and `MAIN_PRETRIAL_STATE.json`. These files identify the paired diagnostic and its starting history; they are not final structural results.
- **Final solver files:** In the completed cases, `run/B69/chain/FINAL/FINAL_ANALYSIS.inp` and `FINAL_ANALYSIS.odb` are matching copies of the accepted final job. `FINAL_STATUS.json` identifies the original submitted files.
- **Reconstructed results:** `CUMULATIVE/OUTPUT/<case>/` contains the cumulative-stress ODB. `CUMULATIVE/PEDI1_AZ_OUTER_MEMBRANE_NPM/<case>/` contains the tension ODB and `ELEMENT_MEMBRANE_NPM.csv`. These are separate from the solver ODB.
- **Temporary files and logs:** `_TEMP/` folders, `LINEAR_QUEUE.log` and case console logs are generated during execution. They are not input files for a fresh run.

### 4.2 Execution sequence

Run order: wild type 17-12 → *abcg1 abcg16* 17-12 → wild type 17-3 → *abcg1 abcg16* 17-3.

```text
RUN_ALL.bat
└─ RUN_ALL.ps1
   ├─ For each case in the sequence above
   │  └─ 00_RUN_LINESEARCH_KEEP_OPEN.bat
   │     └─ V58_MAIN.py
   │        ├─ V58_FEEDBACK.py + V58_COMMON.py
   │        │  ├─ Main linear-elastic solve
   │        │  ├─ Separate elastoplastic diagnostic
   │        │  └─ Verify the frame pair; accept history and per-AZ readiness
   │        └─ V58_REMESH.py → V58_COMMON.py
   │           ├─ Transfer main geometry and element histories
   │           ├─ Apply ready regional switches and update thickness
   │           └─ Continue until completion and pending handoffs are resolved
   ├─ V58_FINAL_CUMULATIVE_ODB.py → V58_WHOLE_HISTORY.py
   │  └─ Cumulative-stress ODB and accepted-history records
   └─ CREATE_MEMBRANE_NPM.py ← imports CREATE_S11_OUTER.py
      └─ Membrane-tension ODB and element CSV
```

The set launcher waits for each case to complete before starting the next one. It runs postprocessing after all four solver cases finish. The case BAT runs only that case's solver workflow; it does not start the shared cumulative or membrane-tension processing. The CAE display helper is run manually after opening a tension ODB.

### 4.3 Code roles: launching, solving and remeshing

The links below use wild type 17-12 as an example. The other three cases contain the same filenames in their own folders.

| File | Implementation | Output or handoff |
|---|---|---|
| [RUN_ALL.bat](../RUN_ALL.bat) | Changes to its own directory and calls the local `RUN_ALL.ps1`. | The set directory and command-line options. |
| [RUN_ALL.ps1](../RUN_ALL.ps1) | Checks required files, configurations, disk space and available license tokens. Calls the four case batches. `Require-CompletedCase()` checks the terminal record, final INP/ODB paths and successful solver status. Then it starts both postprocessing steps and checks their manifests. | Completed case records, cumulative ODBs and tension ODBs. |
| [00_RUN_LINESEARCH_KEEP_OPEN.bat](../WT17-12/00_RUN_LINESEARCH_KEEP_OPEN.bat) | Runs from its own case directory, checks `Job-3.inp` and `V58_CONFIG.json`, and calls `abaqus python V58_MAIN.py master`. | A case-scoped solver process and console log. |
| [Job-3.inp](../WT17-12/Job-3.inp) / [V58_CONFIG.json](../WT17-12/V58_CONFIG.json) | Supply the source geometry, diagnostic plastic tables and controller settings. Generated main inputs remove the plastic tables; the starting INP is not replaced. | Model definitions, diagnostic material lineage and settings. |
| [V58_MAIN.py](../WT17-12/V58_MAIN.py) | Prepares regional inputs and coordinates loading, paired-frame recovery, remeshing and completion. `accepted_diagnostic_recovery()` can restore a previously verified accepted pair when the current trial cannot supply one. | Stage inputs, accepted-state records and `V77_FINAL_RESULT.json`. |
| [V58_FEEDBACK.py](../WT17-12/V58_FEEDBACK.py) | Writes trial loads and coordinates sequential main and diagnostic jobs through the common helpers. Reads main lengths and diagnostic PEEQ, then updates accepted states and individual AZ commands. | Paired jobs, accepted main frames and regional readiness decisions. |
| [V58_REMESH.py](../WT17-12/V58_REMESH.py) | Dispatches commands such as `probe`, `remesh`, `local_section`, `apply_plastic`, `apply_thickness` and `audit_remesh` to implementations in `V58_COMMON.py`. | A new input, element mapping and a remesh record identifying the source frame. |
| [V58_COMMON.py](../WT17-12/V58_COMMON.py) | Implements main/diagnostic separation, element-history transfer and regional material changes, as well as mesh and thickness updates. `outer_x_hold_input()` writes fixed-X and relative-Y conditions; `outer_x_hold_odb_audit()` checks their displacements. | Paired-input records, accepted history, updated material assignments and mesh data. |

The runtime is shared with the pure-elastic set, but `diagnostic_peeq_enabled` and `diagnostic_element_history_enabled` are true here. The diagnostic and switching operations are implemented in `V58_COMMON.py`:

| Function | Implementation and handoff |
|---|---|
| `prepare_diagnostic_pair()` / `run_diagnostic_after_main()` | Prepare the main and diagnostic inputs from the same trial and run the diagnostic after the main solve. Record input hashes and the pretrial state in the pairing manifest. |
| `element_history_diagnostic_input()` | Create element-specific diagnostic materials with rebased yield allowance. Keep the non-plastic model definitions consistent with the main input. |
| `element_history_diagnostic_values()` | Add segment-start PEEQ and current-segment PEEQ at matching points, then compute each element's maximum. |
| `element_history_accept()` | Commit the accepted point histories and update original-reference stretch from main-solve geometry. |
| `element_history_remap()` | Transfer each accepted parent's history to its physical children and assign their new reference lengths. |
| `local_postyield_pending_groups()` | Identify accepted-ready regions whose softened material assignment has not yet been applied. Pending regions require a material handoff before final completion. |

### 4.4 Code roles: reconstruction and display

1. **Select the final main-solve result.** [V58_FINAL_CUMULATIVE_ODB.py](../CUMULATIVE/V58_FINAL_CUMULATIVE_ODB.py): `locate_final_result()` reads the terminal `V77_FINAL_RESULT.json` and the matching continuation `FINAL_STATUS.json`. It checks the job identity, INP/ODB pair and successful solver status. It does not select the newest ODB by timestamp. `process_case()` copies the solver ODB and calls `V58_WHOLE_HISTORY.apply()`.
2. **Trace the accepted meshes.** [V58_WHOLE_HISTORY.py](../CUMULATIVE/V58_WHOLE_HISTORY.py): `trace_ancestry()` uses `select_remesh_record()` to follow each incoming accepted handoff back to the initial mesh. It checks the stage input hash, mesh coordinates/connectivity and source ODB/step/frame/time. Distinct resets remain distinct even if their coordinates are nearly identical.
3. **Transfer and sum the stress contributions.** In the same module, `child_parents()` resolves each child's actual parent from the preserved subdivisions. `transfer_nodes()` checks coordinate correspondence. `add_reset_tensors()` matches the layer, section point and segment direction before adding accepted endpoint contributions. A parent's single integration-point value is transferred to its children. The output includes `S_ACC_APPROX` and `APPROX_RESET_TENSOR_SUM.csv`.
4. **Select PEDI1 and the outer AZ wall.** [CREATE_S11_OUTER.py](../CUMULATIVE/PEDI1_AZ_OUTER_S11_ONLY/CREATE_S11_OUTER.py): the tension builder imports `select_outer()`. It uses the named PEDI1 and AZ01–AZ15 surfaces and checks their element-set membership. It excludes the inner AZ wall. A separate S11-only ODB is not needed as an input.
5. **Calculate membrane tension.** [CREATE_MEMBRANE_NPM.py](../CUMULATIVE/PEDI1_AZ_OUTER_MEMBRANE_NPM/CREATE_MEMBRANE_NPM.py): `build()` reads the cumulative manifest and checks the final INP/ODB correspondence. `thicknesses()` reads the two ply thicknesses from the final input. `calculate()` multiplies each layer's accumulated S11 by that thickness and adds the two contributions. It cross-checks the component CSV, writes a new ODB and verifies that the total equals the cell-wall and cuticle contributions.
6. **Display the result.** Open the tension ODB in Abaqus/CAE, choose **File → Run Script**, and select [SET_MEMBRANE_GRAY_IN_CAE.py](../CUMULATIVE/PEDI1_AZ_OUTER_MEMBRANE_NPM/SET_MEMBRANE_GRAY_IN_CAE.py). `show()` selects the final frame, displays `N11_ACC_APPROX`, sets deformation scale to 1 and colors unassigned regions gray. It changes the viewport, not the ODB values.

### 4.5 Generated records and result correspondence

| Question | File to inspect |
|---|---|
| Did the case complete? | `<case>/run/V77_FINAL_RESULT.json` records the terminal controller state. The set's `LINEAR_QUEUE.log` records case and postprocessing progress. |
| Which input produced the final solver ODB? | `<case>/run/B69/chain/FINAL/FINAL_STATUS.json` lists `final_input`, `final_odb` and the job identity. `GUI_INPUT_<job>.json` beside the submitted job records its input checks and hash. |
| Which accepted frame produced a continuation mesh? | `V69_STAGE_INPUT_LINEAGE.json` identifies the stage input. The incoming `V48_HANDOFF.json` at the stage root identifies the source ODB, step, frame and time. The `rf/` handoff describes the next outgoing reset instead. |
| Which diagnostic belongs to a main trial? | `<trial_dir>/DIAGNOSTIC_<main_job>.json` records the paired inputs, outputs and checks. `PEEQ_DIAGNOSTIC/<main_job>/MAIN_PRETRIAL_STATE.json` stores the starting state used for the pair. |
| Where is element-level PEEQ history? | `FINAL_STATE.json` → `v82_controller_state.diagnostic_element_history` stores element stretch and PEEQ by layer/section point. `FINAL_HANDOFF.json` also preserves `diagnostic_element_history_accepted_before_remesh`. |
| Which regional switches were applied? | `FINAL_STATE.json` → `v82_controller_state.local_postyield_applied_groups`, together with the material assignments in the submitted main INP. Readiness alone is not an applied switch. |
| Which stress endpoints were summed? | `CUMULATIVE/OUTPUT/<case>/WHOLE_HISTORY_AUDIT.json` → `approximate_sum.selected_endpoints` lists the selected ODBs, steps, frames and times. |
| What was passed to the tension builder? | `CUMULATIVE/OUTPUT/POSTPROCESS_MANIFEST.json` links each solver ODB to its cumulative ODB and records source/output hashes. |
| What is an individual element's tension? | `CUMULATIVE/PEDI1_AZ_OUTER_MEMBRANE_NPM/<case>/ELEMENT_MEMBRANE_NPM.csv` lists the two reconstructed stresses, final-input thicknesses and three tension values. |
| Were the tension outputs checked? | `CUMULATIVE/PEDI1_AZ_OUTER_MEMBRANE_NPM/MEMBRANE_NPM_AUDIT.json` records source/output hashes and the builder's validation results. |
