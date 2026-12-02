# Railway container and tarpaulin allocation — instance, demand generator and screening records

This repository accompanies

> P. Guo, M. Zheng, Z. Guo, *Certified Amortized Dual-Bound Screening for Railway Container and
> Tarpaulin Allocation* (2026).

It contains the synthetic railway instance, the MATLAB demand generator, the frozen
dual-supervised support bank and the per-batch measurement records needed to check the aggregate
numbers of the paper. The construction and training implementation is **not** part of this
release; see *Scope of this release*.

## Repository layout

| File | What it is |
|---|---|
| `links.csv` | 168 links x 11 columns: `Source, Destination, DistanceKm, TimeHour, DailyCapacity, Pre20, Pre40, PreTarp, Rec20, Rec40, RecTarp`. |
| `source_stocks.csv` | 14 rows: `Index, Station, Stock20, Stock40, StockTarp`. |
| `destination_stocks_budgets.csv` | 12 rows: `Index, Station, Local20, Local40, LocalTarp, BudgetTEU`. |
| `scenario_weights.csv` | 8 rows: `Scenario, Weight, CapacityMultiplier`. |
| `demand20.csv`, `demand40.csv`, `demand_tarp.csv` | 12 x 8 matrices without header (destinations x scenarios), in TEU for the container tables and in tarpaulins for the tarpaulin table. |
| `parameters.json` | Two seven-day stages, shortage and substitution penalties, substitution ratios, tarpaulin weights. |
| `generateTest.m`, `makeScenarioBatch.m`, `demo_generate_batch.m` | MATLAB demand generator: scenario batches and a small demonstration. |
| `trained_bank.npz` | Frozen bank: `G` (580, 8, 78) affine slopes and `B` (580, 8) intercepts, i.e. 8 scenario heads x 580 planes in 78 features. |
| `rolling_extended.csv` | 1,200 measured batches (3 pools x 400): exhaustive time, screening time, exact checks, selection regret, bound violation, chosen candidate index. |
| `rolling_summary.json` | Per-pool totals, cumulative break-even, checkpoints, means and maxima. |
| `representation.json`, `representation_screening.csv` | Timings of the three evaluation forms and the 60 replayed batches (20 per pool). |
| `gradient_results.json`, `gradient_protocol.json`, `gradient_seed*_screening.csv` | Capacity-matched gradient fit: per-seed errors, overestimates and screening replays. |
| `construction.json`, `data_meta.json`, `additional_audit.json` | Construction timings, instance metadata, dual-model audit values. |
| `verify_paper_numbers.py` | Recomputes every aggregate number of the paper from the files above. |
| `LICENSE`, `CITATION.cff`, `SHA256SUMS.txt` | Licence, citation metadata, and SHA-256 manifest of the files above. |

## Quick check

```bash
python verify_paper_numbers.py
```

The script prints each quantity next to its value in the paper and ends with
`RESULT: all checks passed`. It uses only the Python standard library and does not need the
construction or training code.

## Scope of this release

Released: the instance, the demand generator, the frozen bank, all per-batch screening records and
the aggregate results.

Not released: the candidate-level decision tensors, the dual-label generation and adaptive
enrichment code, the feature-map construction, the gradient-fitting implementation and the
per-seed checkpoints. These are available from the corresponding author on reasonable request, for
academic verification.

The exclusion is deliberate: the released records are sufficient to check every number in the
paper, while the construction path that produces the bank is not redistributed.

## Citation

If you use these files, please cite the paper and this repository. A `CITATION.cff` file is
included for GitHub's "Cite this repository" button.

## Licence

The MATLAB generator and the Python script are released under the MIT Licence. The instance
tables, the frozen bank and the measurement records are released under the Creative Commons
Attribution 4.0 International Licence (CC BY 4.0). See `LICENSE`.

## Contact

Corresponding author: Mingming Zheng — 2970756129@qq.com.
