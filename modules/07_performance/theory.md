# Module 07 — Performance và concurrency

## Đo trước khi tối ưu

Latency end-to-end gồm decode, preprocess, transfer, inference, postprocess và serialize. Throughput không phải nghịch đảo latency khi có batching/concurrency. Báo median và percentile, warm-up, số lần lặp, input shape và phần cứng.

## CPU, I/O và GIL

Thread phù hợp I/O hoặc native operations nhả GIL; process phù hợp Python CPU-bound nhưng có chi phí serialize/copy và khởi động. NumPy/OpenCV có thể tự dùng thread, gây oversubscription khi kết hợp thread pool.

## Memory

RAM peak thường đến từ prefetch, batch, temporary array và giữ reference ngoài ý muốn. Bounded queue cung cấp backpressure. Reuse buffer chỉ an toàn khi ownership rõ ràng.

## Tối ưu theo tầng

1. Loại công việc thừa và I/O lặp.
2. Chọn thuật toán/shape/batch hợp lý.
3. Vectorize và giảm allocation.
4. Pipeline/concurrency.
5. Chỉ sau đó cân nhắc compiler/native code.

