| Configuration | Accuracy | Input tokens | Output tokens | Model calls | Large answers | Cache hits (wrong) | Latency (s) | Overhead (ms) | Energy (Wh, est.) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| large_plain | 85.0% | 13997 | 11650 | 80 | 80 | 0 (0) | 9.82 | 0.9 | 4.43 |
| large_direct | 78.8% | 15357 | 5230 | 80 | 80 | 0 (0) | 4.96 | 0.8 | 2.24 |
| small_direct | 43.8% | 15486 | 499 | 80 | 0 | 0 (0) | 0.62 | 0.9 | 0.27 |
| full | 83.8% | 22409 | 13336 | 94 | 56 | 12 (1) | 11.70 | 43.1 | 5.26 |
| no_optimize | 85.0% | 22420 | 13080 | 94 | 56 | 12 (1) | 11.64 | 41.6 | 5.24 |
| no_cache | 83.8% | 15981 | 13963 | 80 | 63 | 0 (0) | 11.22 | 5.2 | 5.06 |
| no_route | 86.2% | 22363 | 13470 | 94 | 68 | 12 (1) | 11.92 | 41.1 | 5.36 |
| no_strategy | 82.5% | 21216 | 10420 | 95 | 55 | 13 (2) | 9.61 | 39.1 | 4.32 |
| no_validate | 83.8% | 22409 | 13336 | 94 | 56 | 12 (1) | 11.54 | 38.4 | 5.19 |

| Full system compared with | Accuracy change, points (95% CI) | Energy saving (95% CI) | Saves energy | Quality within margin |
|---|---:|---:|---|---|
| large_plain | -1.2 (-7.8 to +5.1) | -18.9% (-41.4% to -2.9%) | no | yes |
| large_direct | +5.0 (-4.7 to +15.0) | -135.5% (-210.6% to -82.2%) | no | yes |
