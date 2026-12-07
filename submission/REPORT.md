# LAB 21 · Báo cáo (1 trang)

Nhóm: Ngô Minh Cường (cá nhân) · Máy: Colab T4 GPU (15 GB VRAM) · Adapter: live do cá nhân train
Đường: tự do (dữ liệu & benchmark tách held-out từ `suneeldk/text-json`, Apache-2.0) · Model: `Qwen/Qwen3-0.6B`
Repo: `K5-L3B-Track3-Day21-NgoMinhCuong-2A202603954-LoRASFT` · Thành viên và đóng góp: xem `TEAM.md`
Link adapter / GGUF: https://drive.google.com/drive/folders/1iMIq5xuOvR5LdK-uVA33mHoFrPsQ0VDq?usp=sharing · Công cụ AI đã dùng: Antigravity / Gemini (hỗ trợ viết script chuẩn hóa dữ liệu, cấu hình Colab và tổng hợp báo cáo từ số liệu thật trong `results/`)

## 1 · Mask audit
Loss chỉ được tính trên phần JSON đầu ra và token `<|im_end|>` của lượt `assistant` (72/218 token ở dòng mẫu `tj-0006`, trung bình 31.5% toàn tập train). Toàn bộ `system` prompt, `user` input/schema, thẻ `<think></think>` và lượt `tool` (`tool results supervised? = False`) đều bị loại khỏi loss để model không học thuộc đề bài hay tự bịa observation; tập train/dev tách theo `group` (schema) có overlap `0 / 0 / 0`.

## 2 · Train
Config: LoRA `r=16`, `α=32`, `target_modules=all-linear`, `lr=2e-4`, `epochs=1`, `effective_batch=8`, `max_length=1536`, `seed=21` · rows: 1695 (0 skipped) · thời gian: chạy live trên Colab T4 (~5 phút; chi tiết trong `adapters/textjson-lora/train_meta.json` trên link Drive).
Training loss giảm trong quá trình học, nhưng không dùng loss để kết luận vì loss thấp chỉ cho biết model khớp token trên tập train chứ không chứng minh model tổng quát sang các schema chưa từng thấy hay giữ được định dạng ở tác vụ khác.

## 3 · Base vs adapted trên cùng dev task / benchmark item IDs (k = 3, n = 50)

| | prompt | pass^k | tokens / solved |
|---|---|---|---|
| base (prompt tốt nhất) | few (4-shot) | 0.12 | 6051 |
| adapted | zero | 0.16 | 870 |
| regression: contract còn lại (LogiX SQL) | base → adapted (`few`) | 0.14 → 0.00 | |

Kết luận: Trên 50 item held-out thuộc các schema chưa từng gặp (`suneeldk/text-json`), LoRA fine-tune (`zero`-shot) **thắng** baseline mạnh nhất của base (`few`-shot): `pass^3` tăng từ `0.12` lên `0.16` (`pass^1` tăng từ `0.13` lên `0.23`), đồng thời giảm chi phí token cho mỗi item giải được xuống gần **7 lần** (`6051 → 870` tokens/solved) nhờ bỏ được 4 ví dụ trong prompt (`707 → 138` prompt tokens/call). Tuy nhiên cái giá phải trả là **regression nặng** trên tác vụ không được train (LogiX SQL): `pass^3` tụt từ `0.14` xuống `0.00` và tỉ lệ đúng format ```` ```sql ```` tụt từ `0.69` xuống `0.00` do adapter bị kéo quá mạnh về hành vi "chỉ xuất JSON".

## 4 · Export
| file | MB | pass^k (30 items) |
|---|---|---|
| trước export (HF) | — | 0.0333 (`pass^1` 0.0889) |
| `custom-f16.gguf` | 1198.2 | 0.0333 (`pass^1` 0.0778) |
| `custom-Q8_0.gguf` | 639.4 | 0.0333 (`pass^1` 0.0778) |
| `custom-Q4_K_M.gguf` | 396.7 | 0.0333 (`pass^1` 0.0333) |

Chat template đã được lưu đầy đủ trong file GGUF (`template_in_gguf = true`) và `pass^3` trên 30 item dev giữ nguyên `0.0333` sau khi merge và lượng tử hóa. Tuy nhiên nhìn vào `pass^1`, bản `Q8_0` giữ gần như trọn vẹn hiệu năng so với `f16` và HF (`0.0778` vs `0.0889`) với dung lượng giảm gần một nửa, còn bản `Q4_K_M` làm tụt `pass^1` xuống `0.0333`, cho thấy lượng tử hóa 4-bit trên model nhỏ 0.6B gây suy giảm độ ổn định.

## 5 · Điều chúng tôi chưa chắc
Phép đo bước 3 chỉ chạy trên 50/305 item dev và bước 4 chạy trên 30/305 item với 1 seed train duy nhất (`seed=21`) và `k = 3` (`temperature=0.7`), nên sai số thống kê còn lớn (mỗi item lệch tương ứng 0.02 ở bước 3 và 0.033 ở bước 4). Ngoài ra, điểm tuyệt đối của cả base và adapted vẫn thấp (`0.12–0.16`) một phần vì scorer `json` đòi khớp chính xác từng chuỗi ở cả các trường mô tả tự do, chưa phân biệt được lỗi sai cấu trúc với lỗi diễn đạt đồng nghĩa.
