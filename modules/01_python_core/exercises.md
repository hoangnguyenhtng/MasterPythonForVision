# Bài tập Module 01

## Bài 1 — ImageRecord

Tạo immutable dataclass gồm `image_id`, `path`, `width`, `height`, `split`, `labels`. Validate kích thước dương, split thuộc train/val/test và path dùng `pathlib.Path`.

## Bài 2 — Manifest streaming

Viết generator đọc JSONL thành `ImageRecord`. Hỗ trợ policy `raise`, `skip`, `collect`; luôn trả thống kê số dòng hợp lệ/lỗi mà không load cả file.

## Bài 3 — Generic batching

Viết `batched(iterable, batch_size, drop_last=False)` hoạt động với generator vô hạn. Test size 1, input rỗng, batch cuối và batch size sai.

## Bài 4 — Backend protocol

Định nghĩa `Predictor` protocol và hai fake backend. Viết pipeline không cần biết backend cụ thể. Type-check bằng mypy.

## Challenge

Viết LRU cache thread-safe cho ảnh decoded, giới hạn theo tổng số byte thay vì số item. Thảo luận trade-off copy vs trả reference.

