# Arabidopsis AZ simulation distribution R2

## 1. Folder contents

- `01_EP/`: four cases with linear-elastic structural solves, separate elastoplastic PEEQ diagnostics and independent AZ softening.
- `02_ELASTIC/`: four pure linear-elastic cases with diagnostic PEEQ and softening disabled.
- New solver and postprocessing results are generated inside each set. Previous copied reference results are not used by this package.
- Both sets contain case-local `Job-3.inp`, configuration JSON, BAT launcher, four runtime Python modules, postprocessing code and documentation.
- Test, monitoring and collection scripts are not part of this distribution.

In the existing folder and file names, `WT` denotes wild type and `MT` denotes *abcg1 abcg16*. The folders `MT17-3/` and `MT17-12/` correspond to *abcg1 abcg16* 17-3 and *abcg1 abcg16* 17-12, respectively. Existing names are retained so that scripts and result links continue to work.

## 2. Conditions

- Initial Young's moduli: cell wall 15.48 MPa; cuticle 61.50 MPa. Poisson's ratio: 0.49.
- EP diagnostic source yield ratio: 0.175. Each AZ set independently becomes ready when at least 50% of its elements have cumulative diagnostic PEEQ > 0.01.
- Ready sets switch both layers at the next remesh. Retained stiffness factors: 0.36 and 0.45.
- Individual equivalent-lambda completion band: 0.95–1.05.
- Material, pressure, remeshing, thickness and boundary-condition code is unchanged from the validated source snapshot.
- R2 changes postprocessing lineage selection only. The accepted source ODB and frame identify each mesh reset; input hashes, node coordinates and element connectivity still validate that link. Similar coordinates do not cause a reset to be skipped or counted twice. Conflicting records stop postprocessing.

## 3. Run a fresh set

1. Keep the package in a short ASCII-only path, such as this `Distribution_R2` folder. Avoid non-ASCII directory names because Abaqus Python 2.7 path handling is not uniformly Unicode-safe.
2. Ensure `abaqus` is available on PATH.
3. Run that set's `RUN_ALL.bat`. It runs four cases and then creates cumulative stress and membrane-tension ODBs.
4. The launcher refuses existing case `run` folders to prevent mixing old and new results. Do not start duplicate batches.

The fresh validation invokes `01_EP/RUN_ALL.bat` and then `02_ELASTIC/RUN_ALL.bat`, without `PostOnly` or reuse of completed cases. All eight cases, including wild type 17-12 and *abcg1 abcg16* 17-12, start from their local `Job-3.inp`. Previous runs remain outside this package in `Final_261129/Distribution`. External verification scripts are not part of the package.

## 4. View completed results

**Reference comparisons.** The median summaries in the [EP comparison table](01_EP/CUMULATIVE/PEDI1_AZ_OUTER_MEMBRANE_NPM/COMPARISON_NPM_KO.md) and [elastic comparison table](02_ELASTIC/CUMULATIVE/PEDI1_AZ_OUTER_MEMBRANE_NPM/COMPARISON_NPM_KO.md) were used only for rough comparison between cases. They were not used as data in the study's analyses.

- Each `<set>/<case>/run/V77_FINAL_RESULT.json` identifies that fresh run's final accepted ODB. Its matching `.inp` and `.sta` are in the same directory as the ODB.
- `<set>/CUMULATIVE/OUTPUT/` contains reconstructed cumulative results after all four cases complete.
- `<set>/CUMULATIVE/PEDI1_AZ_OUTER_MEMBRANE_NPM/` contains generated membrane-tension ODBs and element CSVs.
- Open the solver ODB for the final segment response. Open the membrane ODB and select `N11_ACC_APPROX` for reconstructed membrane tension in N/m. The solver ODB alone is not the cumulative-tension result.
- Intermediate geometry, diagnostic and accepted-state histories remain under each case's `run` folder. They belong to this fresh run, not to an earlier archived result.
