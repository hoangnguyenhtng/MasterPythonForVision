# Module 00 — Môi trường tái lập

## Mục tiêu

Một kết quả Vision chỉ đáng tin khi người khác có thể tái lập code, dependency, dữ liệu đầu vào và tham số chạy.

## Những lớp trạng thái cần kiểm soát

1. **Code:** commit hash và working tree.
2. **Runtime:** phiên bản Python, OS, CPU/GPU, driver.
3. **Dependency:** khóa phiên bản trực tiếp và gián tiếp khi phát hành.
4. **Data:** version/hash của manifest và cách split.
5. **Randomness:** seed của Python, NumPy và framework DL.
6. **Configuration:** model path, image size, threshold, batch size.

Virtual environment cô lập package nhưng không tự bảo đảm tái lập tuyệt đối. `requirements.txt` thuận tiện để học; production nên sinh lockfile và lưu metadata môi trường cùng artifact.

## Cấu trúc project đề xuất

```text
src/package/       code có thể import
tests/             unit/integration tests
configs/           tham số không bí mật
scripts/           entry points mỏng
data/              không commit dữ liệu lớn
artifacts/         model/report, thường được ignore
```

Không đặt logic quan trọng trong notebook. Notebook phù hợp khám phá; logic ổn định cần chuyển thành hàm trong package và có test.

## Seed không phải determinism tuyệt đối

Seed giúp tái lập chuỗi ngẫu nhiên, nhưng thuật toán song song/GPU có thể không deterministic. Báo cáo phải phân biệt “seeded” và “bitwise deterministic”. Với benchmark, tắt hoặc tách riêng thời gian tải model, warm-up và I/O.

## Checklist debug môi trường

- In `sys.version`, `platform.platform()`, phiên bản NumPy/OpenCV.
- Xác nhận interpreter của terminal và IDE giống nhau.
- Dùng `python -m pip`, tránh gọi nhầm executable `pip`.
- Không commit secret, dataset hoặc model lớn vào Git.
- Lưu command chạy chính xác trong README/report.

