# Module 05 — Dataset và annotation engineering

## Dataset là một hệ thống dữ liệu

Schema cần version, ID ổn định, provenance và quy ước annotation. Path không phải ID bền vững. Một manifest tốt chứa kích thước, hash, split, source/group và labels để audit mà không decode lại mọi lần.

## Split và leakage

Random split theo ảnh sai khi nhiều frame cùng video, nhiều crop cùng ảnh, hoặc nhiều ảnh cùng bệnh nhân/sản phẩm. Split theo group trước, rồi kiểm tra near-duplicate giữa các split. Test set chỉ dùng cho quyết định cuối; tune threshold trên validation.

## Annotation validation

- Box: finite, đúng thứ tự, diện tích dương, trong biên theo policy.
- Polygon: đủ điểm, không self-intersect nếu format yêu cầu.
- Mask: shape đúng, class IDs thuộc vocabulary.
- Label: mapping ổn định, không lệch 0-based/1-based.

## Imbalance và sampling

Class count không đủ mô tả imbalance cho detection; cần image frequency, instance frequency, object size và co-occurrence. Oversampling có thể overfit duplicate. Báo metric per-class và theo slice quan trọng.

