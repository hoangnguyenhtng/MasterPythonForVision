# Capstone — Vision system từ dữ liệu đến inference

## Chọn một đề tài

- Detection lỗi bề mặt sản phẩm.
- Segmentation vùng khuyết tật/tổn thương.
- OCR/rectification tài liệu hoặc đồng hồ công nghiệp.
- Multi-camera people/vehicle counting trên video.

## Deliverables bắt buộc

1. Problem statement: input/output, constraint, failure cost và metric thành công.
2. Versioned manifest + validator + leakage-safe split.
3. Baseline đơn giản và evaluator độc lập.
4. Training hoặc model adapter; seed/config/model metadata.
5. Inference CLI trên folder/video với structured output.
6. Tests cho geometry, preprocessing, metrics và smoke E2E.
7. Báo cáo error analysis tối thiểu 30 failure cases, phân nhóm nguyên nhân.
8. Benchmark latency p50/p95, throughput, peak RAM và environment.
9. README tái lập và demo ngắn.

## Milestones

- M1: schema, validator, split, baseline metric.
- M2: pipeline + model + evaluator.
- M3: error analysis và một cải tiến có ablation.
- M4: production CLI, tests, benchmark, documentation.

## Rubric

- Data integrity 20; evaluation 20; software design 20; model/error analysis 20; performance/reproducibility 15; communication 5.

Một capstone tốt không cần model lớn nhất. Nó cần chứng minh được dữ liệu đúng, metric đúng, cải tiến có bằng chứng và hệ thống chạy lại được.

