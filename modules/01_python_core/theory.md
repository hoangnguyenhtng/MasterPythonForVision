# Module 01 — Python cho pipeline Vision

## Data model và ownership

Biến Python giữ reference tới object. Gán `b = a` không copy dữ liệu. Với list lồng nhau và NumPy array, shallow copy vẫn chia sẻ phần tử/buffer. API cần nói rõ hàm có mutate input hay trả output mới.

Mutable default argument được tạo một lần khi định nghĩa hàm. Dùng `None` rồi khởi tạo bên trong. `dataclass(frozen=True)` hữu ích cho record/config cần bất biến; field collection dùng `default_factory`.

## Iterator, generator và batch

Iterator cho phép stream hàng triệu path mà không giữ toàn bộ record trong RAM. Generator lười thực thi: exception có thể chỉ xuất hiện lúc iteration. Một generator thường chỉ dùng được một lần.

Batching chuẩn phải định nghĩa hành vi batch cuối (`drop_last`) và không được vô tình giữ reference tới buffer sẽ được tái sử dụng.

## Context manager

Context manager quản lý tài nguyên theo cặp acquire/release: file, video capture, timer, temporary directory. `finally` là nền tảng; `__exit__` không nên nuốt exception trừ khi đó là contract rõ ràng.

## Exceptions có ngữ nghĩa

Phân biệt lỗi dữ liệu (`InvalidAnnotationError`), lỗi cấu hình và lỗi hệ thống. Khi wrap exception, dùng `raise NewError(...) from exc` để giữ chuỗi nguyên nhân. Không bắt `Exception` rồi im lặng bỏ qua ảnh lỗi; hãy đếm, log và áp dụng error policy rõ ràng.

## Typing hữu ích cho Vision

Python type hint không mô tả đầy đủ shape/dtype của ndarray, vì vậy kết hợp type alias với docstring và runtime validation ở boundary. Dùng `Protocol` cho backend model có chung `predict(batch)` thay vì phụ thuộc class cụ thể.

