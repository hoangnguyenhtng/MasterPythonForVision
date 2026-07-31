# Bài tập Module 08

## Bài 1 — CLI contract

CLI nhận file/folder, glob extension, recursive option, output JSONL và config. Exit code khác nhau cho config error, input error và internal error. Không overwrite output nếu thiếu flag rõ ràng.

## Bài 2 — Model adapter

Tạo protocol `ModelBackend` và adapter fake/ONNX (ONNX là optional). Adapter khai báo input layout/dtype/shape và model version; core pipeline không import runtime cụ thể.

## Bài 3 — Robust batch inference

Batch theo shape hoặc pad; một ảnh lỗi không làm mất kết quả ảnh khác theo policy. Mọi result giữ input ID và timing theo stage.

## Bài 4 — Regression gate

So sánh candidate với baseline: metric giảm tối đa cho phép, latency/RAM budget và schema compatibility. Trả exit code thất bại để dùng trong CI.

## Mini-project

Đóng gói inference service/CLI có config, structured logs, tests, benchmark và Dockerfile tùy chọn. Chạy được bằng fake backend mà không cần model proprietary.

