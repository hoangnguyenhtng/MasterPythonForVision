import os
import json

def build_nb(cells):
    return {
        "cells": cells,
        "metadata": {
            "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
            "language_info": {"name": "python", "version": "3.10"}
        },
        "nbformat": 4,
        "nbformat_minor": 5
    }

def md(text):
    return {"cell_type": "markdown", "metadata": {}, "source": [line + "\n" for line in text.split("\n")]}

def code(text):
    return {"cell_type": "code", "execution_count": None, "metadata": {}, "outputs": [], "source": [line + "\n" for line in text.split("\n")]}

def create_13():
    cells = []
    cells.append(md("""# Bài 13: Nhận dạng mẫu (Template Matching) trong OpenCV

**Mục tiêu học tập:**
- Hiểu khái niệm và toán học đằng sau Template Matching.
- Sử dụng `cv2.matchTemplate` với các phương pháp khác nhau (TM_SQDIFF, TM_CCOEFF_NORMED, ...).
- Tìm vị trí khớp tốt nhất với `cv2.minMaxLoc`.
- Phát hiện đa đối tượng (Multi-object detection).
- Hiểu và triển khai Non-Maximum Suppression (NMS).
- Xử lý các vấn đề: thay đổi tỷ lệ (scale), xoay (rotation).

**Thời gian dự kiến:** 60 phút.
**Điều kiện tiên quyết:** Kiến thức cơ bản về numpy, ảnh grayscale, và các phép toán ma trận."""))
    
    cells.append(code("""import cv2
import numpy as np
import matplotlib.pyplot as plt

%matplotlib inline

# Helper function để hiển thị ảnh
def show_image(img, title='Image', cmap_type='gray', figsize=(6,6)):
    plt.figure(figsize=figsize)
    if len(img.shape) == 3:
        plt.imshow(cv2.cvtColor(img, cv2.COLOR_BGR2RGB))
    else:
        plt.imshow(img, cmap=cmap_type)
    plt.title(title)
    plt.axis('off')
    plt.show()

# Đặt seed cho tính ngẫu nhiên
np.random.seed(42)
print("Setup complete!")"""))

    cells.append(md("""## 1. Khái niệm Template Matching
Template matching (nhận dạng mẫu) là một kỹ thuật trong Computer Vision để tìm kiếm và xác định vị trí của một ảnh mẫu nhỏ (template) bên trong một ảnh lớn hơn (source image).

Nguyên lý hoạt động:
- Trượt (slide) ảnh mẫu qua lại trên toàn bộ ảnh gốc (giống như 2D convolution).
- Tại mỗi vị trí, tính toán một "điểm số" (score) thể hiện mức độ tương đồng giữa mẫu và phần ảnh bị che khuất.
- Kết quả trả về là một ma trận điểm số (result map).

Hàm trong OpenCV: `cv2.matchTemplate(image, templ, method)`"""))

    cells.append(md("""## 2. Các phương pháp (Methods)
OpenCV hỗ trợ 6 phương pháp tính điểm số. Gọi ảnh gốc là $I$, mẫu là $T$, kết quả là $R$.
Kích thước $T$ là $w \\times h$.
Tọa độ trượt là $(x,y)$, tọa độ trên mẫu là $(x',y')$.

1. **TM_SQDIFF (Sum of Squared Differences):**
   $$R(x,y) = \\sum_{x',y'} (T(x',y') - I(x+x', y+y'))^2$$
   *Ghi chú:* Giá trị nhỏ nhất = khớp nhất.
   
2. **TM_SQDIFF_NORMED:** Chuẩn hóa của SQDIFF, giá trị từ 0 đến 1 (0 là hoàn hảo).

3. **TM_CCORR (Cross-Correlation):**
   $$R(x,y) = \\sum_{x',y'} (T(x',y') \\cdot I(x+x', y+y'))$$
   *Ghi chú:* Giá trị lớn nhất = khớp nhất. Tuy nhiên, dễ bị nhiễu bởi các vùng sáng.

4. **TM_CCORR_NORMED:** Chuẩn hóa của CCORR, giá trị từ 0 đến 1.

5. **TM_CCOEFF (Correlation Coefficient):**
   Tính tương quan sau khi trừ đi giá trị trung bình (mean) của mẫu và phần ảnh.
   $$R(x,y) = \\sum_{x',y'} (T'(x',y') \\cdot I'(x+x', y+y'))$$
   Với $T'$ và $I'$ là các giá trị đã trừ mean. Khớp nhất = lớn nhất.

6. **TM_CCOEFF_NORMED:** Chuẩn hóa của CCOEFF. Giá trị từ -1 đến 1. 1 là khớp hoàn hảo, -1 là ngược sáng, 0 là không khớp.
   *Tip:* **TM_CCOEFF_NORMED** thường được sử dụng nhiều nhất vì nó "robust" (mạnh mẽ) với sự thay đổi độ sáng."""))

    cells.append(code("""# Tạo ảnh tổng hợp (synthetic)
# Nền xám
main_img = np.full((300, 400), 100, dtype=np.uint8)

# Vẽ một hình chữ nhật sáng làm đối tượng
cv2.rectangle(main_img, (150, 100), (250, 200), 200, -1)
# Vẽ thêm nhiễu
cv2.circle(main_img, (50, 50), 20, 150, -1)
cv2.circle(main_img, (350, 250), 30, 80, -1)

show_image(main_img, 'Source Image')

# Tạo template (cắt ra từ ảnh gốc)
template = main_img[100:200, 150:250].copy()
show_image(template, 'Template')

assert main_img.shape == (300, 400)
assert template.shape == (100, 100)"""))

    cells.append(md("""## 3. Single Object Detection và `cv2.minMaxLoc`
Khi có result map từ `matchTemplate`, chúng ta dùng `cv2.minMaxLoc` để tìm giá trị lớn nhất (max) và nhỏ nhất (min) cùng với tọa độ của chúng."""))

    cells.append(code("""# Thực hiện Template Matching
method = cv2.TM_CCOEFF_NORMED
res = cv2.matchTemplate(main_img, template, method)

# Tìm min, max
min_val, max_val, min_loc, max_loc = cv2.minMaxLoc(res)

print(f"Min Val: {min_val:.4f}, Max Val: {max_val:.4f}")
print(f"Min Loc: {min_loc}, Max Loc: {max_loc}")

# Với TM_CCOEFF_NORMED, Max Val là vị trí khớp nhất
top_left = max_loc
h, w = template.shape
bottom_right = (top_left[0] + w, top_left[1] + h)

# Vẽ bounding box
result_img = main_img.copy()
result_img = cv2.cvtColor(result_img, cv2.COLOR_GRAY2BGR)
cv2.rectangle(result_img, top_left, bottom_right, (0, 255, 0), 2)

show_image(result_img, 'Single Object Detection (TM_CCOEFF_NORMED)')

# Assertion
assert max_val > 0.99 # Phải khớp gần như hoàn hảo vì template cắt từ ảnh gốc"""))

    cells.append(md("""## 4. Multi-object Detection
Để tìm nhiều đối tượng giống nhau, ta sử dụng ngưỡng (thresholding) trên result map bằng `np.where`."""))

    cells.append(code("""# Tạo ảnh mới có 3 đối tượng giống template
multi_img = np.full((400, 500), 100, dtype=np.uint8)

# Đặt template vào 3 vị trí khác nhau
multi_img[50:150, 50:150] = template
multi_img[200:300, 100:200] = template
multi_img[150:250, 350:450] = template

res_multi = cv2.matchTemplate(multi_img, template, cv2.TM_CCOEFF_NORMED)

# Thiết lập threshold
threshold = 0.95
loc = np.where(res_multi >= threshold)

multi_result_img = cv2.cvtColor(multi_img, cv2.COLOR_GRAY2BGR)

count = 0
# Zip(*loc[::-1]) để lấy tọa độ (x,y) từ (row, col)
for pt in zip(*loc[::-1]):
    cv2.rectangle(multi_result_img, pt, (pt[0] + w, pt[1] + h), (0, 0, 255), 2)
    count += 1

print(f"Detected {count} boxes without NMS.")
show_image(multi_result_img, 'Multi-object Detection (Overlapping)')

# Assertion
assert count >= 3 # Thường sẽ > 3 do chồng chéo (overlapping)"""))

    cells.append(md("""**Vấn đề:** Có rất nhiều bounding box chồng lấp lên nhau tại mỗi vị trí. `matchTemplate` trả về giá trị cao xung quanh khu vực khớp. Giải pháp là **Non-Maximum Suppression (NMS)**."""))

    cells.append(md("""## 5. Non-Maximum Suppression (NMS)
NMS giúp loại bỏ các hộp (boxes) dư thừa. 
- Tính toán **IoU (Intersection over Union)**: Tỷ lệ diện tích giao nhau trên diện tích hợp nhất của 2 hộp.
- Sắp xếp các hộp theo điểm số confidence.
- Giữ lại hộp có điểm cao nhất, loại bỏ các hộp khác có IoU với nó vượt qua một ngưỡng (ví dụ: 0.3)."""))

    cells.append(code("""def nms_boxes(boxes, scores, iou_threshold):
    # Dùng NMS của OpenCV nếu có, hoặc tự viết. Ở đây dùng OpenCV cho nhanh.
    # boxes format: [x, y, w, h]
    indices = cv2.dnn.NMSBoxes(boxes, scores, score_threshold=0.9, nms_threshold=iou_threshold)
    return indices

# Xây dựng danh sách boxes và scores
boxes = []
scores = []
for pt in zip(*loc[::-1]):
    boxes.append([int(pt[0]), int(pt[1]), int(w), int(h)])
    scores.append(float(res_multi[pt[1], pt[0]]))

indices = nms_boxes(boxes, scores, iou_threshold=0.1)

nms_result_img = cv2.cvtColor(multi_img, cv2.COLOR_GRAY2BGR)
final_count = 0

if len(indices) > 0:
    for i in indices.flatten():
        box = boxes[i]
        x, y, bw, bh = box
        cv2.rectangle(nms_result_img, (x, y), (x + bw, y + bh), (255, 0, 0), 2)
        final_count += 1

print(f"Detected {final_count} objects after NMS.")
show_image(nms_result_img, 'After NMS')

assert final_count == 3"""))

    cells.append(md("""## 6. Scale Invariance & Rotation Handling
**Nhược điểm chí mạng** của Template Matching là nó KHÔNG bất biến với tỷ lệ (Scale invariant) và góc quay (Rotation invariant).
Nếu đối tượng trong ảnh lớn hơn hoặc bị nghiêng so với template, nó sẽ trượt!

**Giải pháp cho Tỷ lệ (Multi-scale search):**
- Thay đổi kích thước (resize) ảnh gốc hoặc template nhiều lần.
- Áp dụng `matchTemplate` tại mỗi scale.
- Lấy kết quả max trên toàn bộ các scale.

**Giải pháp cho Góc quay:**
- Xoay template từ 0-360 độ (ví dụ bước nhảy 5 độ).
- Áp dụng `matchTemplate` tại mỗi góc."""))

    cells.append(code("""# Demo Multi-scale (Scale invariance strategy)
scaled_img = np.full((300, 300), 100, dtype=np.uint8)
# Template nhưng thu nhỏ 0.5 lần
small_obj = cv2.resize(template, (w//2, h//2))
scaled_img[100:150, 100:150] = small_obj

best_val = -1
best_loc = None
best_scale = 1.0

# Multi-scale search loop
for scale in [0.5, 0.8, 1.0, 1.2, 1.5]:
    # Resize template thay vì ảnh gốc
    resized_template = cv2.resize(template, (0,0), fx=scale, fy=scale)
    if resized_template.shape[0] > scaled_img.shape[0] or resized_template.shape[1] > scaled_img.shape[1]:
        continue
    
    res_scale = cv2.matchTemplate(scaled_img, resized_template, cv2.TM_CCOEFF_NORMED)
    _, max_val, _, max_loc = cv2.minMaxLoc(res_scale)
    
    if max_val > best_val:
        best_val = max_val
        best_loc = max_loc
        best_scale = scale

print(f"Best Scale: {best_scale}, Best Val: {best_val:.2f}")
# Vẽ kết quả
draw_scale = cv2.cvtColor(scaled_img, cv2.COLOR_GRAY2BGR)
final_w = int(w * best_scale)
final_h = int(h * best_scale)
cv2.rectangle(draw_scale, best_loc, (best_loc[0] + final_w, best_loc[1] + final_h), (0,255,255), 2)

show_image(draw_scale, 'Multi-Scale Template Matching')

assert best_scale == 0.5"""))

    cells.append(md("""## 7. Ứng dụng Công nghiệp (Industrial Applications)
- **Component presence check:** Kiểm tra linh kiện có trên bo mạch không (SMT inspection).
- **Fiducial/alignment mark detection:** Tìm các mốc (fiducial marks) để căn chỉnh máy in, máy cắt (Alignment).
- **Pattern inspection:** Kiểm tra bề mặt (vd: nhãn dán, logo).

**Nhược điểm:**
- Tốn kém tính toán đối với ảnh độ phân giải cực lớn.
- Dễ bị lỗi nếu đối tượng bị che khuất một phần (Occlusion) hoặc độ sáng không đồng đều.

**Best Practices:**
1. Luôn dùng ảnh grayscale để tăng tốc.
2. Template nên chọn từ khu vực có độ tương phản cao, nhiều vân/chi tiết rõ ràng.
3. Blur ảnh hoặc dùng Canny Edge trước khi matchTemplate để tăng độ "robust" nếu ánh sáng thay đổi.

## 8. Comprehension Check (Kiểm tra lý thuyết)
1. Phương pháp `TM_SQDIFF` khác gì với `TM_CCOEFF` về cách diễn giải giá trị min/max?
2. Tại sao `TM_CCOEFF_NORMED` tốt hơn khi ảnh có sự chênh lệch độ sáng tổng thể?
3. Hàm nào trong NumPy thường dùng để lấy index của các điểm thỏa mãn ngưỡng threshold?
4. Tại sao cần thuật toán Non-Maximum Suppression (NMS) khi đếm số đối tượng bằng Template Matching?
5. Nếu đối tượng trong thực tế bị xoay 90 độ so với ảnh mẫu, `matchTemplate` có hoạt động không? Tại sao?

## 9. Bài tập Thực hành (Exercises)

**Bài 1 (Dễ):** Dùng phương pháp `cv2.TM_SQDIFF_NORMED` trên `main_img` và `template` đã có ở phần đầu. Tìm vị trí khớp nhất và xác nhận `min_val` gần bằng 0.

**Bài 2 (Trung bình):** Viết hàm `rotate_image(img, angle)` sử dụng `cv2.getRotationMatrix2D` và `cv2.warpAffine`. Sau đó tạo một ảnh chứa `template` bị xoay 45 độ, và dùng vòng lặp (từ 0 đến 90, bước 15) xoay template gốc để tìm góc khớp nhất.

**Bài 3 (Khó):** (Tự suy nghĩ NMS). Không dùng `cv2.dnn.NMSBoxes`, viết lại hàm tính IoU cơ bản giữa 2 hộp `box1` và `box2`. Cấu trúc box: `[x, y, w, h]`."""))

    cells.append(code("""# TODO: Bài tập 1
res_sqdiff = cv2.matchTemplate(main_img, template, cv2.TM_SQDIFF_NORMED)
min_v, max_v, min_l, max_l = cv2.minMaxLoc(res_sqdiff)

print("SQDIFF Min:", min_v)
assert min_v < 0.01 # Giá trị tiến tới 0

# TODO: Bài tập 2 (stubs)
def rotate_image(img, angle):
    # Sinh viên điền code vào đây
    center = (img.shape[1]//2, img.shape[0]//2)
    M = cv2.getRotationMatrix2D(center, angle, 1.0)
    return cv2.warpAffine(img, M, (img.shape[1], img.shape[0]))

# Tạo data test
test_rotated = np.full((300, 300), 100, dtype=np.uint8)
# Để đơn giản, chỉ lấy tâm xoay
rotated_temp = rotate_image(template, 45)
test_rotated[100:200, 100:200] = rotated_temp

# Sinh viên code vòng lặp tìm góc ...
pass

# TODO: Bài tập 3 (stubs)
def compute_iou(box1, box2):
    # box: [x,y,w,h]
    # Sinh viên code vào đây
    return 0.0

assert compute_iou([0,0,10,10], [0,0,10,10]) == 1.0
"""))

    cells.append(md("""## 10. Exit Ticket (Tự đánh giá)
- [ ] Tôi có thể giải thích được toán học cơ bản của các phương pháp template matching.
- [ ] Tôi biết cách sử dụng `cv2.minMaxLoc`.
- [ ] Tôi có thể thực hiện NMS để lọc bounding box dư thừa.
- [ ] Tôi hiểu giới hạn về Scale và Rotation của phương pháp này và biết cách xử lý (multi-scale, multi-angle search)."""))

    return build_nb(cells)

def create_14():
    cells = []
    cells.append(md("""# Bài 14: Phát hiện đặc trưng (Feature Detection & Matching) trong OpenCV

**Mục tiêu học tập:**
- Hiểu khái niệm Feature (đặc trưng), Corner (góc), Blob, Keypoint.
- Các thuật toán Corner Detection: Harris Corner, Shi-Tomasi.
- Feature Detectors & Descriptors nâng cao: SIFT, ORB.
- Kỹ thuật Feature Matching với Brute-Force (BF) và FLANN.
- Lọc nhiễu với Lowe's Ratio Test.
- Vẽ matches với `cv2.drawMatches`.
- Ứng dụng Homography để ánh xạ ảnh (Image Registration / Stitching).
- So sánh với Template Matching.

**Thời gian dự kiến:** 90 phút.
**Điều kiện tiên quyết:** Đại số tuyến tính cơ bản, đạo hàm (gradient)."""))

    cells.append(code("""import cv2
import numpy as np
import matplotlib.pyplot as plt

%matplotlib inline

def show_image(img, title='Image', cmap_type='gray', figsize=(8,8)):
    plt.figure(figsize=figsize)
    if len(img.shape) == 3:
        plt.imshow(cv2.cvtColor(img, cv2.COLOR_BGR2RGB))
    else:
        plt.imshow(img, cmap=cmap_type)
    plt.title(title)
    plt.axis('off')
    plt.show()

np.random.seed(42)
print("Setup complete!")"""))

    cells.append(md("""## 1. Feature Detection Overview
Feature (Đặc trưng) là một phần của hình ảnh mang tính độc đáo, dễ nhận diện, và không biến mất khi ảnh bị xoay, thu phóng, hoặc thay đổi độ sáng.
- **Corners (Góc):** Vùng có sự thay đổi cường độ (gradient) mạnh theo 2 hướng.
- **Keypoint:** Một tọa độ không gian (x,y) đại diện cho một điểm đặc trưng.
- **Descriptor (Mô tả):** Một vector số học (ví dụ 128 chiều của SIFT) mô tả vùng xung quanh keypoint, dùng để so sánh (match) với keypoint khác.

## 2. Corner Detection
### 2.1 Harris Corner Detection
Dựa vào đạo hàm không gian, ma trận hiệp phương sai $M$ của gradient:
$$R = \\det(M) - k \\cdot \\text{trace}(M)^2$$
- Nếu $R > 0$ và lớn: Góc (Corner)
- Nếu $R < 0$: Cạnh (Edge)
- Nếu $R \\approx 0$: Vùng phẳng (Flat)

Hàm OpenCV: `cv2.cornerHarris(src, blockSize, ksize, k)`"""))

    cells.append(code("""# Tạo ảnh synthetic cho Corner Detection
# Ảnh đen có một số hình đa giác
corner_img = np.zeros((300, 300), dtype=np.float32)
cv2.rectangle(corner_img, (50, 50), (150, 150), 255, -1)
# Xoay hình chữ nhật khác
rect_pts = np.array([[200,50], [250,100], [200,150], [150,100]], dtype=np.int32)
cv2.fillPoly(corner_img, [rect_pts], 255)

# Harris Corner
# Cần convert sang float32
gray_f32 = np.float32(corner_img)
dst = cv2.cornerHarris(gray_f32, blockSize=2, ksize=3, k=0.04)

# Dilate để nhìn góc rõ hơn
dst = cv2.dilate(dst, None)

# Threshold for an optimal value, it may vary depending on the image
out_harris = cv2.cvtColor(corner_img.astype(np.uint8), cv2.COLOR_GRAY2BGR)
out_harris[dst > 0.01 * dst.max()] = [0, 0, 255] # Màu đỏ

show_image(out_harris, 'Harris Corners')

assert (dst > 0.01 * dst.max()).sum() > 0"""))

    cells.append(md("""### 2.2 Shi-Tomasi Corner Detector
Cải tiến từ Harris, Shi-Tomasi thay đổi hàm đánh giá điểm số (scoring function):
$$R = \\min(\\lambda_1, \\lambda_2)$$
Thuật toán này thường tốt hơn Harris trong bài toán theo dõi đối tượng (tracking).
Hàm OpenCV: `cv2.goodFeaturesToTrack(image, maxCorners, qualityLevel, minDistance)`"""))

    cells.append(code("""corners = cv2.goodFeaturesToTrack(corner_img.astype(np.uint8), maxCorners=20, qualityLevel=0.01, minDistance=10)
corners = np.int0(corners)

out_shi = cv2.cvtColor(corner_img.astype(np.uint8), cv2.COLOR_GRAY2BGR)
for i in corners:
    x, y = i.ravel()
    cv2.circle(out_shi, (x, y), 5, (0, 255, 0), -1)

show_image(out_shi, 'Shi-Tomasi Corners')
assert len(corners) > 0"""))

    cells.append(md("""## 3. Feature Detectors & Descriptors nâng cao
### 3.1 SIFT (Scale-Invariant Feature Transform)
SIFT cực kỳ mạnh mẽ, miễn nhiễm với sự thay đổi Scale và Rotation.
- Phát hiện Keypoint (Position, Scale, Orientation).
- Mô tả bằng Histogram of Gradients (128-dim vector).
- `cv2.SIFT_create()`

### 3.2 ORB (Oriented FAST and Rotated BRIEF)
ORB là giải pháp thay thế mã nguồn mở (nhanh hơn SIFT nhiều lần, dù độ chính xác có thể thấp hơn).
- Dùng FAST để tìm keypoint, dùng BRIEF để sinh vector mô tả (binary string 256 bits).
- Cực kỳ hữu dụng trong Real-time SLAM hay Mobile App."""))

    cells.append(code("""# Sử dụng ORB trên ảnh synthetic
# Ta sẽ tạo 2 ảnh: ảnh gốc và ảnh bị xoay + thêm nhiễu
img1 = np.zeros((400, 400), dtype=np.uint8)
cv2.rectangle(img1, (100, 100), (300, 300), 200, 3)
cv2.circle(img1, (150, 150), 20, 255, -1)
cv2.line(img1, (200, 200), (250, 280), 150, 4)

# Ảnh 2: xoay ảnh 1 30 độ
M = cv2.getRotationMatrix2D((200, 200), 30, 1.0)
img2 = cv2.warpAffine(img1, M, (400, 400))

# Khởi tạo ORB
orb = cv2.ORB_create(nfeatures=500)

# Detect and compute
kp1, des1 = orb.detectAndCompute(img1, None)
kp2, des2 = orb.detectAndCompute(img2, None)

img1_kp = cv2.drawKeypoints(img1, kp1, None, color=(0,255,0), flags=0)
img2_kp = cv2.drawKeypoints(img2, kp2, None, color=(0,255,0), flags=0)

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 6))
ax1.imshow(img1_kp, cmap='gray'); ax1.set_title('Img1 ORB Keypoints')
ax2.imshow(img2_kp, cmap='gray'); ax2.set_title('Img2 ORB Keypoints')
plt.show()

print("Descriptors shape Img1:", des1.shape)
assert des1 is not None and des2 is not None"""))

    cells.append(md("""## 4. Feature Matching
Để tìm điểm giống nhau giữa `img1` và `img2`, ta so sánh khoảng cách giữa các Descriptor vectors.
- **Brute-Force Matcher (BFMatcher):** So sánh từng điểm của ảnh 1 với TẤT CẢ điểm của ảnh 2.
- Đối với ORB (Binary descriptor), dùng `cv2.NORM_HAMMING`. Đối với SIFT (Float), dùng `cv2.NORM_L2`.
- `crossCheck=True` để đảm bảo điểm A trong ảnh 1 match với điểm B trong ảnh 2, và điểm B cũng match với điểm A.

### Lowe's Ratio Test
Một kỹ thuật để lọc nhiễu: Lấy 2 matches tốt nhất (knnMatch với k=2). Nếu `best_match.distance < 0.75 * second_best_match.distance`, thì đó là một match "tốt"."""))

    cells.append(code("""# Brute Force Matching với Hamming distance (cho ORB)
bf = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True)

# Match descriptors
matches = bf.match(des1, des2)

# Sort them in the order of their distance (càng nhỏ càng tốt)
matches = sorted(matches, key = lambda x:x.distance)

# Vẽ 20 matches tốt nhất
img_matches = cv2.drawMatches(img1, kp1, img2, kp2, matches[:20], None, flags=cv2.DrawMatchesFlags_NOT_DRAW_SINGLE_POINTS)

show_image(img_matches, 'BFMatcher Output (ORB)', figsize=(12,6))
assert len(matches) > 0"""))

    cells.append(md("""## 5. Homography Estimation & Alignment
Homography là ma trận $3 \\times 3$ ánh xạ điểm ảnh từ mặt phẳng này sang mặt phẳng khác.
Thuật toán **RANSAC (Random Sample Consensus)** được dùng để loại bỏ các điểm matches sai (Outliers) và tìm ma trận Homography chính xác dựa trên các Inliers.

Hàm: `cv2.findHomography(src_pts, dst_pts, cv2.RANSAC, ransacReprojThreshold)`"""))

    cells.append(code("""# Lấy tọa độ (x,y) của các matches tốt nhất
good_matches = matches[:50]

src_pts = np.float32([ kp1[m.queryIdx].pt for m in good_matches ]).reshape(-1,1,2)
dst_pts = np.float32([ kp2[m.trainIdx].pt for m in good_matches ]).reshape(-1,1,2)

# Tìm Homography matrix
H, mask = cv2.findHomography(src_pts, dst_pts, cv2.RANSAC, 5.0)

# Ánh xạ thử 1 bounding box từ img1 sang img2
h, w = img1.shape
pts = np.float32([ [100,100], [100,300], [300,300], [300,100] ]).reshape(-1,1,2)
# Dùng H để transform điểm
dst = cv2.perspectiveTransform(pts, H)

# Vẽ box màu đỏ lên img2
img2_color = cv2.cvtColor(img2, cv2.COLOR_GRAY2BGR)
img2_color = cv2.polylines(img2_color, [np.int32(dst)], True, (0,0,255), 3, cv2.LINE_AA)

show_image(img2_color, 'Homography Projection', figsize=(6,6))

# Đếm số lượng Inliers
inliers = mask.ravel().tolist()
print(f"Total matches: {len(good_matches)}, Inliers: {sum(inliers)}")
assert sum(inliers) > 0"""))

    cells.append(md("""## 6. So sánh Feature Detection vs Template Matching

| Tính năng | Template Matching | Feature Detection (SIFT/ORB) |
|---|---|---|
| **Đổi kích thước (Scale)** | Kém (phải multi-scale) | Rất tốt |
| **Xoay (Rotation)** | Kém (phải multi-angle) | Rất tốt |
| **Bị che khuất (Occlusion)** | Kém | Khá tốt (nhiều keypoints vẫn tồn tại) |
| **Thay đổi góc nhìn (Perspective)**| Rất kém | Tốt (nhờ Homography) |
| **Tốc độ** | Rất nhanh (ảnh nhỏ) | Chậm hơn (SIFT), nhanh với ORB |
| **Điều kiện ảnh** | Chỉ cần giống pixel | Cần có NHIỀU texture (góc, vân) |

**Kết luận:** Trong môi trường tự nhiên, Feature Detection vượt trội hoàn toàn. Trong môi trường công nghiệp kiểm soát được (camera cố định, linh kiện y xì đúc, thiếu texture bề mặt), Template Matching lại cực kỳ ổn định và nhanh."""))

    cells.append(md("""## 7. Comprehension Check
1. Ma trận Homography có kích thước bao nhiêu và dùng để làm gì?
2. Tại sao ORB lại sử dụng Binary Descriptor (chuỗi nhị phân) và khoảng cách Hamming thay vì khoảng cách L2 như SIFT?
3. RANSAC có vai trò gì trong việc tìm kiếm Homography?
4. Nếu ảnh của bạn là một bức tường trắng trơn, Feature Detection có hoạt động không? Tại sao?
5. Lowe's Ratio Test hoạt động như thế nào?

## 8. Exercises

**Bài 1 (Dễ):** Dùng SIFT `cv2.SIFT_create()` thay cho ORB ở phần code trên. Phát hiện và in ra số lượng keypoint của `img1`.

**Bài 2 (Trung bình):** Thực hiện Feature Matching bằng BFMatcher cho descriptor của SIFT (nhớ đổi khoảng cách thành `cv2.NORM_L2`). Vẽ 20 matches.

**Bài 3 (Khó):** Image Stitching (Ghép ảnh). Dùng hàm `cv2.warpPerspective(img1, H, (w, h))` để biến đổi `img1` theo góc nhìn của `img2`. Viết assert để kiểm tra ảnh kết quả có kích thước khớp."""))

    cells.append(code("""# TODO: Bài 1 SIFT
sift = cv2.SIFT_create()
# Sinh viên tự làm...
kp1_sift, des1_sift = sift.detectAndCompute(img1, None)
print("SIFT keypoints:", len(kp1_sift))
assert len(kp1_sift) > 0

# TODO: Bài 2 SIFT Matching
# bf_sift = cv2.BFMatcher(cv2.NORM_L2, crossCheck=True)
# matches_sift = ...
pass

# TODO: Bài 3 Warping
# warped_img1 = cv2.warpPerspective(img1, H, (img1.shape[1], img1.shape[0]))
# ...
pass"""))

    cells.append(md("""## 9. Tips for Industrial Vision
- Đừng lạm dụng SIFT/ORB trong công nghiệp. Nếu mẫu kim loại bóng loáng, không có vân đặc trưng, SIFT sẽ KHÔNG tìm được keypoint.
- Khi cần độ chính xác dưới pixel (sub-pixel accuracy) cho các bài toán đo lường (metrology), dùng `cv2.cornerSubPix` kết hợp với Shi-Tomasi.
- Homography cực kỳ hữu dụng để căn chỉnh lại camera khi bị rung hoặc lệch góc nhìn (Image Registration/Alignment).

## 10. Exit Ticket
- [ ] Tôi hiểu sự khác biệt giữa SIFT và ORB.
- [ ] Tôi biết cách setup BFMatcher để nối các descriptor.
- [ ] Tôi hiểu RANSAC dùng để loại bỏ nhiễu khi tính ma trận Homography.
- [ ] Tôi biết khi nào dùng Template Matching và khi nào dùng Feature Detection."""))

    return build_nb(cells)


os.makedirs(r"e:\Project\MasterPythonForVision\Practise\OpenCV", exist_ok=True)

nb1 = create_13()
with open(r"e:\Project\MasterPythonForVision\Practise\OpenCV\13_template_matching.ipynb", "w", encoding="utf-8") as f:
    json.dump(nb1, f, indent=1, ensure_ascii=False)

nb2 = create_14()
with open(r"e:\Project\MasterPythonForVision\Practise\OpenCV\14_feature_detection.ipynb", "w", encoding="utf-8") as f:
    json.dump(nb2, f, indent=1, ensure_ascii=False)

print("Notebooks created successfully!")
