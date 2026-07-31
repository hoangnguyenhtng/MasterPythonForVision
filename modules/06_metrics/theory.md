# Module 06 — Metrics cho Vision

## Classification

Accuracy che giấu class hiếm. Dùng confusion matrix, precision/recall/F1 per-class, macro và micro average. Threshold là tham số vận hành; chọn theo cost/constraint trên validation, không trên test.

## Detection

Prediction cần match one-to-one với ground truth cùng class. Greedy theo confidence tại IoU threshold là cách phổ biến; một GT không thể được nhiều prediction nhận là TP. AP phụ thuộc interpolation và dải IoU, nên luôn ghi rõ protocol.

## Segmentation

IoU và Dice đo overlap; pixel accuracy dễ bị background chi phối. Quy định empty-empty case. Với boundary-critical task, thêm boundary metric hoặc Hausdorff-type distance.

## Metric slicing

Metric tổng hợp có thể che lỗi theo ánh sáng, camera, kích thước vật, site hoặc demographic. Slice phải được xác định có chủ đích và đủ sample; tránh chọn slice sau khi nhìn test để tô đẹp kết quả.

