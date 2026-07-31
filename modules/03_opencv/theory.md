# Module 03 — OpenCV và preprocessing đúng ngữ nghĩa

## Image I/O

`cv2.imread` mặc định trả BGR, trong khi PIL và nhiều model dùng RGB. Ảnh có thể grayscale, BGRA, 16-bit hoặc đọc lỗi (`None`). Orientation trong EXIF cũng có thể khiến kích thước hiển thị khác raw pixels.

Boundary đọc ảnh nên chuẩn hóa contract: color space, số channel, dtype, orientation và error policy. Không rải `cvtColor` khắp codebase.

## Resize

- Downsample ảnh tự nhiên: thường bắt đầu với `INTER_AREA`.
- Upsample: `INTER_LINEAR` hoặc `INTER_CUBIC` tùy chất lượng/tốc độ.
- Mask class ID: luôn nearest-neighbor để không sinh class giả.

Resize trực tiếp làm méo aspect ratio. Letterbox giữ tỉ lệ nhưng thêm padding; mọi annotation phải dùng cùng scale/pad và có phép inverse.

## Filtering và morphology

Blur là low-pass, có thể giảm noise nhưng xóa cạnh. Median tốt với salt-and-pepper; bilateral giữ cạnh nhưng đắt. Erosion/dilation phụ thuộc kernel, iteration và polarity foreground. Opening loại vật nhỏ; closing lấp khe nhỏ.

## Pipeline design

Mỗi transform nên có input/output contract, serializable parameters và khả năng chạy deterministic. Với transform thay đổi hình học, áp dụng đồng bộ lên image, box, mask và keypoint.

