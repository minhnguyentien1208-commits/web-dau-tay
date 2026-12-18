# Hướng Dẫn Đưa Web Lên GitHub Pages & Đổi Tên Miền Riêng

Dự án đã được chuẩn bị sẵn:
- Toàn bộ đường dẫn tài nguyên đều dùng dạng tương đối (`./data/...`, `./css/...`, `./js/...`) nên chạy mượt ngay dưới tên miền `https://<tên-tài-khoản>.github.io/<tên-repo>/` hoặc tên miền riêng.
- Đã có sẵn tệp `.nojekyll` (giúp GitHub Pages phục vụ nguyên vẹn các tệp JSON và tên tệp tiếng Việt trong `TTHCM/`).
- Đã có sẵn tệp `.gitignore` (tự động loại trừ `.env`, `__pycache__/`, tệp tạm Office `~$*` để không làm lộ API key AI).
- Tổng dung lượng toàn thư mục khoảng ~86 MB và tệp lớn nhất ~19,4 MB (nhỏ hơn giới hạn 25 MB upload web và 100 MB push Git của GitHub).

---

## Bước 1: Tạo Repository trên GitHub
1. Đăng nhập [github.com](https://github.com) → bấm dấu **`+`** góc trên phải → chọn **New repository**.
2. Điền tên repository (tên này cũng là phần đuôi của địa chỉ web, ví dụ: `on-thi-trac-nghiem`).
3. Chọn **Public** *(gói miễn phí của GitHub Pages yêu cầu repository công khai)*.
4. Không cần tích `Add a README file` → bấm **Create repository**.

---

## Bước 2: Đưa toàn bộ thư mục `c:\timi\web tt` lên GitHub

*(Hiện máy bạn chưa cài sẵn Git CLI, bạn có thể chọn **Cách A** cho nhanh gọn hoặc **Cách B** nếu muốn dùng dòng lệnh.)*

### Cách A: Dùng GitHub Desktop (khuyên dùng — dễ nhất, không cần nhớ lệnh)
1. Tải và cài đặt **GitHub Desktop**: https://desktop.github.com/ rồi đăng nhập tài khoản GitHub của bạn.
2. Vào **File** → **Add local repository...** → chọn thư mục `c:\timi\web tt`.
3. Nếu hiện thông báo *"This directory does not appear to be a Git repository"*, bấm **create a repository** → giữ nguyên tên → bấm **Create repository**.
4. Góc dưới trái nhập mô tả commit (ví dụ `Initial upload`) → bấm **Commit to main**.
5. Bấm **Publish repository** ở thanh trên cùng → bỏ tích **Keep this code private** (để Public) → bấm **Publish repository**.

*(Nếu không muốn cài phần mềm nào, bạn cũng có thể kéo-thả trực tiếp các tệp/thư mục trên giao diện web GitHub qua nút **uploading an existing file**, nhưng nhớ **tuyệt đối KHÔNG chọn tệp `.env`** nếu bạn có tạo tệp này.)*

### Cách B: Dùng Git CLI (PowerShell)
1. Cài Git cho Windows tại: https://git-scm.com/downloads (cài xong mở lại PowerShell mới).
2. Chạy lần lượt trong `c:\timi\web tt` (thay `<username>` và `<repo>` theo tài khoản của bạn):
   ```powershell
   cd "c:\timi\web tt"
   git init
   git add .
   git commit -m "Khoi tao web on thi trac nghiem"
   git branch -M main
   git remote add origin https://github.com/<username>/<repo>.git
   git push -u origin main
   ```

---

## Bước 3: Bật GitHub Pages để nhận địa chỉ web miễn phí
1. Mở repository vừa đẩy lên trên GitHub → vào tab **Settings**.
2. Ở menu bên trái, chọn **Pages**.
3. Tại mục **Build and deployment**:
   - **Source**: chọn `Deploy from a branch`.
   - **Branch**: chọn `main` và thư mục `/ (root)` → bấm **Save**.
4. Chờ khoảng 1–2 phút rồi tải lại trang **Settings → Pages**. Bạn sẽ thấy dòng:
   > *Your site is live at `https://<username>.github.io/<repo>/`*

---

## Bước 4: Đổi sang tên miền riêng của bạn (tùy chọn)
Nếu bạn đã mua một tên miền riêng (ví dụ `onthi.tenban.vn` hoặc `tenban.vn`):

1. Trong **Settings → Pages → Custom domain**, nhập tên miền của bạn (ví dụ `onthi.tenban.vn`) → bấm **Save** (GitHub sẽ tự tạo tệp `CNAME` trong repo).
2. Vào trang quản trị DNS nơi bạn mua tên miền và thêm bản ghi tương ứng:
   - **Trường hợp 1 — Dùng tên miền phụ (`onthi.tenban.vn`, `www.tenban.vn`)**:
     - Thêm 1 bản ghi **`CNAME`**:
       - Host / Name: `onthi` (hoặc `www`)
       - Value / Target: `<username>.github.io`
   - **Trường hợp 2 — Dùng tên miền gốc (`tenban.vn`)**:
     - Thêm 4 bản ghi **`A`** trỏ `@` tới 4 IP chính thức của GitHub Pages:
       - `185.199.108.153`
       - `185.199.109.153`
       - `185.199.110.153`
       - `185.199.111.153`
3. Chờ vài phút DNS cập nhật, quay lại **Settings → Pages** tích chọn **Enforce HTTPS** để web tự có chứng chỉ bảo mật `https://`.

> **Mẹo chọn tên repo đẹp khi dùng `.github.io`**:  
> Nếu bạn đặt tên repository đúng bằng `<username>.github.io`, địa chỉ web mặc định sẽ gọn thành `https://<username>.github.io/` (không có phần đuôi `/<repo>`).

---

## Bước 5: Cập nhật bộ đề sau này
Mỗi khi bạn thêm/sửa câu hỏi trong `TTHCM/`:
1. Nhấp đúp chạy `cap_nhat_bo_de.bat` trên máy để cập nhật `data/*.json`.
2. Mở GitHub Desktop → bấm **Commit to main** → **Push origin** (hoặc chạy `git add .`, `git commit -m "Cap nhat bo de"`, `git push`).
3. Sau khoảng 1 phút, trang GitHub Pages sẽ tự động cập nhật dữ liệu mới.
