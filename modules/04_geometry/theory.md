# Module 04 — Hình học ảnh và camera

## Hệ tọa độ

Pixel thường biểu diễn `(x, y)` nhưng array index là `[y, x]`. Ghi rõ box convention, origin và pixel-center convention. Sai lệch 0.5/1 pixel tích lũy qua resize/warp là lỗi phổ biến.

## Homogeneous coordinates

Điểm 2D `(x, y)` thành `(x, y, 1)`. Affine dùng ma trận 2×3; homography dùng 3×3 và cần chia cho tọa độ cuối. Homography mô tả ánh xạ giữa hai mặt phẳng, không sửa được parallax của cảnh 3D tổng quát.

## Camera pinhole

`s [u,v,1]^T = K [R|t] [X,Y,Z,1]^T`. Intrinsics K chứa focal length và principal point; extrinsics đổi tọa độ world sang camera. Distortion phải được xử lý nhất quán với calibration.

## Estimation và robustness

Bốn cặp điểm không thẳng hàng là tối thiểu cho homography, nhưng dữ liệu thật cần nhiều điểm và RANSAC. Sau estimation, đánh giá reprojection error và phân bố inlier; không chỉ tin cờ success.

