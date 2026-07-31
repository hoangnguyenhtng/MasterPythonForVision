# Bài tập Module 07

## Bài 1 — Benchmark harness

Viết utility warm-up + repeat, thu median/p90/p99, throughput và metadata. Tránh để setup/random generation trong vùng đo. Xuất JSON để so sánh regression.

## Bài 2 — Profile pipeline

Profile decode → resize → normalize → fake inference → NMS. Tách wall time theo stage và peak RSS. Xác định top bottleneck bằng evidence.

## Bài 3 — Producer/consumer

Pipeline bounded queue: reader, preprocessing workers, inference consumer. Bảo toàn input order ở output, propagate exception, shutdown không deadlock.

## Bài 4 — Memory experiment

So sánh slice view, `.copy()`, transpose non-contiguous và contiguous conversion trên ảnh lớn. Đo thời gian/RAM và chứng minh mutation-sharing bằng test.

## Challenge

Tăng throughput ít nhất 2× so với baseline synthetic pipeline mà output numerically equivalent. Nộp before/after benchmark, profile và giải thích trade-off latency/RAM/complexity.

