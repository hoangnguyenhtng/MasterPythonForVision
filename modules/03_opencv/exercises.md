# Bài tập Module 03

## Bài 1 — Safe reader

Viết `read_image(path, color="rgb")` hỗ trợ grayscale/RGB/RGBA contract, Unicode path trên Windows và exception giàu thông tin. Test ảnh hỏng và extension giả.

## Bài 2 — Letterbox

Resize về target size, giữ aspect ratio, padding đối xứng. Trả image và metadata `{scale, pad_left, pad_top, original_size}`. Quy định cách làm tròn và test cả ảnh landscape/portrait/odd padding.

## Bài 3 — Transform đồng bộ

Implement horizontal flip và random crop cho image + boxes + masks. Clip box, bỏ box không còn diện tích và giữ labels khớp indices.

## Bài 4 — Document cleanup

Tạo pipeline grayscale → denoise → adaptive threshold → morphology cho ảnh tài liệu. Tạo ít nhất ba ảnh synthetic để chứng minh từng bước cần thiết.

## Mini-project

Xây `PreprocessPipeline` từ config JSON. Pipeline lưu ảnh debug từng stage, đo thời gian stage và có regression test bằng numerical tolerance, không phụ thuộc ảnh nhìn bằng mắt.

