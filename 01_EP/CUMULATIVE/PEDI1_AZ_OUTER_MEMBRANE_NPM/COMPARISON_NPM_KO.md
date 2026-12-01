# Cumulative meridional membrane tension comparison (approximate)

**For reference only.** The median summaries in this table were used only for a rough comparison between cases. They were not used as data in the study's analyses.

Units: µN/µm (= N/m; numerically identical). Values are calculated as cumulative S11 multiplied by each layer's reference thickness from the final submitted analysis INP, with the cell-wall and cuticle contributions summed.
Thicknesses are reference values at the last remesh, not the actual deformed thickness STH at the final increment.
Stresses are surface values stored for each layer. These estimates are neither the exact section-integrated force SF1 nor the final force transmitted at equilibrium.
Positive values indicate tension; negative values indicate compression. No absolute-value transformation or positive-only filtering was applied.

In the existing folder and file names, `WT` denotes wild type and `MT` denotes *abcg1 abcg16*. The folders `MT17-3/` and `MT17-12/` correspond to *abcg1 abcg16* 17-3 and *abcg1 abcg16* 17-12, respectively. Existing names are retained so that scripts and result links continue to work.

| Case | AZ cell wall | AZ cuticle | AZ total | PEDI1 cell wall | PEDI1 cuticle | PEDI1 total |
|---|---:|---:|---:|---:|---:|---:|
| wild type 17-12 | 1.114166 | 2.781249 | 3.807321 | 0.587187 | 1.018541 | 1.593575 |
| *abcg1 abcg16* 17-12 | 1.043785 | 1.184983 | 2.206412 | 0.436856 | 0.751724 | 1.180981 |
| wild type 17-3 | 0.697669 | 1.919532 | 2.617775 | 0.461886 | 0.796211 | 1.251586 |
| *abcg1 abcg16* 17-3 | 0.399911 | 0.164666 | 0.565298 | 0.112578 | 0.179405 | 0.296189 |

For this reference table, AZ values are the median of the 15 regional medians, each calculated over the elements in that region. PEDI1 values are medians over its elements.
For this reference table, totals are calculated by summing the cell-wall and cuticle contributions for each element before taking the median.
The original analysis ODB and full cumulative ODB were left unchanged. New fields were added only to the last frame.
