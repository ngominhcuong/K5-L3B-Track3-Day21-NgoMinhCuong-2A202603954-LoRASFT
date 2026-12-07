# Mask audit · đường tự do · data/custom/text_json.jsonl · row tj-0006

## Phần được tính loss (72 / 218 token)

```text
{"service": "frontend", "version": "2.3.1", "environment": "staging", "deployed_by": "John Doe", "timestamp": "2023-06-05T14:00:00Z", "status": "success", "changes": ["No changes specified"]}<|im_end|>
```

## Phần chỉ là context (trích)

```text
<|im_start|>system
Extract information from the input text into a single valid JSON object strictly following the given schema. Use null for missing fields. Output JSON only, no explanation.<|im_end|>
<|im_start|>user
### Input: Deployed version 2.3.1 in staging for the frontend service by John Doe on June 5, 2023 at 14:00.
### Schema: {"service": "string", "version": "string", "environment": "production|staging|dev", "deployed_by": "string|null", "timestamp": "ISO datetime", "status": "success|failed|rollback", "changes": ["string"]}<|im_end|>
<|im_start|>assistant
<think>

</think>



```

| Kiểm tra | Kết quả |
|---|---|
| examples → rows | 1695 → 1695 (mask last) |
| tokens per row (p50 / p95 / max) | 194 / 262 / 436 |
| supervised share of all tokens | 31.5% |
| rows skipped | 0 |
| this row: supervised tokens | 72 / 218 |
| tool results supervised? | False |
| benchmark | 305 items · scorer json |
| overlap train ↔ bench (exact / near / same group) | 0 / 0 / 0 |

## Nhận xét của bạn

Dữ liệu được lấy từ bộ `suneeldk/text-json` trên Hugging Face (license Apache-2.0, 2,000 mẫu trên 53 schema), chuẩn hóa qua `tools/prepare_text_json.py` và tách thành 1,695 dòng train / 305 item dev theo từng schema (`group`). Loss chỉ được tính trên đúng phần JSON đầu ra và token kết thúc `<|im_end|>` của lượt `assistant` (72/218 token ở dòng mẫu `tj-0006`, trung bình 31.5% toàn tập train). Toàn bộ `system` prompt, `user` input/schema, khung `<think></think>` và lượt `tool` (`tool results supervised? = False`) đều bị gán `-100` để model chỉ học sinh JSON đúng schema chứ không học thuộc lòng đề bài hay tự bịa observation. Việc tách theo `group` (schema) đảm bảo benchmark là held-out thực sự trên các schema chưa từng gặp lúc train, với chỉ số overlap `exact / near / same_group = 0 / 0 / 0`.
