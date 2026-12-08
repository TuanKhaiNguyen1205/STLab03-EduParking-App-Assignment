# STLab03 – Unit Testing & Assertions: EduParking

## 1. Giới thiệu

Dự án kiểm thử đơn vị ứng dụng quản lý bãi giữ xe EduParking thuộc môn Software Testing. Bài thực hành sử dụng Python, pytest và các kỹ thuật thiết kế test case để kiểm thử 12 requirements của ứng dụng.

## 2. Công nghệ sử dụng

- Python
- pytest
- pytest-cov
- pytest-html
- pandas
- openpyxl
- matplotlib
- Google Colab / Jupyter Notebook / Visual Studio Code

## 3. Cài đặt thư viện

`python -m pip install -r requirements.txt`

## 4. Chạy Unit Test

`python -m pytest -v test_functions.py test_parking_lot.py`

## 5. Kiểm tra Coverage

`python -m pytest -q --cov=parking_app --cov-branch --cov-report=term-missing test_functions.py test_parking_lot.py`

## 6. Kết quả kiểm thử

| Chỉ tiêu | V1 | V2 |
|---|---:|---:|
| Executed | 87 | 87 |
| PASS | 76 | 87 |
| FAIL | 11 | 0 |
| BLOCKED | 0 | 0 |
| Pass rate | 87.4% | 100% |
| Requirement coverage | 12/12 | 12/12 |
| Line coverage | 100% | 100% |
| Branch coverage | 100% | 100% |

## 7. Defect phát hiện và khắc phục

- DEF-01: Làm tròn số giờ gửi xe không chính xác.
- DEF-02: Sai điều kiện giới hạn số tiền nợ.
- DEF-03: Số xe tăng khi check-in trùng.
- DEF-04: Doanh thu không bao gồm phụ thu mất vé.

## 8. Mutation Testing

Thực hiện 6 mutant trên phiên bản v2. Kết quả trong notebook: 6/6 mutant bị phát hiện, Mutation Score đạt 100%.

## 9. Test Reports

- reports/v1: Kết quả kiểm thử ứng dụng trước khi sửa lỗi.
- reports/v2: Kết quả kiểm thử hồi quy sau khi sửa lỗi.

Các báo cáo bao gồm Excel, HTML, CSV, XML, dữ liệu coverage, biểu đồ và log thực thi.
