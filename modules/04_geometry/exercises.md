# Bài tập Module 04

## Bài 1 — Coordinate contracts

Viết convert `xywh ↔ xyxy ↔ cxcywh`, absolute ↔ normalized. Round-trip test và test box chạm biên. Không ép int giữa pipeline.

## Bài 2 — Transform points/boxes

Áp dụng affine/homography lên keypoints. Với box, transform bốn góc rồi lấy enclosing axis-aligned box. Xử lý điểm có homogeneous denominator gần 0.

## Bài 3 — Perspective rectification

Nhận bốn góc tài liệu theo thứ tự bất kỳ, sắp xếp ổn định và warp thành rectangle. Phát hiện input self-intersect/degenerate.

## Bài 4 — RANSAC experiment

Sinh correspondence synthetic có noise/outlier, estimate homography với nhiều threshold. Vẽ hoặc ghi bảng threshold, inlier ratio, median reprojection error và lỗi trên ground truth points.

## Challenge

Calibrate camera từ ảnh chessboard của chính bạn. Báo RMS error, per-image reprojection error; loại ảnh xấu dựa trên tiêu chí định lượng rồi calibrate lại.

