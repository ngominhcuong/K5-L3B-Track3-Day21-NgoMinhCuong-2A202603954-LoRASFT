# Data card · chỉ cho đường tự do

## Dữ liệu train
- Nguồn: Bộ dữ liệu công khai `suneeldk/text-json` trên Hugging Face (`https://huggingface.co/datasets/suneeldk/text-json`, file `dataset.jsonl`), chuẩn hóa bằng script `tools/prepare_text_json.py`.
- License, quyền dùng: `Apache-2.0` — cho phép tải, tiền xử lý, fine-tune và sử dụng tự do cho mục đích học tập và nghiên cứu.
- Số example → số row: 1695 → 1695 (tách 85% từ 2000 dòng gốc, mask `last`) · token p50 / p95: 194 / 262 (max 436) · share được tính loss: 31.5% (0.3145).
- Đã làm sạch gì, bỏ gì, vì sao: Sửa lỗi giải mã UTF-8 trên 4 dòng chứa byte `cp1252` (ví dụ ký tự `£`), tách trường `"text"` thành `system` + `prompt` (`### Input` & `### Schema`) + `completion` (`### Output`), kiểm tra 100% schema và output là JSON hợp lệ, chuẩn hóa chuỗi JSON và kiểm tra khử trùng (0 dòng trùng, 0 dòng bị bỏ).

## Benchmark
- Đo cái gì, vì sao quan trọng với nhóm: Đo khả năng trích xuất thông tin từ văn bản tự nhiên sang đúng một đối tượng JSON khớp schema cho trước trên các schema hoàn toàn mới — bài toán thực tế rất phổ biến khi triển khai model nhỏ (0.6B) cho pipeline dữ liệu có cấu trúc.
- Nguồn và số item: Tách 15% held-out từ `suneeldk/text-json` (`data/custom/dev.jsonl`, tổng 305 item; bước 3 đo trên 50 item đầu với `k = 3`, bước 4 đo trên 30 item đầu) · scorer: `json` · ngưỡng PASS: 1.0 (mọi key của reference phải có mặt và khớp giá trị).
- Vì sao benchmark là held-out: Tách theo `group = schema-<hash>` (mỗi trong 53 schema chỉ nằm trọn ở train hoặc dev), nên toàn bộ 305 item dev đều thuộc các schema chưa từng xuất hiện lúc train; overlap `exact / near / same_group = 0 / 0 / 0` (trên cả 305 item và trên 50 item chạy bước 3).
- Scorer có thể sai ở đâu (đúng mà bị chấm sai, sai mà vẫn qua):
  - *Đúng mà bị chấm sai (False Negative):* Scorer `json` so sánh khớp chính xác chuỗi sau chuẩn hóa (`norm`), nên các trường mô tả tự do (như `title`, `description`, `changes`) nếu model diễn đạt đúng ý nhưng khác từ ngữ với đáp án vẫn bị chấm FAIL.
  - *Sai mà vẫn qua (False Positive):* Scorer `json` kiểm tra dạng subset (cho phép thừa key ngoài reference), nên nếu model bịa thêm trường không có trong schema nhưng khớp hết các trường gốc thì vẫn PASS.

## Regression
- Đo thứ gì không được train: LogiX SQL (`logix-sql`, mặc định của lab, dùng prompt `few`-shot trên cùng `k = 3`) để kiểm tra xem việc ép model 0.6B chỉ xuất JSON có làm hỏng khả năng sinh câu truy vấn `SELECT` trong khối ```` ```sql ```` hay không.
