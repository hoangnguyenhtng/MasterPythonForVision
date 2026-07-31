# Module 02 — NumPy, bộ nhớ và vectorization

## Shape, dtype, strides

Ảnh thường có shape `H×W×C`; batch là `N×H×W×C` hoặc `N×C×H×W`. `dtype` quyết định miền giá trị và bộ nhớ. Phép toán `uint8` có thể overflow; chuyển sang float trước normalize hoặc trừ.

Strides mô tả bước byte khi di chuyển mỗi trục. Slice thường là **view**, advanced indexing thường tạo **copy**. `transpose` có thể tạo array non-contiguous; backend native đôi khi buộc copy ngầm. Kiểm tra `arr.flags.c_contiguous` ở boundary nhạy hiệu năng.

## Broadcasting

NumPy so kích thước từ phải sang trái; hai chiều tương thích nếu bằng nhau hoặc một bên là 1. Với normalize RGB:

```python
x = image.astype(np.float32) / 255.0
x = (x - mean[None, None, :]) / std[None, None, :]
```

Hãy kiểm tra color order trước khi dùng mean/std. Broadcasting sai vẫn có thể chạy và tạo kết quả hợp lệ về shape nhưng sai ngữ nghĩa.

## Vectorization và allocation

Vectorization chuyển loop sang native code, nhưng expression phức tạp có thể sinh nhiều temporary array. Dùng `out=`, in-place có chủ đích hoặc xử lý theo chunk khi RAM là bottleneck. Không hy sinh correctness trước benchmark.

## Numerical stability

- Dùng epsilon có quan hệ với dtype, không chọn mù quáng.
- Softmax ổn định: trừ max trước `exp`.
- Accumulate pixel statistics bằng float64 hoặc thuật toán online.
- So sánh float bằng tolerance, không dùng equality tuyệt đối.

