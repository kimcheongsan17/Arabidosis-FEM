# Arabidopsis abscission zone: elastoplastic-diagnostic softening and membrane tension

These Abaqus models compare deformation and wall tension in the abscission zone (AZ) and the adjoining pedicel wall (PEDI1). This folder contains four EP cases. The structural response is solved with linear elasticity. A separate elastoplastic diagnostic supplies PEEQ for regional softening decisions; its geometry and stress are not used as structural results.

The initial cell-wall and cuticle moduli are 15.48 and 61.50 MPa, respectively, with a Poisson's ratio of 0.49. Each of AZ01–AZ15 switches independently when at least 50% of its elements have cumulative diagnostic PEEQ greater than 0.01. At the next accepted remesh, both layers of that region use softened linear elasticity: 5.5728 MPa for the cell wall (0.36 × initial) and 27.675 MPa for the cuticle (0.45 × initial). Regions that have not met the criterion remain unsoftened.

The reference AZ pressure is 1.24 MPa. Each AZ region uses an independent equivalent-lambda completion band of 0.95–1.05. Large-deformation geometry remains enabled. See [Modeling methods](docs/METHODS.md) for the material sequence, element-history transfer and thicknesses.

## 1. Results from completed simulations

**Reference comparison.** The [median comparison table](CUMULATIVE/PEDI1_AZ_OUTER_MEMBRANE_NPM/COMPARISON_NPM_KO.md) provides summaries used only for a rough comparison between cases. These summary values were not used as data in the study's analyses.

All four cases were run through this set's batch launcher, followed by cumulative-stress and membrane-tension reconstruction. Select a case below to view the final membrane-tension results in Abaqus/CAE. No rerun is needed.

In the existing folder and file names, `WT` denotes wild type and `MT` denotes *abcg1 abcg16*. The folders `MT17-3/` and `MT17-12/` correspond to *abcg1 abcg16* 17-3 and *abcg1 abcg16* 17-12, respectively. Existing names are retained so that scripts and result links continue to work.

| Case | Membrane-tension result |
|---|---|
| wild type 17-3 | [Open ODB](CUMULATIVE/PEDI1_AZ_OUTER_MEMBRANE_NPM/WT17-3/WT17-3_FINAL_CUMULATIVE_MEMBRANE_NPM.odb) |
| wild type 17-12 | [Open ODB](CUMULATIVE/PEDI1_AZ_OUTER_MEMBRANE_NPM/WT17-12/WT17-12_FINAL_CUMULATIVE_MEMBRANE_NPM.odb) |
| *abcg1 abcg16* 17-3 | [Open ODB](CUMULATIVE/PEDI1_AZ_OUTER_MEMBRANE_NPM/MT17-3/MT17-3_FINAL_CUMULATIVE_MEMBRANE_NPM.odb) |
| *abcg1 abcg16* 17-12 | [Open ODB](CUMULATIVE/PEDI1_AZ_OUTER_MEMBRANE_NPM/MT17-12/MT17-12_FINAL_CUMULATIVE_MEMBRANE_NPM.odb) |

1. Open the ODB in **Abaqus/CAE → Visualization**. Select the last frame of the last step.
2. Select `N11_ACC_APPROX` for the two layers together. Select `N11_CW_ACC_APPROX` for the cell wall or `N11_CUT_ACC_APPROX` for the cuticle.
3. Read the signed value in **N/m** (force per unit width). Positive values denote tension. These scalar fields do not require a Mises invariant.
4. Only the outer AZ wall and PEDI1 carry these fields. The companion file `ELEMENT_MEMBRANE_NPM.csv` lists the values by element. To show the other regions in gray, open the ODB and use **File → Run Script** to run [SET_MEMBRANE_GRAY_IN_CAE.py](CUMULATIVE/PEDI1_AZ_OUTER_MEMBRANE_NPM/SET_MEMBRANE_GRAY_IN_CAE.py). Gray means **no tension value was assigned**, not zero.

To inspect the solver result before reconstruction, open `<case>/run/B69/chain/FINAL/FINAL_ANALYSIS.odb`. Its matching input is `FINAL_ANALYSIS.inp`. The cumulative-stress ODB is under `CUMULATIVE/OUTPUT/<case>/`. These are separate from the membrane-tension ODBs linked above. The source `Job-3.inp` retains the diagnostic plastic tables; it is not the submitted main input, which has those tables removed.

## 2. Run a new set

1. On Windows, use Abaqus/Standard 2023 and make `abaqus` available on the command path. Choose a writable local folder with an English name. The launcher checks for at least 5 GB of free space before starting each case; allow additional space for the full set.
2. Keep the completed results unchanged. Make a separate **source-only copy** with `RUN_ALL.bat`, `RUN_ALL.ps1`, the four case folders' inputs/configurations/runtime files, and the postprocessing Python files under `CUMULATIVE/`. Preserve the layout shown in [Methods Section 4](docs/METHODS.md#4-code-implementation-and-handoffs). Do not copy generated `run/`, `run_N/`, temporary folders, logs, cumulative outputs or membrane-result folders and audit files into the fresh copy.
3. In that fresh set folder, run `RUN_ALL.bat -Preflight` from a command prompt to check the Abaqus command, required files and JSON configurations without submitting jobs. This option belongs to the set launcher, not the case batch files.
4. Double-click `RUN_ALL.bat`. It runs wild type 17-12 → *abcg1 abcg16* 17-12 → wild type 17-3 → *abcg1 abcg16* 17-3, then builds the cumulative and membrane-tension ODBs. It uses two CPUs per solver job and waits for six available Abaqus license tokens before starting a case.
5. Read `LINEAR_QUEUE.log` for set progress. Solver files are written under each case's `run/`; postprocessed files are written under the set's `CUMULATIVE/` folder. The launcher checks the completion records and stops if a required stage fails.

The set launcher refuses to start a new analysis if a case already contains `run/` or `run_N/`. To solve only one case in a fresh copy, run its `00_RUN_LINESEARCH_KEEP_OPEN.bat`; this performs the solver workflow only, not the set-level cumulative and tension processing.

Fresh runs resolve their inputs and code relative to the package. Completed logs and history records may retain absolute paths from the run location; keep them with their results.

## 3. Folder contents

The four case folders have the same layout. Their `Job-3.inp` files and configurations define the case-specific model. Diagnostic jobs and their pairing records are generated inside the case's `run/` tree.

| Location | Contents |
|---|---|
| `docs/` | `METHODS.md`: model conditions, remeshing, tension reconstruction and detailed code connections. |
| `RUN_ALL.bat` / `RUN_ALL.ps1` | Set-level launcher for four sequential solves and postprocessing. |
| `WT17-12/`, `MT17-12/`, `WT17-3/`, `MT17-3/` | Each contains `Job-3.inp`, `V58_CONFIG.json`, one solver BAT and four Python runtime files. |
| `<case>/run/` | Generated loading trials, remesh stages, solver INP/ODB pairs and accepted-state records. |
| `<case>/run/B69/chain/FINAL/` | Final status and matching solver copies named `FINAL_ANALYSIS.inp` and `FINAL_ANALYSIS.odb`. |
| `CUMULATIVE/` | Shared postprocessing code for this set. It is beside the four case folders, not inside them. |
| `CUMULATIVE/OUTPUT/<case>/` | Cumulative-stress ODB, selected-frame records and component CSV files. |
| `CUMULATIVE/PEDI1_AZ_OUTER_S11_ONLY/` | Wall-selection helper imported by the tension builder. A separate S11-only ODB is not required. |
| `CUMULATIVE/PEDI1_AZ_OUTER_MEMBRANE_NPM/<case>/` | Final tension ODB and `ELEMENT_MEMBRANE_NPM.csv`. The parent folder contains the builder and CAE display helper. |
| `_TEMP/`, `<case>/_TEMP/` and console logs | Generated temporary files and execution logs. |

See [Methods Section 4](docs/METHODS.md#4-code-implementation-and-handoffs) for the folder tree, generated records and code handoffs.

## 4. Source files at a glance

The solver BAT and four runtime Python files are stored in **each case folder**. The postprocessing code is shared under the set's `CUMULATIVE/` folder.

| File | Role |
|---|---|
| `RUN_ALL.bat` / `RUN_ALL.ps1` | Start the four cases, check their terminal results, then run cumulative and tension processing. |
| `00_RUN_LINESEARCH_KEEP_OPEN.bat` | Start the solver workflow from its own case folder. |
| `Job-3.inp` / `V58_CONFIG.json` | Define the starting model, diagnostic plastic tables and controller settings. |
| `V58_MAIN.py` | Coordinate initial loading, continuation, remeshing and completion. |
| `V58_FEEDBACK.py` | Write trial loads, coordinate main/diagnostic jobs and record accepted states. |
| `V58_REMESH.py` | Dispatch mesh, section, thickness and checking commands. |
| `V58_COMMON.py` | Implement main/diagnostic separation, element-history transfer, regional softening, remeshing and endpoint constraints. |
| `V58_FINAL_CUMULATIVE_ODB.py` | Find the accepted final job and create a separate cumulative ODB. |
| `V58_WHOLE_HISTORY.py` | Trace accepted meshes and sum layer-resolved stress contributions across resets. |
| `CREATE_S11_OUTER.py` | Identify PEDI1 and the outer AZ wall from named surfaces and sets. |
| `CREATE_MEMBRANE_NPM.py` | Convert reconstructed layer stresses into membrane tension and write the ODB and CSV. |
| `SET_MEMBRANE_GRAY_IN_CAE.py` | Display the tension field and color unassigned regions gray without changing the ODB. |

See [Modeling methods](docs/METHODS.md) for material values, boundary conditions, remeshing, code connections and references.
