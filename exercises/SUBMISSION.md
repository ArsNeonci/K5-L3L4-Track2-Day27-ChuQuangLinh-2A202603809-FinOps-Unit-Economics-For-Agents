# Bài nộp Ngày 27 · FinOps

Chu Quang Linh · 2A202603809 (theo tên thư mục bài nộp).

## Chạy lại

Từ thư mục gốc, dùng Python 3.10 trở lên:

```powershell
python -m pip install -r exercises/requirements.txt
python exercises/run_submission.py
```

Script chạy offline, không cần API key; tạo lại các bằng chứng và chạy toàn bộ test. Kết quả: **55/55 test pass**, không sửa file test. Dùng `-p no:cacheprovider` để tránh ghi cache pytest khi thư mục cache bị giới hạn quyền; tùy chọn này không bỏ test nào.

## Các thành phần bài nộp

| Thành phần | File |
|---|---|
| Trả lời đủ 7 bài và phân tích câu tùy chọn | [ANSWERS.md](ANSWERS.md) |
| Cost ledger 200 ticket của A/B | [cost_ledger.csv](cost_ledger.csv) |
| Tổng cost và cost per resolved ticket | [cost_summary.csv](cost_summary.csv) |
| Router Pareto, human cost = 0 | [pareto.csv](pareto.csv) |
| Quét lại với human cost $1,50 | [pareto_human_1_5.csv](pareto_human_1_5.csv) |
| Baseline và ngưỡng chọn của hai kịch bản | [cascade_sensitivity.json](results/cascade_sensitivity.json) |
| Showback tenant và feature, chỉ prod | [showback.md](showback.md) |
| Kết quả gate đủ 4 ứng viên và exit code | [gate_results.txt](gate_results.txt), [gate_results.csv](gate_results.csv) |
| Output chạy bài 1–6 | [results/](results/) |
| Kết quả test | [pytest.txt](results/pytest.txt) |

## Kết quả cần chú ý

- Haiku rẻ hơn 20 lần/call nhưng cấu hình B đắt hơn khoảng 3,93 lần/resolved ticket vì escalation sang người.
- Human cost = 0: cascade 0,6 đạt resolution 90,5%, tiết kiệm 75,64%/resolved so Sonnet. Human cost = $1,50: ngay cả cascade tốt nhất trong lưới cũng đắt hơn Sonnet trực tiếp.
- Ngưỡng semantic cache 0,85 có 87,5% false hit trong số hit; entity guard chặn toàn bộ false hit trên mẫu này.
- Log sampling giảm 5,856 lần, giữ đủ 98 ERROR.
- Gate: cascade PASS; Haiku FAIL chất lượng; scale-to-zero FAIL latency/TTFT; order ID trước FAIL không tiết kiệm. Các exit code 1 này là kết quả dự kiến, không phải lỗi triển khai.

Các số liệu dùng dữ liệu giả lập và bảng giá có sẵn trong đề. Phần đo llama.cpp và embedding API thật chưa chạy vì không có môi trường/model/API key được cung cấp; phần trả lời phân biệt rõ số đo offline với kế hoạch thí nghiệm.
