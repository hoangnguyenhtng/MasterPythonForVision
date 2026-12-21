# Master Python for Vision AI Engineer

Lộ trình thực hành Python dành cho kỹ sư Computer Vision: viết code đúng, đo được, kiểm thử được và đủ sạch để đưa vào production.

## Kết quả đầu ra

Sau khi hoàn thành, bạn có thể:

- thao tác ảnh và tensor hiệu quả bằng NumPy/OpenCV;
- thiết kế pipeline tiền xử lý, augmentation và data loading có thể tái lập;
- triển khai các phép biến đổi hình học, calibration và coordinate mapping;
- đánh giá classification/detection/segmentation đúng cách;
- profile, tối ưu và đóng gói một inference pipeline;
- viết type hint, test, logging, config và CLI theo chuẩn dự án thực tế.

## Cách học

Mỗi module gồm `theory.md` và `exercises.md`. Học theo vòng lặp:

1. Đọc lý thuyết và tự chạy các ví dụ nhỏ.
2. Làm bài không xem gợi ý trong ít nhất 30 phút.
3. Viết test cho edge cases trước khi tối ưu.
4. Ghi benchmark và kết luận vào learning journal.
5. Chỉ chuyển module khi đạt Definition of Done.

## Lộ trình notebook 16 tuần

| Giai đoạn | Tuần | Sản phẩm chính |
|---|---:|---|
| Python Engineering | 1–4 | Detection Processor, Batch Processor, Inspection Engine |
| NumPy/OpenCV | 5–9 | Threshold Lab, Shape Station, Difference Inspector |
| Calibration/Robot | 10 | Label Center Offset System |
| PyQt/Industrial integration | 11–13 | Live GUI, ROI/recipe, PLC simulator |
| YOLO/AI deployment | 14–15 | Factory Detector, Precision Locator |
| Capstone | 16 | Complete Vision Inspection System |

Chi tiết tiến độ nằm tại [SYLLABUS.md](SYLLABUS.md). Nếu cần ôn nền tảng, bắt đầu bằng
[`notebooks/00_basic_review.ipynb`](notebooks/00_basic_review.ipynb), sau đó làm
[`notebooks/00_diagnostic.ipynb`](notebooks/00_diagnostic.ipynb) để chọn tuần xuất phát theo rubric.
Các file Markdown trong `modules/` là tài liệu tham khảo cô đọng; notebook là curriculum chính.

Mỗi notebook gồm lý thuyết, ví dụ chạy được, câu hỏi kiểm tra hiểu bài, bài tập, test template,
project nhà máy, acceptance criteria và exit ticket. Tạo lại notebook bằng:

```powershell
python tools/generate_notebooks.py
```

## Quy ước làm bài

- Không sửa input ngoài ý muốn; ghi rõ shape, dtype, color space trong docstring.
- Seed mọi nguồn ngẫu nhiên khi cần tái lập.
- Không tối ưu theo cảm giác: luôn có baseline và benchmark.
- Mỗi hàm xử lý ảnh phải có ít nhất test cho ảnh rỗng/sai shape, grayscale, RGB/BGR và dtype bất thường khi phù hợp.
- Tọa độ box dùng quy ước half-open `[x1, y1, x2, y2)` trừ khi đề bài nói khác.

## Thiết lập nhanh

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
pytest -q
```
