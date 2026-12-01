# Cumulative meridional membrane tension comparison (approximate)

**For reference only.** The median summaries in this table were used only for a rough comparison between cases. They were not used as data in the study's analyses.

Units: µN/µm (= N/m; numerically identical). Values are calculated as cumulative S11 multiplied by each layer's reference thickness from the final submitted analysis INP, with the cell-wall and cuticle contributions summed.
Thicknesses are reference values at the last remesh, not the actual deformed thickness STH at the final increment.
Stresses are surface values stored for each layer. These estimates are neither the exact section-integrated force SF1 nor the final force transmitted at equilibrium.
Positive values indicate tension; negative values indicate compression. No absolute-value transformation or positive-only filtering was applied.

In the existing folder and file names, `WT` denotes wild type and `MT` denotes *abcg1 abcg16*. The folders `MT17-3/` and `MT17-12/` correspond to *abcg1 abcg16* 17-3 and *abcg1 abcg16* 17-12, respectively. Existing names are retained so that scripts and result links continue to work.

| Case | AZ cell wall | AZ cuticle | AZ total | PEDI1 cell wall | PEDI1 cuticle | PEDI1 total |
|---|---:|---:|---:|---:|---:|---:|
| wild type 17-12 | 1.558237 | 3.315596 | 4.880187 | 0.660531 | 1.156005 | 1.805537 |
| *abcg1 abcg16* 17-12 | 1.603557 | 1.503491 | 3.094035 | 0.478607 | 0.819179 | 1.290850 |
| wild type 17-3 | 1.018975 | 2.517204 | 3.529657 | 0.504471 | 0.867095 | 1.365467 |
| *abcg1 abcg16* 17-3 | 0.888044 | 0.301098 | 1.192074 | 0.186124 | 0.297827 | 0.475608 |

For this reference table, AZ values are the median of the 15 regional medians, each calculated over the elements in that region. PEDI1 values are medians over its elements.
For this reference table, totals are calculated by summing the cell-wall and cuticle contributions for each element before taking the median.
The original analysis ODB and full cumulative ODB were left unchanged. New fields were added only to the last frame.
