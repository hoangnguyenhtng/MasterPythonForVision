# Bài tập Module 05

## Bài 1 — Dataset validator

Validate manifest JSONL và ảnh: tồn tại, decode được, kích thước khớp, annotation hợp lệ. Xuất machine-readable JSON và human-readable Markdown. Có chế độ fail-fast và collect-all.

## Bài 2 — Duplicate detection

Tìm exact duplicate bằng cryptographic hash và near-duplicate bằng perceptual hash. Tạo synthetic variants resize/JPEG/brightness để đo false positive/negative theo threshold.

## Bài 3 — Group split

Split train/val/test giữ toàn bộ group cùng split, gần đúng class distribution và tái lập theo seed. Viết assertion chứng minh không group leakage.

## Bài 4 — Data audit

Báo cáo class/image/instance count, width-height/aspect ratio, object area ratio, ảnh không annotation, corruption và leakage. Đề xuất hành động dựa trên số liệu, không chỉ tạo chart.

## Mini-project

Viết converter COCO subset ↔ internal schema. Round-trip không làm mất image/category/box semantics; ghi rõ phần metadata không thể bảo toàn.

