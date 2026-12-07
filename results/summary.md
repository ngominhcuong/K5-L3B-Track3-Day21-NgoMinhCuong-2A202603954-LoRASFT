# Kết quả bước 3 · đường tự do

| run | contract | mode | pass^1 | pass^k | format | prompt tok/call | tok/solved | label |
|---|---|---|---|---|---|---|---|---|
| base-custom-zero | custom | zero | 0.09 | 0.06 | — | 138 | 2252 | live |
| base-custom-few | custom | few | 0.13 | 0.12 | — | 707 | 6051 | live |
| base-sql-few | sql | few | 0.24 | 0.14 | 0.69 | 471 | 2106 | live |
| adapted-custom-zero | custom | zero | 0.23 | 0.16 | — | 138 | 870 | live |
| adapted-sql-few | sql | few | 0.00 | 0.00 | 0.00 | 471 | — | live |

```json
{
 "track": "free",
 "trained_contract": "custom",
 "bench": "data/custom/dev.jsonl",
 "data": "data/custom/train.jsonl",
 "model": "Qwen/Qwen3-0.6B",
 "best_base_prompt": "few",
 "k": 3,
 "n_items": 50,
 "shots": 4,
 "pass_k": {
  "base_best": 0.12,
  "adapted": 0.16
 },
 "mean_score": {
  "base_best": 0.1267,
  "adapted": 0.2267
 },
 "tokens_per_solved": {
  "base_best": 6051,
  "adapted": 870
 },
 "regression": {
  "contract": "sql",
  "base": 0.14,
  "adapted": 0.0,
  "delta": -0.14
 },
 "overlap": {
  "items": 50,
  "exact": 0,
  "near": 0,
  "same_group": 0,
  "examples": []
 }
}
```
