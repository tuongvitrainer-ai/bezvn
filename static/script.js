// static/script.js

// Hàm trợ giúp để tạo và kích hoạt tải file CSV
function downloadCSV(csvContent, fileName) {
    // Tạo một Blob (Binary Large Object)
    const blob = new Blob([csvContent], { type: 'text/csv;charset=utf-8-sig;' });
    
    // Tạo một URL tạm thời cho Blob
    const url = URL.createObjectURL(blob);
    
    // Tạo một thẻ <a> ẩn
    const link = document.createElement('a');
    link.setAttribute('href', url);
    link.setAttribute('download', fileName);
    
    // Thêm thẻ <a> vào trang, click và xóa đi
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
}

// Lắng nghe sự kiện khi tài liệu đã tải xong
document.addEventListener('DOMContentLoaded', () => {
    const submitBtn = document.getElementById('submit-btn');
    const loadingSpinner = document.getElementById('loading');
    const errorMsg = document.getElementById('error-message');
    const btnText = submitBtn.querySelector('.text');

    submitBtn.addEventListener('click', async () => {
        // Lấy dữ liệu từ form
        const apiKey = document.getElementById('api-key').value;
        const channels = document.getElementById('channel-list').value;
        
        // Ẩn thông báo lỗi cũ
        errorMsg.style.display = 'none';

        // Kiểm tra đầu vào
        if (!apiKey || !channels) {
            errorMsg.textContent = 'Vui lòng nhập cả API Key và danh sách kênh.';
            errorMsg.style.display = 'block';
            return;
        }
        
        // Hiển thị loading và vô hiệu hóa nút
        loadingSpinner.style.display = 'block';
        btnText.textContent = 'Đang xử lý...';
        submitBtn.disabled = true;

        try {
            // Gửi dữ liệu đến máy chủ Backend (app.py)
            const response = await fetch('/analyze', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    apiKey: apiKey,
                    channels: channels,
                }),
            });

            const data = await response.json();

            if (!response.ok) {
                // Nếu có lỗi do máy chủ trả về (lỗi 400, 500)
                throw new Error(data.error || 'Lỗi không xác định');
            }

            // Tải file 1: Kênh
            downloadCSV(data.channelCsv, 'ket_qua_phan_tich_kenh_v3.csv');
            
            // Tải file 2: Video (nếu có)
            if (data.videoCsv) {
                downloadCSV(data.videoCsv, 'ket_qua_top_15_videos_v3.csv');
            }

        } catch (err) {
            // Hiển thị lỗi
            errorMsg.textContent = err.message;
            errorMsg.style.display = 'block';
        } finally {
            // Khôi phục lại nút bấm
            loadingSpinner.style.display = 'none';
            btnText.textContent = 'Phân Tích & Tải Kết Quả';
            submitBtn.disabled = false;
        }
    });
});