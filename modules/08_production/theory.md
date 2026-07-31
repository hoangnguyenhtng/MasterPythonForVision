# Module 08 — Production inference

## Boundary-first design

Tách pipeline thành adapter input, preprocess, model backend, postprocess và sink. Core logic làm việc với typed records, không phụ thuộc CLI/web framework. Validate config/schema ngay tại boundary và fail với thông báo có thể hành động.

## Observability

Log có cấu trúc gồm request/image ID, stage, latency, model version và error code; không log dữ liệu nhạy cảm mặc định. Metric tối thiểu: request count, error rate, queue depth, stage latency, input drift signals.

## Reliability

- Timeout và resource limits.
- Error policy theo item hay toàn batch.
- Atomic write cho output/artifact.
- Health check phân biệt process sống và model thực sự sẵn sàng.
- Model/config/data contract có version.

## Testing pyramid

Unit test toán học và edge cases; integration test với model giả/nhỏ; golden test cho vài input versioned; end-to-end smoke test CLI. Golden output float dùng tolerance, không so byte mù quáng.

