# Web Crawler cho ThuvienPhapLuat.vn

Bộ công cụ crawl dữ liệu từ trang web thuvienphapluat.vn để thu thập danh sách chủ đề và câu hỏi pháp luật.

## Tính năng

- **Crawl danh sách chủ đề**: Thu thập tất cả chủ đề hỏi đáp pháp luật
- **Crawl câu hỏi**: Thu thập câu hỏi, URL và keyword từ từng chủ đề
- **Lưu trữ liên tục**: Tự động lưu dữ liệu sau mỗi trang để tránh mất dữ liệu
- **Xuất nhiều định dạng**: JSON, Excel, CSV
- **Resume từ điểm dừng**: Có thể tiếp tục từ dữ liệu đã crawl trước đó

## Cài đặt

### 1. Clone hoặc tải project

```bash
git clone <repository-url>
cd crawl_TVPL
```

### 2. Tạo virtual environment

```bash
python -m venv .venv
```

### 3. Kích hoạt virtual environment

**Windows:**
```bash
.venv\Scripts\activate
```

**macOS/Linux:**
```bash
source .venv/bin/activate
```

### 4. Cài đặt dependencies


**cài đặt từ file requirements.txt:**
```bash
pip install -r requirements.txt
```



## Sử dụng

### Bước 1: Crawl danh sách chủ đề

```bash
python Topic_TVPL.py
```

**Output files:**
- `Topic.xlsx` 
- `Topic.json`


### Bước 2: Crawl câu hỏi

```bash
python Question_TVPL.py
```

**Input:** `topic.json` (từ bước 1)

**Output files:**
- `Cauhoi.json`
- `Cauhoi.xlsx`

## Cấu trúc dữ liệu

### Danh sách chủ đề (chude_list.json)

```json
[
  {
    "title": "Hỏi đáp về Tiền tệ - Ngân hàng",
    "link": "https://thuvienphapluat.vn/hoi-dap-phap-luat/tien-te-ngan-hang",
    "slug": "tien-te-ngan-hang"
  }
]
```

### Câu hỏi (Cauhoi.json)

```json
[
  {
    "topic": "Hỏi đáp về Lao động - Tiền lương",
    "question": "Tôi có được hưởng trợ cấp thai sản không?",
    "url": "https://thuvienphapluat.vn/hoi-dap/...",
    "keyword": "thai sản",
    "page": 1
  }
]
```

## Tính năng nâng cao

### Lưu trữ liên tục

Script tự động lưu dữ liệu sau mỗi trang để đảm bảo:
- Không mất dữ liệu khi gặp lỗi
- Có thể dừng và tiếp tục crawl
- Theo dõi tiến độ real-time

### Resume crawling

Nếu script bị dừng giữa chừng:
1. Chạy lại script
2. Dữ liệu cũ sẽ được tự động tải
3. Tiếp tục crawl từ topic tiếp theo

### Error handling

- Tự động retry khi gặp lỗi network
- Skip các element không tìm thấy
- Tự động đóng browser khi hoàn thành

## Troubleshooting

### Lỗi ChromeDriver

```bash
# Cài đặt webdriver-manager
pip install webdriver-manager

# Hoặc tải ChromeDriver thủ công từ:
# https://chromedriver.chromium.org/
```

### Lỗi timeout

- Kiểm tra kết nối internet
- Tăng timeout trong code nếu cần
- Thử crawl vào thời điểm khác

### Lỗi file không tồn tại

Đảm bảo chạy theo đúng thứ tự:
1. `Topic_TVPL.py` trước
2. Đảm bảo tên file là `topic.json`
3. `Question_TVPL.py` sau

### Memory issues

Nếu crawl quá nhiều dữ liệu:
- Giảm số topic crawl mỗi lần
- Tăng RAM cho máy
- Sử dụng chế độ headless

## Cấu hình Chrome Options

Script sử dụng các option sau để tránh bị phát hiện:

```python
--no-sandbox
--disable-dev-shm-usage  
--disable-gpu
--disable-blink-features=AutomationControlled
```

## Thống kê

Sau khi crawl xong, script sẽ hiển thị:
- Tổng số topics đã crawl
- Tổng số câu hỏi thu thập được
- Phân bố câu hỏi theo từng topic
- Danh sách files đã tạo

## Lưu ý

- Tuân thủ robots.txt của website
- Không crawl quá nhanh để tránh bị block
- Chỉ sử dụng dữ liệu cho mục đích học tập/nghiên cứu
- Tôn trọng bản quyền và quy định của website

## License

MIT License - Sử dụng tự do cho mục đích học tập và nghiên cứu.