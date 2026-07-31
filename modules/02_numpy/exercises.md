# Bài tập Module 02

## Bài 1 — Normalize batch

Nhận batch NHWC uint8, trả NCHW float32 đã normalize. Không loop theo pixel; không mutate input; validate C=3. So sánh với reference loop.

## Bài 2 — IoU matrix

Tính ma trận IoU shape `(N, M)` giữa hai tập box xyxy half-open bằng broadcasting. Xử lý N/M bằng 0, box degenerate và tọa độ âm.

## Bài 3 — Bilinear sampling

Tự cài bilinear sampler cho một ảnh và danh sách điểm float. Định nghĩa rõ border policy. So sánh với OpenCV trong tolerance.

## Bài 4 — Online statistics

Tính mean/std theo channel trên stream ảnh khác kích thước mà không nối pixel vào một array khổng lồ. Dùng cách gộp count/mean/M2 ổn định số.

## Benchmark

So sánh loop pixel, loop theo ảnh và vectorization cho batch 32 ảnh 640×640. Warm-up, chạy ít nhất 20 lần, báo median/p95 và peak memory. Giải thích khi vectorization không còn thắng.

