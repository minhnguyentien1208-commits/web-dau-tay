# Hướng Dẫn Tự Cập Nhật, Sửa Đổi & Thêm Bộ Đề Trắc Nghiệm

Hệ thống đã được cấu hình sẵn quy trình đồng bộ tự động bằng Python (`scripts/sync_data.py`). Sau này khi bạn muốn **thêm tài liệu mới, thêm câu hỏi, sửa đáp án hoặc thêm môn học mới**, bạn chỉ cần thao tác trên các tệp nguồn rồi chạy lại bộ cập nhật — không cần sửa mã nguồn giao diện web.

---

## 1. Cấu trúc thư mục liên quan

- `TTHCM/` — Thư mục chứa toàn bộ tài liệu gốc và ngân hàng câu hỏi môn **Tư tưởng Hồ Chí Minh** (`.docx`, `.pdf`, `.ppt`, `.txt`, `.json`).
  - Có sẵn tệp mẫu `TTHCM/cau_hoi_bo_sung.txt` để bạn tự gõ thêm câu hỏi hoặc sửa/ghi đè câu hỏi cũ.
- `data/` — Dữ liệu đầu ra mà trang web đọc trực tiếp:
  - `data/subjects.json`: danh mục môn học và tổng số câu.
  - `data/tthcm_seed.json`: 50 câu hỏi gốc có giải thích chi tiết (được giữ ổn định ID `TTHCM-001` → `TTHCM-050`).
  - `data/tthcm.json`: tệp tổng hợp toàn bộ câu hỏi + tài liệu học theo 6 chương (được sinh tự động mỗi khi cập nhật).
- `scripts/` — Bộ công cụ đồng bộ:
  - `scripts/sources_config.json`: cấu hình môn học, danh sách 6 chương và từ khóa phân loại chương.
  - `scripts/sync_data.py`: chương trình đọc, lọc trùng, phân loại chương và xuất JSON.
  - `scripts/import_report.txt`: báo cáo chi tiết sau mỗi lần chạy (số câu đọc được từ từng tệp, số câu trùng bị lọc, số câu lỗi bị bỏ qua, phân bổ theo chương).
- `cap_nhat_bo_de.bat` — Tệp chạy nhanh bằng cách nhấp đúp chuột trên Windows.

---

## 2. Cách thêm tệp câu hỏi mới (`.docx`, `.pdf`, `.txt`, `.json`)

1. **Chép tệp mới vào thư mục `TTHCM/`** (ví dụ: `de_thi_giua_ky.docx`, `on_tap_chuong_3.pdf`, `bo_de_moi.txt`...).
   - **Nếu là `.docx` hoặc `.pdf`**:
     - Đáp án đúng cần được đánh dấu nhất quán bằng **tô nền màu (highlight)**, **chữ màu (ví dụ màu đỏ)**, **in đậm duy nhất 1 phương án**, hoặc có dòng `Đáp án: A/B/C/D`.
     - Mỗi câu cần đủ 4 phương án `A`, `B`, `C`, `D`. *(Lưu ý: PDF dạng ảnh scan không có lớp văn bản sẽ tự động được bỏ qua khỏi phần trích câu hỏi và giữ làm tài liệu tham khảo).*
   - **Nếu là `.txt`**: viết theo mẫu ở Mục 3 bên dưới.
   - **Nếu là `.json`**: viết theo định dạng chuẩn ở Mục 3 bên dưới.
2. **Nhấp đúp chuột vào `cap_nhat_bo_de.bat`** ở thư mục gốc `c:\timi\web tt\` (hoặc chạy lệnh):
   ```powershell
   & 'C:\Users\Admin\AppData\Local\Programs\Python\Python313\python.exe' scripts\sync_data.py
   ```
3. **Kiểm tra `scripts/import_report.txt`** xem tệp mới đã được nạp bao nhiêu câu.
4. **Mở trình duyệt và nhấn `F5`** để tải lại dữ liệu mới nhất.

---

## 3. Cách tự thêm hoặc sửa/ghi đè câu hỏi thủ công

### Cách A — Dùng tệp văn bản đơn giản `TTHCM/cau_hoi_bo_sung.txt` (khuyên dùng)
Mở `TTHCM/cau_hoi_bo_sung.txt` bằng Notepad/VS Code và thêm các câu theo đúng mẫu sau:

```text
Chương: 2
Câu 1. Nguyễn Tất Thành ra đi tìm đường cứu nước vào ngày tháng năm nào?
A. Ngày 5/6/1911
B. Ngày 2/9/1945
C. Ngày 3/2/1930
D. Ngày 19/5/1890
Đáp án: A
Giải thích: Ngày 5/6/1911, từ bến cảng Nhà Rồng, Người lên tàu Latouche-Tréville ra đi tìm đường cứu nước.
```

> **Mẹo sửa nhanh câu bị sai từ nguồn khác:**  
> Các câu trong tệp `.txt` hoặc `.json` đặt trong `TTHCM/` có **độ ưu tiên cao nhất**. Nếu bạn chép nguyên văn câu hỏi từ một tệp `.docx`/`.pdf` vào `TTHCM/cau_hoi_bo_sung.txt` kèm đáp án hoặc phần giải thích bạn muốn sửa, khi chạy `cap_nhat_bo_de.bat`, hệ thống sẽ **tự động ghi đè** bản cũ mà không tạo câu trùng lặp.

### Cách B — Dùng tệp `.json` (khi muốn chỉnh sửa hàng loạt)
Đặt một tệp `.json` bất kỳ vào `TTHCM/` (ví dụ `TTHCM/bo_sung.json`) với cấu trúc:

```json
{
  "questions": [
    {
      "question": "Nội dung câu hỏi...",
      "options": {
        "A": "Phương án A",
        "B": "Phương án B",
        "C": "Phương án C",
        "D": "Phương án D"
      },
      "answer": "B",
      "explanation": "Giải thích đáp án đúng...",
      "topic": "Chương 3: Tư tưởng Hồ Chí Minh về độc lập dân tộc và chủ nghĩa xã hội"
    }
  ]
}
```

### Cách C — Sửa 50 câu gốc ban đầu
50 câu gốc nằm ở `data/tthcm_seed.json`. Bạn có thể sửa trực tiếp nội dung/giải thích trong tệp đó rồi chạy `cap_nhat_bo_de.bat`.

---

## 4. Cách thêm hoặc sửa Tài liệu học / Slide bài giảng

- Các slide `.ppt` trong `TTHCM/` được khai báo ở trường `"pptFiles"` của từng chương trong `scripts/sources_config.json`.
- Các tệp PDF tóm tắt, đề cương, giáo trình được khai báo trong `"studyFileHints"` của `scripts/sources_config.json` (để bộ lọc không nhận nhầm là tệp trắc nghiệm).
- Khi bạn thêm tệp tài liệu học mới (ví dụ `tom_tat_moi.pdf`) vào `TTHCM/`, hãy thêm tên tệp đó vào `"studyFileHints"` trong `scripts/sources_config.json` rồi chạy `cap_nhat_bo_de.bat`.

---

## 5. Cách thêm một môn học mới hoàn toàn

1. Tạo thư mục mới cho môn học (ví dụ `PLDC/`) và chép các tệp `.docx` / `.pdf` / `.txt` / `.ppt` vào đó.
2. Mở `scripts/sources_config.json`, sao chép khối cấu hình của `TTHCM` trong mảng `"subjects"` và đổi lại `"code"`, `"name"`, `"description"`, `"dataFile"` (ví dụ `data/pldc.json`), `"sourceDir"` (ví dụ `PLDC`), và danh sách `"chapters"`.
3. Chạy `cap_nhat_bo_de.bat`. Script sẽ tự tạo tệp JSON dữ liệu và tự động cập nhật `data/subjects.json` để môn học mới xuất hiện ngay trên Trang chủ.

---

## 6. Tự động tạo giải thích đáp án đúng bằng AI

- Toàn bộ giải thích được AI tạo ra sẽ được lưu lâu dài trong `data/ai_explanations_cache.json` (khớp theo nội dung câu hỏi), nên khi bạn chạy lại `cap_nhat_bo_de.bat` thì các giải thích cũ **không bị mất** và các câu do bạn tự viết trong `cau_hoi_bo_sung.txt` / `.json` luôn được ưu tiên cao hơn.
- Khi sau này bạn thêm tệp đề mới chưa có giải thích, `cap_nhat_bo_de.bat` sẽ tự gọi `scripts/enrich_explanations.py` để tạo giải thích bằng AI cho riêng các câu còn thiếu.
- Để bật tính năng tự động sinh giải thích cho **câu hỏi mới thêm sau này**, hãy sao chép tệp `.env.example` thành `.env` ở thư mục gốc và điền 1 trong 3 cấu hình:
  1. `GEMINI_API_KEY=...` (Google Gemini — mặc định `gemini-2.5-flash`)
  2. `OPENAI_API_KEY=...` (hoặc endpoint tương thích OpenAI qua `OPENAI_BASE_URL`)
  3. `OLLAMA_MODEL=...` (chạy mô hình AI cục bộ bằng Ollama, không cần Internet/API key)
- Hoặc bạn có thể chạy riêng lệnh:
  ```powershell
  & 'C:\Users\Admin\AppData\Local\Programs\Python\Python313\python.exe' scripts\enrich_explanations.py
  ```
