# Bài tập Module 06

## Bài 1 — Confusion matrix

Implement không dùng sklearn; hỗ trợ ignore label và validate class range. Từ đó tính per-class precision/recall/F1, macro/micro; định nghĩa zero-division policy.

## Bài 2 — Detection matcher

Match predictions với GT theo class, confidence và IoU. Test duplicate detection, wrong class, không GT, không prediction và IoU đúng threshold.

## Bài 3 — Segmentation metrics

Implement confusion matrix pixel-wise, mIoU và Dice cho multiclass masks. Hỗ trợ void label và lựa chọn include/exclude absent class.

## Bài 4 — Threshold selection

Từ scores/labels, chọn threshold tối đa F1 và threshold đạt recall tối thiểu 0.95. Dùng bootstrap để ước lượng khoảng tin cậy; giải thích vì sao threshold có thể drift.

## Mini-project

Tạo evaluator đọc ground truth/prediction JSON, xuất `metrics.json` và report Markdown gồm overall, per-class, slice, error examples. Evaluator phải từ chối schema/version không tương thích.

