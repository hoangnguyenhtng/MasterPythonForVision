"""Generate the Vietnamese 16-week industrial Vision AI notebook curriculum.

Run from the repository root: ``python tools/generate_notebooks.py``.
The generated notebooks intentionally use only JSON from the standard library.
"""

from __future__ import annotations

import json
from pathlib import Path
from textwrap import dedent


ROOT = Path(__file__).parents[1]
OUT = ROOT / "notebooks"


def md(text: str) -> dict:
    return {"cell_type": "markdown", "metadata": {}, "source": dedent(text).strip().splitlines(True)}


def code(text: str) -> dict:
    return {
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": dedent(text).strip().splitlines(True),
    }


WEEKS = [
    {
        "slug": "01_python_core",
        "title": "Python core và tư duy OK/NG",
        "outcome": "Xử lý danh sách detection thành kết quả có center, area, trạng thái và lý do.",
        "theory": """
        ## Lý thuyết trọng tâm

        Python trong Vision không chỉ là cú pháp. Mỗi giá trị phải có **đơn vị**, **miền hợp lệ** và
        **ý nghĩa nghiệp vụ**. Box trong notebook dùng quy ước `xyxy` half-open; area là
        `(x2-x1)*(y2-y1)`. `==` so sánh giá trị, còn `is` kiểm tra hai biến có trỏ cùng object;
        chỉ nên dùng `is None`. List/dict là mutable, tuple/string/number là immutable.

        Decision nên ưu tiên `UNKNOWN` khi dữ liệu không đủ tin cậy. `NG` nghĩa là đã quan sát đủ
        và sản phẩm vi phạm tiêu chuẩn; không nên biến lỗi camera hoặc confidence thấp thành NG.
        Early return giúp thứ tự ưu tiên điều kiện rõ ràng: invalid → unknown → ng → ok.
        """,
        "example": """
        from math import hypot

        def box_center(box: tuple[float, float, float, float]) -> tuple[float, float]:
            x1, y1, x2, y2 = box
            if x2 <= x1 or y2 <= y1:
                raise ValueError(f"Invalid xyxy box: {box}")
            return ((x1 + x2) / 2, (y1 + y2) / 2)

        def decide(confidence: float, found: bool, angle: float, *, min_conf=0.7, max_angle=3.0):
            if not 0 <= confidence <= 1:
                raise ValueError("confidence must be in [0, 1]")
            if not found or confidence < min_conf:
                return "UNKNOWN"
            if abs(angle) > max_angle:
                return "NG"
            return "OK"

        assert box_center((10, 20, 30, 60)) == (20, 40)
        assert decide(0.5, True, 0) == "UNKNOWN"
        """,
        "exercises": """
        1. Viết `box_area`, `distance_between_centers`, `pixel_to_mm`; validate box và scale.
        2. Gom detection theo class, tìm detection tốt nhất mỗi class, đếm loại lỗi.
        3. Parse barcode `MODEL-SERIAL-CHECK`; trả lỗi có nguyên nhân thay vì `False` chung chung.
        4. Viết decision table cho: no object, multiple objects, low confidence, lệch ROI/góc.
        5. **Bài nhà máy:** xử lý một cycle sao cho output luôn có `status`, `reason`, `measurements`.
        """,
        "project": "Detection Result Processor: đọc detection JSON, lọc confidence, tính hình học, phân loại OK/NG/UNKNOWN và lưu report JSON. Acceptance: test ít nhất 12 case, không mutate input.",
    },
    {
        "slug": "02_functions_files",
        "title": "Function, module, file và recipe",
        "outcome": "Batch Image Processor chịu được ảnh lỗi và tạo CSV có traceability.",
        "theory": """
        ## Lý thuyết trọng tâm

        Hàm tốt có một trách nhiệm, input/output rõ, dễ test và không phụ thuộc global state.
        Pure function phù hợp logic hình học/decision; I/O được đặt ở boundary. Dùng `pathlib.Path`
        để không phụ thuộc dấu phân cách hệ điều hành. JSON phù hợp recipe nhỏ; CSV phù hợp bảng
        kết quả; YAML dễ đọc nhưng cần dependency và phải dùng safe loader.

        Exception phải phân biệt config sai, ảnh hỏng và lỗi hệ thống. Batch policy thường là:
        lỗi một item được ghi nhận rồi tiếp tục, còn recipe invalid phải fail-fast. Ghi file quan
        trọng theo kiểu atomic: ghi file tạm cùng filesystem rồi replace.
        """,
        "example": """
        from dataclasses import dataclass
        from pathlib import Path
        import json

        @dataclass(frozen=True)
        class Recipe:
            name: str
            threshold: int
            min_area: float

        def load_recipe(path: Path) -> Recipe:
            try:
                raw = json.loads(path.read_text(encoding="utf-8"))
                recipe = Recipe(**raw)
            except (OSError, json.JSONDecodeError, TypeError) as exc:
                raise ValueError(f"Cannot load recipe {path}") from exc
            if not 0 <= recipe.threshold <= 255 or recipe.min_area <= 0:
                raise ValueError(f"Invalid recipe values: {recipe}")
            return recipe
        """,
        "exercises": """
        1. Tách `geometry`, `decision`, `image_io`, `reporting` và tránh circular import.
        2. Duyệt `.png/.jpg/.bmp` không phân biệt hoa thường, giữ thứ tự deterministic.
        3. Viết loader recipe có schema version và default migration từ v1 sang v2.
        4. Xuất CSV gồm cycle_id, timestamp, image_path, status, reason, cycle_ms.
        5. Test permission error, JSON thiếu key, ảnh hỏng, output trùng tên.
        """,
        "project": "Batch Image Processor: xử lý folder, lưu overlay và CSV; một ảnh hỏng không dừng batch. Acceptance: summary processed/failed, đường dẫn portable, rerun không ghi đè ngoài ý muốn.",
    },
    {
        "slug": "03_oop_architecture",
        "title": "OOP và kiến trúc Inspection Engine",
        "outcome": "Inspection engine thay camera/detector/logger bằng composition.",
        "theory": """
        ## Lý thuyết trọng tâm

        `dataclass` biểu diễn dữ liệu; service class điều phối hành vi. Ưu tiên composition thay vì
        inheritance sâu. `Protocol` mô tả contract cho Camera/Detector/ResultSink và giúp dùng fake
        trong test. Enum tránh typo trạng thái. Config nên immutable sau khi validate.

        Strategy phù hợp đổi thuật toán; Factory chọn adapter theo config; Observer/signal truyền
        event sang GUI; State machine kiểm soát transition. Không dùng Singleton làm nơi chứa mọi
        global state vì gây khó test và race condition.
        """,
        "example": """
        from dataclasses import dataclass
        from enum import Enum
        from typing import Protocol, Any

        class Status(str, Enum):
            OK = "OK"; NG = "NG"; UNKNOWN = "UNKNOWN"

        @dataclass(frozen=True)
        class InspectionResult:
            cycle_id: str
            status: Status
            reason: str

        class Detector(Protocol):
            def predict(self, image: Any) -> list[dict]: ...

        class InspectionEngine:
            def __init__(self, detector: Detector): self.detector = detector
            def inspect(self, cycle_id: str, image: Any) -> InspectionResult:
                detections = self.detector.predict(image)
                return InspectionResult(cycle_id, Status.OK if detections else Status.UNKNOWN,
                                        "detected" if detections else "no_object")
        """,
        "exercises": """
        1. Thiết kế `Camera`, `Detector`, `Measurement`, `DecisionEngine`, `ResultSink` Protocol.
        2. Viết fake cho từng interface và test engine không cần camera/model thật.
        3. Tạo validated dataclass cho ROI, calibration và inspection result.
        4. Vẽ dependency diagram; core không được import PyQt/OpenCV camera adapter.
        5. So sánh Strategy với chuỗi `if detector_type == ...` về extensibility.
        """,
        "project": "Modular Inspection Engine chạy ảnh tĩnh. Acceptance: dependency injection, typed result, fake-driven tests, không class nào vừa I/O vừa xử lý ảnh vừa quyết định.",
    },
    {
        "slug": "04_testing_concurrency",
        "title": "Debug, logging, testing và concurrency",
        "outcome": "Pipeline worker có backpressure, không deadlock và có log theo cycle.",
        "theory": """
        ## Lý thuyết trọng tâm

        Debug theo giả thuyết: tái hiện → thu thập evidence → cô lập stage → sửa → regression test.
        Structured log phải chứa cycle_id, recipe, stage, duration và error code; không dùng log thay
        metric. Unit test kiểm toán học; integration test kiểm adapter; smoke test kiểm luồng chính.

        Thread hợp I/O/native code nhả GIL; process hợp Python CPU-bound nhưng có chi phí copy.
        Queue phải bounded để tạo backpressure. Worker cần sentinel/event dừng, propagate exception,
        timeout và `finally` để release camera. GUI chỉ được cập nhật ở main thread.
        """,
        "example": """
        from queue import Queue
        from threading import Event, Thread

        def worker(source: Queue, sink: Queue, stop: Event):
            while not stop.is_set():
                item = source.get()
                try:
                    if item is None:
                        return
                    sink.put((item, item * 2), timeout=1)
                finally:
                    source.task_done()

        source, sink, stop = Queue(maxsize=4), Queue(maxsize=4), Event()
        thread = Thread(target=worker, args=(source, sink, stop), daemon=False)
        thread.start(); source.put(3); assert sink.get(timeout=1) == (3, 6)
        source.put(None); source.join(); thread.join(timeout=1); assert not thread.is_alive()
        """,
        "exercises": """
        1. Viết test parameterized cho center, overlap, angle và pixel/mm.
        2. Cấu hình rotating log, không tạo duplicate handler khi import lại.
        3. Producer camera giả + processing consumer; bounded queue và drop policy có metric.
        4. Inject exception ở frame 7 và chứng minh hệ thống shutdown/recover đúng.
        5. Tạo bug journal gồm triệu chứng, root cause, evidence, fix, prevention.
        """,
        "project": "Nâng cấp Inspection Engine với logging, pytest và worker. Acceptance: 1000 item không deadlock, giữ đúng cycle_id, test timeout/error/shutdown.",
    },
    {
        "slug": "05_numpy",
        "title": "NumPy cho xử lý ảnh",
        "outcome": "Image Statistics Analyzer vectorized và kiểm soát dtype/memory.",
        "theory": """
        ## Lý thuyết trọng tâm

        Ảnh OpenCV thường `H×W×C`, `uint8`, BGR. Shape, dtype, color space là một phần contract.
        Slice thường là view; advanced indexing thường copy. Phép toán uint8 có thể overflow nên
        chuyển float hoặc số nguyên rộng trước khi cộng/trừ. Broadcasting so trục từ phải sang trái.

        Vectorization giảm Python loop nhưng có thể tạo temporary array lớn. Benchmark phải warm-up,
        chạy lặp và báo median/p95. Khi stream nhiều ảnh khác kích thước, tính statistics online thay
        vì concatenate tất cả pixel.
        """,
        "example": """
        import numpy as np

        image = np.arange(4 * 6, dtype=np.uint8).reshape(4, 6)
        roi = image[1:3, 2:5]
        assert np.shares_memory(image, roi)
        bright = np.clip(image.astype(np.int16) + 40, 0, 255).astype(np.uint8)
        mask = image >= image.mean()
        assert bright.shape == image.shape and mask.dtype == np.bool_
        """,
        "exercises": """
        1. Crop ROI an toàn, clip theo biên và reject ROI rỗng.
        2. Normalize NHWC uint8 → NCHW float32 theo channel, không loop pixel.
        3. Tạo intensity mask, tính mean/std chỉ trong mask và xử lý mask rỗng.
        4. Tìm vùng local contrast thấp bằng sliding window/vectorization.
        5. Benchmark loop vs NumPy; báo median, p95 và allocation.
        """,
        "project": "Image Statistics Analyzer: shape/dtype, histogram, min/max/mean/std, bright/dark ratio, low-contrast regions. Acceptance: grayscale/BGR/16-bit, không overflow, report JSON.",
    },
    {
        "slug": "06_opencv_threshold",
        "title": "OpenCV, histogram, noise và threshold",
        "outcome": "Threshold Laboratory đánh giá tham số trên cả folder thay vì một ảnh đẹp.",
        "theory": """
        ## Lý thuyết trọng tâm

        Global threshold giả định phân bố foreground/background ổn định; Otsu chọn ngưỡng từ histogram;
        adaptive threshold ứng phó nền không đều nhưng nhạy block size/C. HSV/LAB hữu ích tách màu và
        độ sáng. CLAHE tăng local contrast nhưng cũng khuếch đại noise.

        Median phù hợp impulse noise; Gaussian phù hợp Gaussian noise; bilateral giữ biên nhưng chậm.
        Mask class/label luôn resize nearest-neighbor. Không chọn threshold bằng mắt trên một ảnh:
        đánh giá precision/recall hoặc IoU mask trên các điều kiện ánh sáng, ca sản xuất, camera.
        """,
        "example": """
        import cv2
        import numpy as np

        rng = np.random.default_rng(7)
        gray = np.full((160, 240), 190, np.uint8)
        cv2.rectangle(gray, (70, 40), (170, 120), 60, -1)
        noisy = np.clip(gray.astype(np.int16) + rng.normal(0, 12, gray.shape), 0, 255).astype(np.uint8)
        smooth = cv2.GaussianBlur(noisy, (5, 5), 0)
        otsu_value, binary = cv2.threshold(smooth, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
        assert binary.dtype == np.uint8 and 0 < otsu_value < 255
        """,
        "exercises": """
        1. So sánh BGR→gray, HSV-V, LAB-L dưới biến đổi brightness/color cast.
        2. Sinh Gaussian/salt-pepper noise và định lượng filter bằng PSNR hoặc MAE.
        3. Implement global/Otsu/adaptive/inRange HSV cùng một interface.
        4. Sweep tham số trên dataset; chọn theo worst-slice thay vì mean duy nhất.
        5. Lưu recipe threshold kèm color space, blur, kernel và schema version.
        """,
        "project": "Threshold Laboratory notebook + reusable functions. Acceptance: histogram, parameter sweep, folder evaluation, failure gallery và config export.",
    },
    {
        "slug": "07_morphology_segmentation",
        "title": "Morphology và binary segmentation",
        "outcome": "Binary Segmentation Inspector tách vùng lỗi và giải thích kernel.",
        "theory": """
        ## Lý thuyết trọng tâm

        Erosion co foreground, dilation nở foreground; opening loại cấu trúc nhỏ, closing nối khe/lỗ
        nhỏ. Kết quả phụ thuộc polarity, kernel shape/size, iteration và độ phân giải vật lý. Kernel
        phải được liên hệ với kích thước defect tối thiểu theo pixel/mm, không chọn tùy cảm giác.

        Connected components trả region label và statistics; contour mô tả biên. Distance transform +
        watershed có thể tách vật dính nhưng nhạy marker. Mỗi phép morphology đều có nguy cơ xóa defect
        thật; cần kiểm tra recall theo defect size.
        """,
        "example": """
        import cv2
        import numpy as np

        mask = np.zeros((120, 180), np.uint8)
        cv2.rectangle(mask, (30, 30), (75, 90), 255, -1)
        cv2.rectangle(mask, (78, 30), (125, 90), 255, -1)
        mask[10, 10] = 255
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
        cleaned = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
        count, labels, stats, centers = cv2.connectedComponentsWithStats(cleaned)
        assert count - 1 == 2 and stats.shape[1] == 5
        """,
        "exercises": """
        1. Xóa speckle nhưng bảo toàn defect tròn đường kính 5 px; đo recall theo size.
        2. Nối biên đứt theo hướng bằng rectangular kernel; giải thích orientation.
        3. Connected components: lọc area/width/height và trả typed measurements.
        4. Tách hai object dính bằng distance transform + watershed.
        5. So sánh top-hat/black-hat cho ký tự tối và vết sáng nhỏ.
        """,
        "project": "Binary Segmentation Inspector. Acceptance: mask, components, area/center/box, OK/NG; test polarity, border object, empty mask và touching objects.",
    },
    {
        "slug": "08_contour_measurement",
        "title": "Contour, shape và đo lường",
        "outcome": "Shape Inspection Station đo kích thước/góc và có uncertainty budget.",
        "theory": """
        ## Lý thuyết trọng tâm

        Contour area/perimeter phụ thuộc segmentation và sampling. Moments cho centroid nhưng cần xử lý
        `m00=0`. `minAreaRect` có quy ước angle thay đổi theo width/height; phải normalize theo trục sản
        phẩm. Circularity `4πA/P²`, extent `A/(w*h)`, solidity `A/hull_area` chỉ có ý nghĩa khi contour sạch.

        Đo lường công nghiệp cần calibration, repeatability và uncertainty. Hãy lặp cùng part nhiều lần,
        nhiều vị trí FOV và so với gauge/ground truth. Không tuyên bố độ chính xác từ một ảnh.
        """,
        "example": """
        import cv2, math
        import numpy as np

        mask = np.zeros((200, 240), np.uint8)
        cv2.ellipse(mask, (120, 100), (60, 35), 17, 0, 360, 255, -1)
        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        contour = max(contours, key=cv2.contourArea)
        area, perimeter = cv2.contourArea(contour), cv2.arcLength(contour, True)
        circularity = 4 * math.pi * area / (perimeter * perimeter)
        assert 0 < circularity <= 1.05
        """,
        "exercises": """
        1. Trả centroid, box, rotated box, area, perimeter, aspect, extent, solidity, circularity.
        2. Normalize angle của `minAreaRect` sang convention sản phẩm [-90, 90).
        3. Phát hiện contour chạm biên ROI và đánh dấu measurement invalid.
        4. Đo repeatability 30 lần trên ảnh synthetic có noise/jitter.
        5. Lọc defect bằng nhiều feature; ghi rõ nguy cơ false reject/accept.
        """,
        "project": "Shape Inspection Station: presence, position, angle, dimensions, border contact, missing detail. Acceptance: tolerance theo mm, reason code và measurement confidence.",
    },
    {
        "slug": "09_alignment_matching",
        "title": "Alignment, template và difference inspection",
        "outcome": "Căn sản phẩm về master trước khi so sánh defect.",
        "theory": """
        ## Lý thuyết trọng tâm

        Translation/rotation/affine/homography có số bậc tự do tăng dần. Chỉ dùng model đủ cho cơ chế
        dịch chuyển thực; homography không sửa được parallax 3D. Template matching phù hợp biến đổi nhỏ,
        feature matching chịu scale/rotation hơn nhưng cần texture. RANSAC loại correspondence outlier.

        Difference inspection cực nhạy misalignment, ánh sáng và exposure. Cần normalize illumination,
        mask valid overlap, đo registration error và từ chối inspection khi alignment confidence thấp.
        """,
        "example": """
        import cv2
        import numpy as np

        master = np.zeros((160, 220), np.uint8)
        cv2.rectangle(master, (65, 45), (155, 115), 200, -1)
        matrix = cv2.getRotationMatrix2D((110, 80), 6, 1.0)
        current = cv2.warpAffine(master, matrix, (220, 160))
        inverse = cv2.invertAffineTransform(matrix)
        aligned = cv2.warpAffine(current, inverse, (220, 160))
        assert np.mean(cv2.absdiff(master, aligned)) < 3
        """,
        "exercises": """
        1. Letterbox + inverse mapping cho point/box, sai số round-trip < 1 px.
        2. Template matching đa vị trí; xử lý score thấp và peak gần nhau.
        3. ORB + ratio test + RANSAC homography; validate inlier ratio/reprojection error.
        4. PCA orientation và ambiguity 180°; tạo marker để giải ambiguity.
        5. Difference mask robust với brightness offset nhỏ.
        """,
        "project": "Alignment and Difference Inspector. Acceptance: locate→validate alignment→warp→difference→defect; failure gallery cho texture thấp, occlusion, glare và wrong master.",
    },
    {
        "slug": "10_calibration_robot",
        "title": "Calibration, pixel/mm và robot offset",
        "outcome": "Label Center Offset System có validation trên toàn vùng làm việc.",
        "theory": """
        ## Lý thuyết trọng tâm

        Phân biệt image, ROI-local, camera, world và robot frame. Camera pinhole dùng intrinsics K,
        distortion và extrinsics. RMS calibration tổng không đủ: phải xem reprojection error mỗi ảnh và
        coverage điểm calibration. Pixel/mm hằng chỉ hợp mặt phẳng gần fronto-parallel, distortion thấp.

        Với mặt phẳng, homography ánh xạ image↔world. Robot axes có thể đảo hướng so với ảnh (image y
        hướng xuống). Hand-eye calibration là bài toán khác pixel/mm. Validation cần grid points độc lập,
        báo mean/max/p95 error và sai số theo vị trí FOV.
        """,
        "example": """
        import numpy as np

        def transform_points(points: np.ndarray, homography: np.ndarray) -> np.ndarray:
            points = np.asarray(points, dtype=np.float64)
            homogeneous = np.c_[points, np.ones(len(points))]
            mapped = homogeneous @ homography.T
            if np.any(np.abs(mapped[:, 2]) < 1e-12):
                raise ValueError("Point maps to infinity")
            return mapped[:, :2] / mapped[:, 2:3]

        H = np.array([[0.1, 0, -32], [0, -0.1, 24], [0, 0, 1.0]])
        assert np.allclose(transform_points(np.array([[320, 240]]), H), [[0, 0]])
        """,
        "exercises": """
        1. Calibrate chessboard, báo per-image error và coverage map.
        2. Fit affine/homography image→robot từ point pairs; giữ validation points độc lập.
        3. Kiểm tra axis sign, angle convention và rotation center bằng synthetic grid.
        4. Propagate center uncertainty pixel sang mm gần điểm làm việc.
        5. Sinh PLC message có cycle_id, dx, dy, angle, quality và checksum tùy chọn.
        """,
        "project": "Label Center Offset System. Acceptance: bảng true/vision/robot/error trên grid, p95/max error, reject extrapolation ngoài calibrated workspace.",
    },
    {
        "slug": "11_pyqt_foundation",
        "title": "PyQt5 nền tảng và Threshold Viewer",
        "outcome": "GUI tách presentation khỏi processing và hiển thị ảnh đúng color/aspect.",
        "theory": """
        ## Lý thuyết trọng tâm

        Qt là event-driven: main thread xử lý event, paint và signal. Không đặt loop camera hoặc xử lý
        nặng trong slot. Signal/slot giảm coupling. Layout thay cho absolute coordinates. Khi chuyển
        NumPy→QImage cần đúng bytes-per-line, format RGB/grayscale và lifetime/copy của buffer.

        Model/View phù hợp bảng lớn hơn `QTableWidget`. Controls nên cập nhật config model rồi gọi
        processing service; không nhét thuật toán Vision vào MainWindow. Debounce slider để tránh chạy
        pipeline hàng trăm lần/giây.
        """,
        "example": """
        # Chạy cell này sau khi cài PyQt5 và trong môi trường có display.
        def bgr_to_rgb_copy(image):
            import cv2
            import numpy as np
            if image is None or image.ndim != 3 or image.shape[2] != 3:
                raise ValueError("Expected non-empty BGR image")
            return np.ascontiguousarray(cv2.cvtColor(image, cv2.COLOR_BGR2RGB))

        # Phần tạo QApplication/MainWindow nên đặt trong script và guard `if __name__ == '__main__'`.
        """,
        "exercises": """
        1. MainWindow với original/processed panels và responsive layout.
        2. Open/Run/Save, slider threshold, combo color/threshold; validate controls.
        3. Viết image display helper giữ aspect ratio và mapping display↔image.
        4. Debounce slider bằng single-shot QTimer.
        5. Unit test processing/controller không cần mở GUI; smoke test GUI bằng pytest-qt tùy chọn.
        """,
        "project": "PyQt5 Threshold Viewer. Acceptance: resize cửa sổ không méo ảnh, config save/load, lỗi file hiển thị rõ, UI không chứa OpenCV algorithm logic.",
    },
    {
        "slug": "12_realtime_camera",
        "title": "Camera realtime, QThread và lifecycle",
        "outcome": "Live Camera GUI start/stop/reconnect được và không treo.",
        "theory": """
        ## Lý thuyết trọng tâm

        `QObject.moveToThread` + signal/slot thường rõ lifecycle hơn subclass QThread. Không cập nhật widget
        từ worker. Frame rate acquisition, processing và display có thể khác nhau; queue latest-frame
        giảm latency, còn FIFO bảo toàn mọi frame nhưng tăng backlog. Chọn theo traceability requirement.

        Camera lifecycle: DISCONNECTED→CONNECTING→READY→STREAMING→ERROR/STOPPING. Mọi `VideoCapture`
        phải release trong `finally`. Reconnect cần bounded exponential backoff, cancellation và alarm;
        không loop retry vô hạn không log.
        """,
        "example": """
        from dataclasses import dataclass
        import time

        @dataclass
        class FpsMeter:
            alpha: float = 0.1
            fps: float = 0.0
            last: float | None = None
            def tick(self, now: float | None = None) -> float:
                now = time.perf_counter() if now is None else now
                if self.last is not None and now > self.last:
                    instant = 1.0 / (now - self.last)
                    self.fps = instant if self.fps == 0 else self.alpha * instant + (1-self.alpha)*self.fps
                self.last = now
                return self.fps
        """,
        "exercises": """
        1. Fake camera hỗ trợ delay, disconnect và corrupted frame theo kịch bản.
        2. CameraWorker emit frame/error/state; stop có timeout và cleanup.
        3. So sánh FIFO, bounded drop-oldest và latest-frame bằng latency/backlog.
        4. Trigger inspection tách khỏi live preview; giữ đúng cycle_id/frame.
        5. Test reconnect, rapid start-stop, đóng app khi đang process.
        """,
        "project": "Live Camera Vision GUI. Acceptance: 30 phút synthetic stream không tăng RAM bất thường, UI responsive, FPS/cycle time, reconnect và offline debug mode.",
    },
    {
        "slug": "13_recipe_roi_plc",
        "title": "ROI teach, recipe, state machine và PLC communication",
        "outcome": "Vision Workbench có recipe versioned và protocol chống nhầm cycle.",
        "theory": """
        ## Lý thuyết trọng tâm

        ROI lưu trong tọa độ ảnh gốc, không phải widget. Mapping display↔image phải gồm scale và letterbox
        offset. Recipe là artifact versioned gồm config, ROI, master, model, calibration và checksum;
        validate toàn bộ trước khi activate, rồi đổi recipe atomically.

        TCP là byte stream, không bảo toàn message boundary. Protocol cần framing (newline/length), encoding,
        schema, cycle_id, ACK, timeout và duplicate policy. State machine phải từ chối transition trái phép.
        Serial/PLC I/O chạy ngoài UI thread. Đây là nội dung được nâng từ capstone lên một tuần riêng.
        """,
        "example": """
        from dataclasses import dataclass

        @dataclass(frozen=True)
        class Trigger:
            model: str
            cycle_id: str

        def parse_message(line: str) -> Trigger:
            parts = line.strip().split(",")
            if len(parts) != 3 or parts[0] != "TRIGGER" or not all(parts[1:]):
                raise ValueError(f"Invalid protocol message: {line!r}")
            return Trigger(model=parts[1], cycle_id=parts[2])

        assert parse_message("TRIGGER,MODEL_A,12345\\n").cycle_id == "12345"
        """,
        "exercises": """
        1. Mapping point/rectangle/polygon giữa widget letterbox và ảnh; round-trip < 1 px.
        2. Recipe v2 có JSON schema thủ công, checksum assets và atomic activation.
        3. State machine IDLE/CONNECTING/READY/RUNNING/ERROR/STOPPING; test mọi transition.
        4. TCP simulator chia một message thành nhiều packet và gộp nhiều message một packet.
        5. Implement timeout, ACK, duplicate cycle_id, reconnect và idempotent RESULT.
        """,
        "project": "Vision Workbench. Acceptance: teach ROI, recipe switch, intermediate images, OK/NG saving, CSV/log, PLC simulator; không nhầm response giữa cycle.",
    },
    {
        "slug": "14_yolo_dataset_training",
        "title": "Dataset, training và đánh giá YOLO",
        "outcome": "Thí nghiệm detector có split chống leakage và error analysis.",
        "theory": """
        ## Lý thuyết trọng tâm

        Chọn classification/detection/segmentation/pose/anomaly theo output nghiệp vụ; không mặc định YOLO.
        Split theo part/lot/video/camera/time group trước khi random để tránh leakage. Annotation convention,
        hard negatives và điều kiện chiếu sáng thường quan trọng hơn đổi model.

        Precision/recall/mAP phải kèm protocol và per-class/slice. Threshold chọn trên validation theo cost
        false accept/false reject; test chỉ dùng sau khi khóa quyết định. Augmentation phải giữ nguyên label
        semantics và mô phỏng variation có thật. Ghi dataset/model/code/config version cho mỗi run.
        """,
        "example": """
        from collections import defaultdict

        records = [
            {"image": "lot1_a.jpg", "group": "lot1", "label": "ok"},
            {"image": "lot1_b.jpg", "group": "lot1", "label": "scratch"},
            {"image": "lot2_a.jpg", "group": "lot2", "label": "ok"},
        ]
        by_group = defaultdict(list)
        for record in records: by_group[record["group"]].append(record)
        assert sum(map(len, by_group.values())) == len(records)
        # Split keys của by_group, không split từng ảnh độc lập.
        """,
        "exercises": """
        1. Viết dataset validator: corrupt image, box invalid, class unknown, duplicate/leakage.
        2. Audit class/object size/aspect/camera/lot và tạo actionable report.
        3. Thiết kế augmentation matrix: biến đổi nào hợp/không hợp từng defect.
        4. So sánh hai config bằng cùng split/seed/evaluator; không cherry-pick test.
        5. Error taxonomy FP/FN/wrong class/duplicate/localization/domain/annotation.
        """,
        "project": "Factory Object Detector. Acceptance: dataset card, experiment log, independent test, per-slice metrics, failure gallery và quyết định threshold có lý do.",
    },
    {
        "slug": "15_yolo_opencv_deployment",
        "title": "YOLO + OpenCV precision localization và deployment",
        "outcome": "Hybrid locator đo center/angle chính xác và benchmark được.",
        "theory": """
        ## Lý thuyết trọng tâm

        Detector coarse locate, OpenCV refine contour/edge trong crop để đo chính xác. Letterbox metadata
        phải map box về ảnh gốc trước khi crop. NMS loại prediction chồng lặp cùng object; confidence và IoU
        threshold ảnh hưởng FP/FN khác nhau.

        Load model một lần, warm-up, tách preprocess/inference/postprocess timing. ONNX export cần kiểm parity
        trên representative inputs, dynamic/static shape, layout, dtype và opset. Báo p50/p95, throughput,
        peak RAM/VRAM và hardware; không chỉ FPS tốt nhất.
        """,
        "example": """
        def map_box_from_letterbox(box, scale, pad_left, pad_top, original_size):
            x1, y1, x2, y2 = box
            width, height = original_size
            mapped = ((x1-pad_left)/scale, (y1-pad_top)/scale,
                      (x2-pad_left)/scale, (y2-pad_top)/scale)
            a, b, c, d = mapped
            return (max(0, min(width, a)), max(0, min(height, b)),
                    max(0, min(width, c)), max(0, min(height, d)))

        assert map_box_from_letterbox((10, 20, 110, 120), 0.5, 10, 20, (300, 300)) == (0, 0, 200, 200)
        """,
        "exercises": """
        1. Implement letterbox metadata và round-trip boxes/keypoints.
        2. Implement class-aware NMS và test duplicate/wrong class/empty input.
        3. Refine box bằng contour, reject khi segmentation confidence thấp/chạm crop border.
        4. So sánh native model và ONNX outputs bằng tolerance/IoU, không chỉ nhìn ảnh.
        5. Benchmark batch 1/n, CPU/GPU; stage timing và cold/warm start.
        """,
        "project": "YOLO + OpenCV Precision Locator. Acceptance: pixel/mm error với ground truth, uncertainty/reject policy, model tách khỏi GUI, benchmark và parity report.",
    },
    {
        "slug": "16_capstone",
        "title": "Capstone Vision Inspection System",
        "outcome": "Hệ thống inspection có thể bàn giao, vận hành và phục hồi lỗi.",
        "theory": """
        ## Kiến trúc đích

        `Acquisition → Trigger/Controller → Vision Pipeline → Decision → PLC/Result Sink`, trong khi GUI
        chỉ quan sát/điều khiển qua event. Recipe/model/calibration được version; mọi cycle có ID xuyên suốt
        log, ảnh và production record. Timeout áp cho acquisition, processing và communication.

        Production readiness gồm: fail-safe UNKNOWN, state machine, reconnect, bounded resources, atomic
        recipe, traceability, clock/timestamp policy, disk retention, health checks và runbook. Acceptance
        test phải mô phỏng camera/PLC disconnect, model/config thiếu, no/multiple object, timeout và disk full.
        """,
        "example": """
        from dataclasses import dataclass
        from time import perf_counter

        @dataclass(frozen=True)
        class CycleTrace:
            cycle_id: str
            recipe_version: str
            model_version: str
            status: str
            total_ms: float

        def timed_cycle(cycle_id, inspect):
            started = perf_counter()
            status = inspect()
            return CycleTrace(cycle_id, "recipe-v1", "model-v1", status,
                              (perf_counter() - started) * 1000)
        """,
        "exercises": """
        1. Viết architecture decision records cho queue policy, recipe activation và error policy.
        2. Fault-injection matrix: camera/PLC/model/config/disk/timeout/corrupt frame.
        3. Soak test 8 giờ bằng simulator; theo dõi RAM, handle/thread, latency và error rate.
        4. Golden dataset + regression gate cho metric, geometry và cycle time.
        5. Viết operator runbook: start, change model, alarm recovery, backup/export logs.
        """,
        "project": "Complete Vision Inspection System. Acceptance: camera/folder, PLC simulator, ROI/recipe/calibration, OpenCV hoặc AI, GUI responsive, traceability, tests, benchmark, demo và recovery runbook.",
    },
]


def notebook_for(week: int, spec: dict) -> dict:
    setup = """
    from pathlib import Path
    import random
    import sys
    import numpy as np

    SEED = 42
    random.seed(SEED)
    np.random.seed(SEED)
    REPO_ROOT = Path.cwd().resolve()
    print(f"Python: {sys.version.split()[0]} | Root: {REPO_ROOT} | Seed: {SEED}")
    """
    cells = [
        md(f"""
        # Tuần {week:02d} — {spec['title']}

        **Kết quả đầu ra:** {spec['outcome']}

        Thời lượng gợi ý: 6 ngày × 6–8 giờ. Tỷ lệ: 25% lý thuyết, 55% code, 20% test/debug.

        > Quy tắc: không chuyển bài khi chưa tự code lại, giải thích được, nêu failure modes và biết
        > cách kiểm chứng nguyên nhân.
        """),
        md("""
        ## Pre-flight checklist

        - [ ] Đã ôn lại bài trước mà không nhìn lời giải.
        - [ ] Ghi rõ input shape, dtype, color space, coordinate convention và đơn vị.
        - [ ] Có baseline/case đơn giản để biết expected result.
        - [ ] Tạo `LEARNING_LOG.md`: giả thuyết, lỗi, evidence, kết luận.
        """),
        code(setup),
        md(spec["theory"]),
        md("## Ví dụ tối thiểu có thể chạy"),
        code(spec["example"]),
        md("""
        ## Kiểm tra hiểu bài

        1. Input contract là gì? Điều gì xảy ra nếu shape/dtype/config sai?
        2. Thuật toán đang dựa trên giả định vật lý hoặc dữ liệu nào?
        3. Ba failure mode quan trọng nhất là gì?
        4. Metric nào chứng minh kết quả tốt trên nhiều ảnh?
        5. Có bước nào mutate/copy dữ liệu hoặc gây latency ẩn không?
        """),
        md("## Bài tập bắt buộc\n\n" + spec["exercises"]),
        code("""
        # TODO: Viết lời giải của bạn tại đây. Không xóa assertion; hãy bổ sung edge cases.
        def student_solution(*args, **kwargs):
            raise NotImplementedError("Implement me")
        """),
        md("""
        ## Test tự kiểm tra

        Viết test theo ba lớp: happy path, boundary và invalid input. Với xử lý ảnh, thêm ảnh synthetic
        có ground truth biết trước. Với concurrency/I/O, dùng fake và timeout ngắn; test không được phụ
        thuộc camera, PLC hay model proprietary.
        """),
        code("""
        # Mẫu test — thay bằng contract thật của bài.
        def assert_raises(error_type, function, *args, **kwargs):
            try:
                function(*args, **kwargs)
            except error_type:
                return
            raise AssertionError(f"Expected {error_type.__name__}")

        print("Hãy bổ sung ít nhất 10 assertions cho bài tuần này.")
        """),
        md(f"""
        ## Project cuối tuần

        {spec['project']}

        **Hồ sơ phải nộp:** source, tests, config, dataset/synthetic generator, pipeline diagram, benchmark,
        failure gallery, README chạy lại, learning log. Không chấm bằng số cell đã chạy.
        """),
        md("""
        ## Exit ticket

        - [ ] Tôi tự viết lại core algorithm từ file trắng.
        - [ ] Tôi giải thích được từng stage và parameter quan trọng.
        - [ ] Tôi chạy trên batch dữ liệu, không chỉ một ảnh.
        - [ ] Tôi có test cho failure modes và numerical tolerance.
        - [ ] Tôi ghi cycle time/metric và một quyết định cải tiến dựa trên evidence.

        Tự chấm mức 1–5: chạy mẫu → hiểu → tự xây → dữ liệu thực → production.
        """),
    ]
    return {
        "cells": cells,
        "metadata": {
            "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
            "language_info": {"name": "python", "version": "3.10"},
        },
        "nbformat": 4,
        "nbformat_minor": 5,
    }


def diagnostic_notebook() -> dict:
    return {
        "cells": [
            md("""
            # Kiểm tra đầu vào — Industrial Vision Diagnostic

            Đây là bài **đánh giá năng lực đầu vào**, không phải cuộc thi viết thuật toán phức tạp. Mục tiêu là
            kiểm tra bạn có thể biến một yêu cầu inspection thành pipeline chạy ổn định trên cả một folder hay
            chưa. Thời gian tối đa một ngày (khoảng 6–8 giờ), không xem lại code cũ.

            **Bài toán:** trong mỗi ảnh, hãy tìm vật thể chính, đo tâm và góc, sau đó trả một trong ba trạng thái:

            - `OK`: ảnh đọc được, chỉ có một vật thể hợp lệ và phép đo nằm trong tolerance.
            - `NG`: ảnh đủ tin cậy để đo nhưng sản phẩm vi phạm tiêu chuẩn, ví dụ nhiều vật thể hoặc sai góc.
            - `UNKNOWN`: không đủ dữ liệu để kết luận, ví dụ file hỏng, không thấy vật thể hoặc ảnh quá kém.

            > Nguyên tắc an toàn: lỗi camera/file không đồng nghĩa sản phẩm lỗi. Khi không chắc, dùng
            > `UNKNOWN` cùng một `reason` cụ thể; không ép thành `OK` hoặc `NG`.
            """),
            md("""
            ## 1. Kết quả cần đạt và giới hạn bài

            Pipeline bắt buộc:

            `enumerate → safe read → grayscale → blur → threshold → contour → filter → center/angle →`
            `decision → overlay → CSV`

            Khi hoàn thành, chương trình phải:

            1. xử lý file theo thứ tự xác định và không dừng batch vì một file lỗi;
            2. tạo đúng một record CSV cho mỗi file đã enumerate, kể cả file hỏng;
            3. lưu overlay cho ảnh đọc được để người khác kiểm tra bằng mắt;
            4. có reason code giải thích mọi quyết định;
            5. báo số `OK/NG/UNKNOWN`, số lỗi đọc và latency median/p95;
            6. có test tự động cho logic quan trọng, không chỉ chạy thủ công.

            **Không bắt buộc:** GUI, camera thật, deep learning, database hay đa luồng. Làm thêm các phần này
            không bù được lỗi ở pipeline cơ bản.
            """),
            md("""
            ## 2. Chuẩn bị bộ ảnh — mỗi nhóm kiểm tra điều gì?

            Tạo hoặc dùng `data/diagnostic/` có tối thiểu 2 ảnh cho mỗi nhóm. Tên file nên chứa nhãn, ví dụ
            `normal_01.png`, để có thể tạo ground truth đơn giản.

            | Nhóm | Nội dung ảnh | Năng lực được kiểm tra | Kỳ vọng ban đầu |
            |---|---|---|---|
            | `normal` | một vật thể rõ, nền đồng nhất | happy path | thường là `OK` |
            | `no_object` | chỉ có nền | tránh contour nhiễu | `UNKNOWN/NO_OBJECT` |
            | `multiple_object` | từ hai vật thể trở lên | đếm sau filter | `NG/MULTIPLE_OBJECTS` |
            | `low_contrast` | vật thể gần mức xám nền | giới hạn threshold | `UNKNOWN` hoặc reason đã định nghĩa |
            | `blur` | cạnh bị nhòe | độ ổn định contour/góc | không crash; giải thích kết quả |
            | `glare` | vùng phản sáng mạnh | contour bị chia/cắt | không crash; giải thích kết quả |
            | `corrupted` | extension ảnh, bytes không hợp lệ | safe read/error policy | `UNKNOWN/READ_ERROR` |

            Nếu không có ảnh thật, được phép sinh ảnh synthetic bằng OpenCV: nền tối, hình chữ nhật sáng có góc
            biết trước, sau đó thêm blur, gradient hoặc vùng trắng để mô phỏng lỗi. Ghi rõ ảnh nào là synthetic.
            """),
            code("""
            from pathlib import Path

            IMAGE_DIR = Path("data/diagnostic")
            OUTPUT_DIR = Path("artifacts/diagnostic")
            SUPPORTED_EXTENSIONS = {".png", ".jpg", ".jpeg", ".bmp", ".tif", ".tiff"}

            # TODO 1: kiểm tra IMAGE_DIR tồn tại và là directory.
            # TODO 2: tạo OUTPUT_DIR / "overlays" khi bắt đầu batch.
            # TODO 3: không ghi output vào trong IMAGE_DIR.
            """),
            md("""
            ## 3. Lý thuyết từng stage trong pipeline

            ### 3.1 `enumerate` — xác định chính xác batch đầu vào

            Duyệt file bằng `pathlib.Path`, lọc extension không phân biệt hoa/thường và `sorted(...)` để hai lần
            chạy có cùng thứ tự. Enumeration chỉ tìm candidate; extension đúng **không đảm bảo** file đọc được.
            Không duyệt recursive trừ khi đã có quy ước tránh đọc nhầm folder output.

            **Tự kiểm tra:** file `A.PNG` có được nhận không? File text đổi tên thành `.png` được xử lý ở stage nào?

            ### 3.2 `safe read` — biến lỗi I/O thành dữ liệu có kiểm soát

            `cv2.imread(...)` thường trả `None` khi file hỏng hoặc codec không đọc được; không phải lúc nào cũng
            ném exception. Vì vậy phải kiểm tra cả exception, `image is None` và `image.size == 0`. Lỗi một file
            tạo record `UNKNOWN/READ_ERROR`, được log, rồi batch tiếp tục.

            Recipe hoặc folder cấu hình sai có thể fail-fast vì cả batch không còn ý nghĩa; một ảnh hỏng là
            item-level error nên record-and-continue.

            ### 3.3 `grayscale` — giảm bài toán màu về cường độ sáng

            OpenCV đọc ảnh màu theo thứ tự **BGR**, không phải RGB. `cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)`
            tạo ảnh `H×W`, thường là `uint8`. Nếu loader nhận cả ảnh grayscale, contract phải nói rõ cách xử lý
            hai shape `(H, W)` và `(H, W, 3)`.

            ### 3.4 `blur` — giảm nhiễu trước threshold

            Gaussian blur làm trơn dao động nhỏ để mask ít đốm hơn. Kernel phải là số dương lẻ, ví dụ `(5, 5)`.
            Kernel quá lớn làm mất cạnh và thay đổi kích thước vật thể; đây là tham số cần đo.

            ### 3.5 `threshold` — biến mức xám thành foreground/background

            Threshold tạo mask nhị phân gồm 0 và 255. Threshold cố định phù hợp khi ánh sáng ổn định; Otsu tự
            chọn ngưỡng từ histogram; adaptive threshold hữu ích khi nền sáng không đều nhưng dễ tạo vùng giả.
            Phải quyết định vật thể sáng trên nền tối (`BINARY`) hay ngược lại (`BINARY_INV`).

            ### 3.6 `contour` — tìm biên vùng liên thông

            `cv2.findContours` trả đường biên từ mask, không trả “vật thể đúng” theo nghĩa nghiệp vụ.
            `RETR_EXTERNAL` thường phù hợp khi chỉ cần biên ngoài. Nhiễu nhỏ và cả vùng nền đều có thể trở thành
            contour, nên chưa được ra decision ở stage này.

            ### 3.7 `filter` — chuyển contour thành candidate hợp lệ

            Lọc theo `area`, kích thước, aspect ratio hoặc ROI. Ngưỡng thuộc **recipe/config**, cần có đơn vị và
            validation. Đếm multiple object **sau filter**; nếu đếm contour thô, một đốm nhiễu có thể làm ảnh
            bình thường thành `NG`.

            ### 3.8 `center/angle` — đo hình học và nêu convention

            Có thể dùng moments cho centroid và `cv2.minAreaRect` cho rotated rectangle. Với moments, `m00 == 0`
            phải được xử lý để tránh chia cho 0. Góc của `minAreaRect` phụ thuộc quy ước cạnh; hãy chuẩn hóa về
            một miền đã công bố, ví dụ `[-90°, 90°)`, rồi test bằng hình synthetic có góc biết trước.

            ### 3.9 `decision` — tách phép đo khỏi luật nghiệp vụ

            Decision chỉ nhận measurements/quality flags, không tự đọc ảnh hoặc vẽ overlay. Thứ tự ưu tiên gợi ý:
            lỗi đọc/quality không đủ → `UNKNOWN`; không có candidate → `UNKNOWN`; nhiều candidate → `NG`; một
            candidate ngoài tolerance → `NG`; còn lại → `OK`.

            ### 3.10 `overlay` — bằng chứng trực quan

            Vẽ contour/box, tâm, góc, status và reason lên **bản copy của ảnh gốc**. Màu gợi ý: xanh `OK`, đỏ
            `NG`, vàng `UNKNOWN`. Kiểm tra giá trị trả về của `cv2.imwrite`; lưu thất bại không được im lặng.

            ### 3.11 `CSV` — traceability cho batch

            Mỗi input có đúng một dòng. Tối thiểu nên có:
            `file_name,status,reason,object_count,center_x_px,center_y_px,angle_deg,area_px2,latency_ms,error`.
            Trường đo không có giá trị để rỗng, không ghi số giả như `(0, 0)`. Ghi header một lần và giữ schema
            ổn định giữa các lần chạy.
            """),
            md("""
            ## 4. Data contract và decision table

            Trước khi code, hãy viết contract cho kết quả một ảnh:

            | Field | Kiểu | Ý nghĩa |
            |---|---|---|
            | `file_name` | `str` | tên input dùng để trace |
            | `status` | `OK/NG/UNKNOWN` | kết luận nghiệp vụ |
            | `reason` | `str` | reason code ổn định, viết hoa |
            | `object_count` | `int` | số candidate sau filter |
            | `center_x_px`, `center_y_px` | `float \\| None` | chỉ có khi đo được object |
            | `angle_deg` | `float \\| None` | theo convention đã ghi |
            | `area_px2` | `float \\| None` | diện tích contour đã chọn |
            | `latency_ms` | `float` | thời gian xử lý item |
            | `error` | `str` | chi tiết kỹ thuật; không thay reason code |

            Decision table tối thiểu:

            | Điều kiện ưu tiên | Status | Reason |
            |---|---|---|
            | đọc ảnh thất bại | `UNKNOWN` | `READ_ERROR` |
            | không có candidate | `UNKNOWN` | `NO_OBJECT` |
            | có từ 2 candidate hợp lệ | `NG` | `MULTIPLE_OBJECTS` |
            | đúng 1 candidate, quality không đạt | `UNKNOWN` | `LOW_QUALITY` |
            | đúng 1 candidate, góc ngoài tolerance | `NG` | `ANGLE_OUT_OF_TOLERANCE` |
            | đúng 1 candidate, mọi điều kiện đạt | `OK` | `PASS` |

            `low contrast`, `blur`, `glare` không tự động là một status nếu chưa định nghĩa cách đo quality.
            Có thể xây quality gate có metric/ngưỡng, hoặc để pipeline quyết định từ mask rồi phân tích failure
            bằng số liệu. Hãy ghi rõ lựa chọn; không kết luận chỉ bằng cảm giác.
            """),
            md("""
            ## 5. Bài tập triển khai — từng checkpoint

            ### A — I/O và batch an toàn (60–90 phút)

            1. Viết `enumerate_images(image_dir)` trả danh sách `Path` deterministic.
            2. Viết `safe_read(path)` phân biệt ảnh hợp lệ và `READ_ERROR`.
            3. Chạy batch có corrupted file; chứng minh file sau nó vẫn được xử lý.
            4. Tạo một record cho mọi input, kể cả khi chưa có thuật toán Vision.

            **Đạt khi:** số record bằng số file candidate và không có exception làm dừng batch.

            ### B — segmentation và candidate (90–120 phút)

            1. Viết riêng `to_gray`, `denoise`, `make_mask`, `find_candidates`.
            2. Đưa threshold, blur kernel, min/max area vào config có validation.
            3. Lưu mask debug cho ít nhất một ảnh của mỗi nhóm trong lúc phát triển.
            4. Giải thích bằng histogram/mask vì sao low contrast hoặc glare thất bại.

            **Đạt khi:** normal có đúng một candidate ổn định và no-object không bị nhiễu nhỏ đánh lừa.

            ### C — measurement và decision (60–90 phút)

            1. Tính area, center, angle và xử lý contour suy biến.
            2. Công bố angle convention và tolerance.
            3. Viết decision dạng pure function nhận measurements/flags.
            4. Kiểm tra đủ `NO_OBJECT`, `MULTIPLE_OBJECTS`, angle fail và pass.

            **Đạt khi:** cùng measurements luôn cho cùng decision và một reason code dễ hiểu.

            ### D — overlay, CSV và summary (60–90 phút)

            1. Vẽ lên bản copy; tên overlay không đè input.
            2. Xuất CSV có schema cố định, một dòng cho mỗi file.
            3. Báo tổng item, lỗi đọc, `OK/NG/UNKNOWN`, median và p95.
            4. Rerun vào output sạch và so sánh tính deterministic.

            **Đạt khi:** truy được từ một dòng CSV tới đúng input và overlay.

            ### E — test và báo cáo (60–90 phút)

            1. Unit test config, decision, center/angle và edge cases.
            2. Integration test với folder tạm gồm ảnh hợp lệ + corrupted file.
            3. Lưu pytest output và benchmark.
            4. Viết failure journal: triệu chứng → giả thuyết → evidence → kết luận/cải tiến.

            **Đạt khi:** test bắt được lỗi thật, không chỉ kiểm tra “không crash”.
            """),
            code("""
            from dataclasses import dataclass
            from typing import Literal

            Status = Literal["OK", "NG", "UNKNOWN"]

            @dataclass(frozen=True)
            class DiagnosticConfig:
                threshold: int
                blur_kernel: int
                min_area_px2: float
                max_area_px2: float
                max_abs_angle_deg: float

                def validate(self) -> None:
                    # TODO: threshold [0, 255], kernel dương lẻ,
                    # area hợp lệ và tolerance không âm.
                    raise NotImplementedError

            def inspect_one(path: Path, config: DiagnosticConfig) -> dict:
                \"\"\"Run all image stages and always return one result record.\"\"\"
                raise NotImplementedError

            def inspect_folder(image_dir: Path, output_dir: Path, config: DiagnosticConfig) -> dict:
                \"\"\"Process a deterministic batch, save evidence, and return a summary.\"\"\"
                raise NotImplementedError
            """),
            md("""
            ## 6. Test bắt buộc và cách hiểu edge case

            Tối thiểu 12 test, gồm:

            - **enumeration:** extension hoa/thường, file không phải ảnh, thứ tự deterministic;
            - **safe read:** path không tồn tại, corrupted bytes, ảnh grayscale và BGR;
            - **config:** threshold ngoài `[0,255]`, kernel chẵn/0, `min_area >= max_area`;
            - **geometry:** rectangle synthetic có center/góc biết trước, contour có `m00 == 0`;
            - **decision:** từng dòng decision table và thứ tự ưu tiên;
            - **batch:** item lỗi ở giữa không ngăn item cuối; CSV vẫn đủ dòng;
            - **output:** overlay không mutate input và write failure không bị bỏ qua.

            Với số thực, dùng tolerance (`pytest.approx` hoặc `np.isclose`). Test angle cần chấp nhận biểu diễn
            hình học tương đương theo convention đã chọn.
            """),
            code("""
            # TODO — chuyển các case này thành pytest tests độc lập.
            required_decision_cases = [
                {"read_ok": False, "count": 0, "quality_ok": False, "angle_deg": None,
                 "expected": ("UNKNOWN", "READ_ERROR")},
                {"read_ok": True, "count": 0, "quality_ok": True, "angle_deg": None,
                 "expected": ("UNKNOWN", "NO_OBJECT")},
                {"read_ok": True, "count": 2, "quality_ok": True, "angle_deg": None,
                 "expected": ("NG", "MULTIPLE_OBJECTS")},
                {"read_ok": True, "count": 1, "quality_ok": False, "angle_deg": 0.0,
                 "expected": ("UNKNOWN", "LOW_QUALITY")},
                {"read_ok": True, "count": 1, "quality_ok": True, "angle_deg": 12.0,
                 "expected": ("NG", "ANGLE_OUT_OF_TOLERANCE")},
                {"read_ok": True, "count": 1, "quality_ok": True, "angle_deg": 1.0,
                 "expected": ("OK", "PASS")},
            ]
            """),
            md("""
            ## 7. Đánh giá định lượng và hiệu năng

            Không kết luận “pipeline tốt” chỉ vì vài overlay trông đúng.

            1. Tạo ground truth `file_name,expected_status` hoặc suy ra nhãn từ prefix tên file.
            2. Tính số đúng/tổng và confusion matrix cho `OK/NG/UNKNOWN`.
            3. Báo kết quả riêng từng nhóm; accuracy chung có thể che giấu việc mọi ảnh glare đều sai.
            4. Với synthetic data, báo MAE hoặc max error của center/angle.
            5. Đo từng ảnh bằng `time.perf_counter`; báo median/p95 và ghi rõ có tính disk I/O hay không.

            Với batch nhỏ, p95 chỉ mang tính tham khảo. Không thêm thread trước khi có baseline và bottleneck.
            5 điểm performance chấm cách đo và lập luận, không chấm code phức tạp.
            """),
            md("""
            ## 8. Logging và error policy

            Log nên có `file_name`, `stage`, `status/reason`, `latency_ms`; khi lỗi thêm exception type/message.

            | Loại lỗi | Policy gợi ý |
            |---|---|
            | input folder không tồn tại / config invalid | fail-fast trước batch |
            | một file hỏng / ảnh rỗng | record `UNKNOWN`, log, continue |
            | contour suy biến | record `UNKNOWN/MEASUREMENT_ERROR`, continue |
            | không ghi được overlay | ghi output error; không giả vờ thành công |
            | không ghi được CSV | batch thất bại vì mất traceability |

            Tránh `except Exception: pass`. Nếu bắt exception rộng tại boundary từng item để bảo vệ batch, vẫn
            phải lưu exception/reason; các hàm core nên bắt lỗi cụ thể để test phát hiện bug lập trình.
            """),
            md("""
            ## 9. Rubric 100 điểm — evidence cần có

            | Hạng mục | Điểm | Evidence để đạt điểm cao |
            |---|---:|---|
            | Correctness & edge cases | 30 | đúng pipeline/decision, xử lý 7 nhóm và input bất thường |
            | Cấu trúc & type | 15 | tách trách nhiệm, config/result rõ, type hint, không global state ẩn |
            | Test | 15 | ≥12 test có happy/boundary/invalid/integration |
            | Logging & error policy | 10 | phân biệt batch/item error, reason ổn định, không nuốt lỗi |
            | Batch & report | 10 | lỗi không dừng batch, CSV đủ dòng, overlay/summary truy vết được |
            | Quantitative evaluation | 10 | ground truth, metric tổng + theo nhóm, sai số geometry nếu có |
            | Performance | 5 | phương pháp đo hợp lệ, median/p95 và bối cảnh benchmark |
            | Giải thích failure | 5 | dùng histogram/mask/log nối triệu chứng với nguyên nhân |

            Lỗi nghiêm trọng như batch dừng ở corrupted file, không có CSV hoặc đánh đồng `UNKNOWN` với `NG`
            sẽ làm mất phần lớn điểm correctness/batch dù ảnh normal chạy đúng.

            ### Chọn điểm bắt đầu

            - `<30`: bắt đầu tuần 1.
            - `30–59`: tuần 2 nhưng vẫn hoàn thành project tuần 1.
            - `60–79`: tuần 4 hoặc 5 tùy điểm yếu là Python engineering hay NumPy/OpenCV.
            - `>=80` nhưng thiếu test/logging: tuần 3 để củng cố kiến trúc và error policy.
            - `>=80` production-quality: tuần 5 hoặc nhánh PyQt nếu nền OpenCV đã vững.

            Không chỉ nhìn tổng điểm. Ví dụ 82 điểm nhưng test bằng 0 không phải production-quality.
            """),
            md("""
            ## 10. Evidence cần nộp và checklist cuối

            ```text
            diagnostic_submission/
            ├── README.md
            ├── src/
            ├── tests/
            ├── config.json
            ├── results.csv
            ├── summary.json
            ├── overlays/
            ├── evidence/
            │   ├── pytest.txt
            │   ├── benchmark.md
            │   ├── confusion_matrix.csv
            │   └── failure_gallery/
            └── BUG_JOURNAL.md
            ```

            - [ ] Người khác chạy lại được chỉ từ lệnh trong README.
            - [ ] `results.csv` có đúng một dòng cho mỗi file candidate.
            - [ ] Summary có processed/read_failed và số `OK/NG/UNKNOWN`.
            - [ ] Overlay hiển thị candidate, tâm, góc, status và reason.
            - [ ] Có pytest output, latency median/p95 và metric theo nhóm.
            - [ ] Failure journal giải thích low contrast, blur, glare bằng evidence.
            - [ ] Tự chấm từng dòng rubric và viết recommendation tuần bắt đầu.

            **Acceptance tối thiểu:** batch đi qua corrupted file, không crash ở contour rỗng/suy biến, output
            truy vết được và decision không đánh đồng lỗi dữ liệu với sản phẩm NG.
            """),
        ],
        "metadata": {
            "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
            "language_info": {"name": "python", "version": "3.10"},
        },
        "nbformat": 4,
        "nbformat_minor": 5,
    }


def basic_review_notebook() -> dict:
    return {
        "cells": [
            md("""
            # Ôn tập nền tảng Python trước lộ trình

            Notebook này dành cho 2–4 ngày ôn nhanh. Mục tiêu không phải học hết Python mà là đủ nền
            để đọc, viết và debug các bài Vision phía sau.

            **Sau phần này bạn cần làm được:** biểu diễn một detection bằng dict, kiểm tra điều kiện
            OK/NG/UNKNOWN, xử lý danh sách detection, viết function có validation, đọc/ghi JSON và
            không làm chương trình dừng khi một record lỗi.
            """),
            md("""
            ## 1. Biến, kiểu dữ liệu và phép toán

            - `int`, `float`: pixel, kích thước, confidence, góc và thời gian.
            - `str`: class name, reason code, đường dẫn.
            - `bool`: điều kiện đúng/sai; `None`: chưa có dữ liệu.
            - `==` so sánh giá trị; `is None` kiểm tra giá trị thiếu.
            - `and`, `or`, `not` kết hợp điều kiện. Chú ý thứ tự ưu tiên; dùng ngoặc khi logic dài.

            Luôn ghi đơn vị trong tên khi có thể: `width_px`, `offset_mm`, `cycle_ms`. Không trộn pixel
            với mm. Confidence phải trong `[0, 1]`; box `xyxy` hợp lệ cần `x2 > x1`, `y2 > y1`.
            """),
            code("""
            x1, y1, x2, y2 = 100, 120, 300, 240
            width_px = x2 - x1
            height_px = y2 - y1
            area_px2 = width_px * height_px
            center = ((x1 + x2) / 2, (y1 + y2) / 2)

            assert width_px == 200
            assert height_px == 120
            assert area_px2 == 24_000
            assert center == (200, 180)
            """),
            md("""
            ### Bài tập 1

            1. Tính khoảng cách Euclidean giữa hai tâm `(100, 50)` và `(160, 130)`.
            2. Với scale `0.05 mm/px`, đổi offset `(20, -10) px` sang mm.
            3. Kiểm tra các box `(0,0,10,10)`, `(5,5,5,8)`, `(8,4,2,10)` có hợp lệ không.
            4. Giải thích vì sao `uint8(250) + 10` có thể nguy hiểm trong xử lý ảnh.
            """),
            code("""
            # TODO — Bài tập 1
            # distance = ...
            # offset_mm = ...
            """),
            md("""
            ## 2. Điều kiện và decision logic

            Thứ tự điều kiện là một phần của specification. Với hệ thống inspection:

            1. Dữ liệu/camera lỗi → `UNKNOWN`, không phải NG.
            2. Không tìm thấy hoặc confidence thấp → `UNKNOWN`.
            3. Đã đo tin cậy nhưng vi phạm tolerance → `NG`.
            4. Đủ mọi điều kiện → `OK`.

            Early return giúp mỗi nhánh có reason code cụ thể và tránh một biểu thức boolean quá dài.
            """),
            code("""
            def decide_status(
                *, found: bool, confidence: float, angle_deg: float,
                min_confidence: float = 0.7, max_abs_angle_deg: float = 3.0,
            ) -> tuple[str, str]:
                if not 0 <= confidence <= 1:
                    raise ValueError("confidence must be in [0, 1]")
                if not found:
                    return "UNKNOWN", "NO_OBJECT"
                if confidence < min_confidence:
                    return "UNKNOWN", "LOW_CONFIDENCE"
                if abs(angle_deg) > max_abs_angle_deg:
                    return "NG", "ANGLE_OUT_OF_TOLERANCE"
                return "OK", "PASS"

            assert decide_status(found=False, confidence=0, angle_deg=0)[0] == "UNKNOWN"
            assert decide_status(found=True, confidence=.9, angle_deg=5)[0] == "NG"
            assert decide_status(found=True, confidence=.9, angle_deg=1)[0] == "OK"
            """),
            md("""
            ### Bài tập 2

            Nâng cấp decision để xử lý `multiple_objects`, tâm nằm ngoài ROI và kích thước ngoài tolerance.
            Lập decision table trước khi code. Mỗi nhánh phải có reason code ổn định để PLC/log sử dụng.
            """),
            md("""
            ## 3. List, tuple, set và dictionary

            - `tuple`: dữ liệu nhỏ, thứ tự cố định như center/box.
            - `list`: danh sách detection có thứ tự.
            - `set`: class hoặc ID duy nhất, membership nhanh.
            - `dict`: record/result/config ánh xạ key → value.

            Dict mutable: nếu cần giữ input nguyên vẹn, tạo record output mới thay vì thêm field vào input.
            Dùng `record.get("key")` chỉ khi key thực sự optional; key bắt buộc nên truy cập trực tiếp để
            lỗi schema lộ ra sớm.
            """),
            code("""
            detections = [
                {"class": "label", "confidence": 0.91, "box": [100, 120, 300, 240]},
                {"class": "scratch", "confidence": 0.42, "box": [400, 150, 450, 220]},
                {"class": "scratch", "confidence": 0.81, "box": [50, 50, 80, 90]},
            ]

            accepted = [d for d in detections if d["confidence"] >= 0.7]
            classes = {d["class"] for d in accepted}
            best = max(accepted, key=lambda d: d["confidence"])

            assert len(accepted) == 2
            assert classes == {"label", "scratch"}
            assert best["confidence"] == 0.91
            """),
            md("""
            ### Bài tập 3

            1. Gom detection theo class thành `dict[str, list[dict]]`.
            2. Tìm detection tốt nhất của từng class.
            3. Đếm số lỗi theo class, nhưng không đếm class `label` là defect.
            4. Tìm object gần tâm ảnh `(640, 360)` nhất.
            5. Không được thay đổi list/dict input; viết assertion chứng minh điều đó.
            """),
            code("""
            # TODO — Bài tập 3
            from collections import defaultdict

            grouped = defaultdict(list)
            # for detection in detections:
            #     ...
            """),
            md("""
            ## 4. Vòng lặp và tư duy batch

            Dùng `for` khi duyệt detection/ảnh; `enumerate` khi cần index; `zip` khi ghép hai sequence.
            `continue` bỏ item lỗi theo policy; `break` dừng khi đã tìm đủ. Không dùng `while True` nếu
            thiếu điều kiện dừng rõ ràng. Batch processor luôn cần bộ đếm processed/failed và không được
            im lặng bỏ qua lỗi.
            """),
            code("""
            records = [
                {"id": "A", "confidence": 0.9},
                {"id": "B"},  # record lỗi schema
                {"id": "C", "confidence": 0.8},
            ]
            valid, errors = [], []
            for index, record in enumerate(records):
                if "confidence" not in record:
                    errors.append({"index": index, "id": record.get("id"), "reason": "MISSING_CONFIDENCE"})
                    continue
                valid.append(record)

            assert len(valid) == 2 and len(errors) == 1
            """),
            md("""
            ## 5. Function, type hint và validation

            Function nên nhận đủ input qua parameter và trả kết quả, thay vì đọc global variable. Type hint
            hỗ trợ IDE và người đọc nhưng không tự validate runtime. Docstring cần ghi box convention,
            đơn vị, miền dữ liệu, output và exception. Không dùng mutable default như `items=[]`.
            """),
            code("""
            from math import hypot

            def distance_px(a: tuple[float, float], b: tuple[float, float]) -> float:
                \"\"\"Return Euclidean distance in pixels between two finite 2-D points.\"\"\"
                if len(a) != 2 or len(b) != 2:
                    raise ValueError("points must contain x and y")
                return hypot(b[0] - a[0], b[1] - a[1])

            assert distance_px((0, 0), (3, 4)) == 5
            """),
            md("""
            ### Bài tập 4

            Viết và test: `validate_box`, `box_area`, `box_center`, `is_center_inside_roi`,
            `pixel_offset_to_mm`. Test box rỗng, tọa độ âm, điểm đúng trên biên ROI, scale bằng 0 và
            input sai chiều dài. Chọn convention biên rồi ghi rõ trong docstring.
            """),
            md("""
            ## 6. String, Path, JSON và exception

            Dùng `pathlib.Path` thay nối đường dẫn bằng string. JSON hỗ trợ dict/list/string/number/bool/null,
            không tự serialize Path, Enum hay NumPy scalar. Chỉ bắt exception bạn xử lý được; dùng
            `raise ... from exc` để giữ nguyên nhân. Không viết `except Exception: pass`.
            """),
            code("""
            import json
            from pathlib import Path
            from tempfile import TemporaryDirectory

            result = {"cycle_id": "C0001", "status": "OK", "center_px": [200.0, 180.0]}
            with TemporaryDirectory() as temporary_dir:
                output = Path(temporary_dir) / "result.json"
                output.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
                loaded = json.loads(output.read_text(encoding="utf-8"))
                assert loaded == result
            """),
            md("""
            ### Bài tập 5

            1. Tạo tên ảnh `cycle_id_status_timestamp.png` nhưng không chứa ký tự cấm trên Windows.
            2. Lưu kết quả vào thư mục `OK/NG/UNKNOWN`; tự tạo thư mục nếu thiếu.
            3. Viết `load_detections(path)` và phân biệt file không tồn tại, JSON sai, schema sai.
            4. Process nhiều JSON: record lỗi được ghi vào error list, batch vẫn tiếp tục.
            """),
            md("""
            ## 7. Bài tổng hợp — Mini Detection Result Processor

            Viết pipeline nhận list detection và recipe:

            1. Validate schema và box.
            2. Lọc confidence.
            3. Tính center/area cho từng detection hợp lệ.
            4. `UNKNOWN` nếu không đủ tin cậy; `NG` nếu có defect; còn lại `OK`.
            5. Trả dict mới gồm status, reason, measurements, accepted detections và errors.
            6. Lưu JSON; input không bị mutate.

            **Acceptance:** ít nhất 15 assertion cho empty input, missing key, invalid confidence/box,
            low confidence, one label, one defect, multiple objects và đường dẫn lỗi.
            """),
            code("""
            def process_detections(detections: list[dict], recipe: dict) -> dict:
                \"\"\"TODO: implement the review mini-project without mutating inputs.\"\"\"
                raise NotImplementedError

            # TODO: Tạo test cases trước, sau đó mới triển khai.
            """),
            md("""
            ## Checklist hoàn thành

            - [ ] Tự viết lại center, area và decision từ file trắng.
            - [ ] Phân biệt list/tuple/set/dict và mutable/immutable.
            - [ ] Dùng được loop, comprehension nhưng không nhồi logic khó đọc.
            - [ ] Function có type hint, validation và docstring.
            - [ ] Đọc/ghi JSON bằng Path và xử lý lỗi có nguyên nhân.
            - [ ] Mini-project đạt acceptance và không mutate input.

            Nếu chưa đạt 5/6 mục, ôn lại cell tương ứng. Nếu đạt, chuyển sang diagnostic đầu vào.
            """),
        ],
        "metadata": {
            "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
            "language_info": {"name": "python", "version": "3.10"},
        },
        "nbformat": 4,
        "nbformat_minor": 5,
    }


def write_notebook(path: Path, payload: dict) -> None:
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    write_notebook(OUT / "00_basic_review.ipynb", basic_review_notebook())
    write_notebook(OUT / "00_diagnostic.ipynb", diagnostic_notebook())
    for index, spec in enumerate(WEEKS, start=1):
        write_notebook(OUT / f"{index:02d}_{spec['slug']}.ipynb", notebook_for(index, spec))
    print(f"Generated {len(WEEKS) + 2} notebooks in {OUT}")


if __name__ == "__main__":
    main()
