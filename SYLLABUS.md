# Syllabus 16 tuần — Industrial Vision AI Engineer

Mức tải theo kế hoạch: 6 ngày/tuần, 6–8 giờ/ngày. Nếu đã vững Python, làm notebook diagnostic để chọn điểm bắt đầu nhưng vẫn hoàn thành project cuối tuần của phần đã bỏ qua.

## Tuần 1–4: Engineering Python

- Core/decision → function/file/recipe → OOP/composition → test/log/thread/queue.
- Đầu ra: Modular Inspection Engine xử lý folder ổn định, có traceability.

## Tuần 5–9: NumPy và OpenCV truyền thống

- NumPy; threshold; morphology; contour/measurement; alignment/difference.
- Đầu ra: pipeline inspection có quantitative evaluation trên batch.

## Tuần 10: Calibration và robot offset

- Camera calibration, image/world/robot frames, homography, angle convention và error grid.

## Tuần 11–13: PyQt và hệ thống nhà máy

- Qt widgets/signal → realtime camera/thread → ROI/recipe/state machine/PLC simulator.
- Communication được học thành nội dung chính, không để dồn tới capstone.

## Tuần 14–15: YOLO và hybrid Vision

- Dataset leakage-safe, training/evaluation, ONNX, benchmark, YOLO locate + OpenCV refine.

## Tuần 16: Capstone

- Complete Vision Inspection System với fault injection, soak test, traceability và runbook.

## Rubric chung (100 điểm)

- Correctness và edge cases: 35.
- Test quality: 20.
- API/type/docstring: 15.
- Hiệu năng có số đo: 15.
- Khả năng tái lập: 10.
- Giải thích trade-off: 5.

Definition of Done: >= 80 điểm, test pass, không có data leakage rõ ràng, và người khác có thể chạy lại chỉ từ README.
