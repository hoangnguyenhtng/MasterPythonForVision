# Bài tập Module 00

## Diagnostic

Viết `scripts/doctor.py` in JSON gồm Python version, platform, CPU count, RAM, NumPy/OpenCV version và trạng thái CUDA nếu có. Chương trình phải vẫn chạy khi optional dependency vắng mặt.

## Bài 1 — Reproducible random sample

Viết context manager tạm thời đặt seed cho `random` và NumPy rồi khôi phục state cũ khi thoát context. Test nested context và exception trong block.

## Bài 2 — Config validation

Tạo dataclass `InferenceConfig` gồm `image_size`, `batch_size`, `score_threshold`, `device`. Reject size/batch không dương và threshold ngoài `[0, 1]`.

## Mini-project

Tạo skeleton package `visionlab`, CLI `python -m visionlab --help`, test smoke và lệnh lint/type-check. Ghi một file `RUNBOOK.md` để người mới clone repo chạy được trong 10 phút.

**Definition of Done:** chạy được trong môi trường mới; lỗi dependency có thông báo hành động cụ thể; không hard-code đường dẫn máy cá nhân.

