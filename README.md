# Công Cụ Phân Tích Kênh YouTube 📊

Ứng dụng web phân tích chi tiết kênh YouTube và video performance với giao diện đẹp, chuyên nghiệp được xây dựng bằng Flask và YouTube Data API v3.

![YouTube Analyzer](https://img.shields.io/badge/YouTube-API%20v3-red?style=for-the-badge&logo=youtube)
![Flask](https://img.shields.io/badge/Flask-3.0.0-blue?style=for-the-badge&logo=flask)
![Python](https://img.shields.io/badge/Python-3.8+-green?style=for-the-badge&logo=python)

## ✨ Tính Năng

- 📈 **Phân tích kênh YouTube**: Lấy thông tin chi tiết về subscribers, views, số video
- 🎥 **Top 15 video**: Phân tích video có lượt xem cao nhất trong 90 ngày qua
- 📊 **Thống kê 30 ngày**: Views và số video đăng trong 30 ngày gần đây
- 📥 **Export CSV**: Xuất dữ liệu ra file CSV để phân tích thêm
- 🎨 **Giao diện đẹp**: Thiết kế hiện đại với animations và responsive
- ⚡ **Xử lý nhanh**: Tối ưu API calls để xử lý nhiều kênh cùng lúc

## 📋 Yêu Cầu

- Python 3.8 trở lên
- API Key từ Google Cloud Console
- Các thư viện Python (xem file `requirements.txt`)

## 🚀 Cài Đặt

### 1. Clone repository

```bash
git clone <repository-url>
cd bezvn
```

### 2. Cài đặt các thư viện cần thiết

```bash
pip install -r requirements.txt
```

### 3. Lấy YouTube API Key

1. Truy cập [Google Cloud Console](https://console.cloud.google.com/)
2. Tạo project mới hoặc chọn project có sẵn
3. Bật YouTube Data API v3
4. Tạo credentials (API Key)
5. Copy API Key để sử dụng

## 💻 Sử Dụng

### 1. Chạy ứng dụng

```bash
python app.py
```

### 2. Truy cập web

Mở trình duyệt và truy cập: `http://localhost:5000`

### 3. Sử dụng công cụ

1. **Nhập API Key**: Dán API Key từ Google Cloud Console vào ô đầu tiên
2. **Nhập danh sách kênh**: Mỗi kênh một dòng, hỗ trợ:
   - URL kênh: `https://www.youtube.com/@MrBeast`
   - Channel URL: `https://www.youtube.com/channel/UCX6OQ3DkcsbYNE6H8uQQuVA`
   - Channel ID: `UCv_t5tB0j0SQLNso0bl-2MA`
3. **Nhấn nút phân tích**: Chờ xử lý và tải file CSV về máy

## 📁 Cấu Trúc Project

```
bezvn/
├── app.py                 # Flask backend
├── requirements.txt       # Python dependencies
├── README.md             # Tài liệu hướng dẫn
├── templates/
│   └── index.html        # HTML template
└── static/
    ├── style.css         # CSS styles
    └── script.js         # JavaScript logic
```

## 📊 Dữ Liệu Export

### File 1: Thông tin kênh
- Tên kênh
- Link kênh
- Custom URL
- Mô tả kênh
- Số subscribers
- Tổng views
- Tổng số video
- Video đăng trong 30 ngày
- Views trong 30 ngày
- Views per Sub
- Quốc gia
- Ngày tạo kênh
- Tuổi kênh (tháng)

### File 2: Top 15 video
- Thông tin kênh
- Phân loại top video
- Tiêu đề video
- Views
- View per hour
- Ngày đăng
- Tháng đăng
- Tuổi video (ngày)
- Độ dài video (phút)
- Tags
- Link video
- Link thumbnail
- Mô tả video

## 🎨 Giao Diện

- **Responsive Design**: Hoạt động mượt mà trên mọi thiết bị
- **Modern UI**: Thiết kế hiện đại với gradient và animations
- **User-Friendly**: Giao diện thân thiện, dễ sử dụng
- **Visual Feedback**: Loading states và thông báo rõ ràng

## 🔒 Bảo Mật

- API Key được xử lý an toàn trên server
- Không lưu trữ API Key hoặc dữ liệu người dùng
- HTTPS được khuyến nghị khi deploy production

## 🐛 Xử Lý Lỗi

Ứng dụng xử lý các lỗi phổ biến:
- API Key không hợp lệ
- Kênh không tồn tại
- Vượt quá giới hạn API quota
- Lỗi kết nối mạng

## 📝 Lưu Ý

- YouTube API có giới hạn quota (10,000 units/ngày miễn phí)
- Mỗi request phân tích kênh tốn khoảng 100-200 units
- Nên phân tích tối đa 30-50 kênh mỗi ngày để không vượt quota
- Có delay 0.5s giữa các request để tránh rate limit

## 🚀 Deploy Production

### Sử dụng Gunicorn

```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

### Sử dụng Docker (Optional)

```dockerfile
FROM python:3.9-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["gunicorn", "-w", "4", "-b", "0.0.0.0:5000", "app:app"]
```

## 📞 Hỗ Trợ

Nếu gặp vấn đề hoặc có câu hỏi, vui lòng tạo issue trên GitHub.

## 📄 License

MIT License - Tự do sử dụng cho mục đích cá nhân và thương mại.

---

Phát triển với ❤️ bằng Flask & YouTube Data API v3
