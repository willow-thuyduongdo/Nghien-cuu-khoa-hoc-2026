"""Khởi tạo Google Earth Engine từ biến môi trường trong .env.

Chạy kiểm tra:  python src/gee_init.py
Đăng nhập OAuth lần đầu:  python src/gee_init.py --login
Không in giá trị bí mật ra màn hình.
"""
import os
import sys

import ee
from dotenv import load_dotenv


def init_ee():
    load_dotenv()
    project = os.getenv("GEE_PROJECT_ID")
    if not project:
        sys.exit("Thiếu GEE_PROJECT_ID trong .env")

    sa = os.getenv("GEE_SERVICE_ACCOUNT")
    key = os.getenv("GEE_KEY_FILE")
    if sa and key:
        creds = ee.ServiceAccountCredentials(sa, key)
        ee.Initialize(creds, project=project)
        return "service account"

    if "--login" in sys.argv:
        ee.Authenticate()
    ee.Initialize(project=project)
    return "OAuth"


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    mode = init_ee()
    n = ee.ImageCollection("LANDSAT/LC08/C02/T1_L2").limit(1).size().getInfo()
    print(f"Kết nối GEE thành công ({mode}), truy vấn thử trả về {n} ảnh.")
