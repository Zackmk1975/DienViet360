# Điện Việt 360° — GitHub Pages

Website tĩnh theo dõi **lịch tạm ngừng cấp điện** trên 34 tỉnh thành. Không phải trạng thái lưới điện thực tế. Không cần VPS, XAMPP hoặc backend chạy liên tục.

## 1. Đưa lên GitHub

1. Tạo repository public tên `dienviet360` tại https://github.com/new (không thêm README khi tạo nếu dùng các lệnh dưới).
2. Giải nén ZIP, mở thư mục chứa `site`, `scripts`, `.github`. Giữ cả thư mục ẩn `.github` (chứa workflow).
3. Mở PowerShell tại thư mục này và chạy (cần Git; thay `USERNAME` bằng tài khoản thật):

```powershell
git init -b main
git add .
git commit -m "Deploy Dien Viet 360"
git remote add origin https://github.com/USERNAME/dienviet360.git
git push -u origin main
```

4. Repository > Settings > Pages > Build and deployment > Source > **GitHub Actions**.
5. Sau khi kiểm tra điều khoản, quyền thu thập và công bố lại dữ liệu của nguồn: Settings > Secrets and variables > Actions > Variables > New repository variable, tạo `ENABLE_SOURCE_SYNC` giá trị `true`. Nếu chưa có quyền thì giữ tắt; website vẫn hiển thị bản đồ và giao diện, không tạo lịch giả.
6. Actions > Điện Việt 360 - Đồng bộ và xuất bản > Run workflow > main > Run workflow. Nếu Actions bị tắt, bật theo hướng dẫn GitHub. Chờ workflow hoàn tất và lấy URL ở Settings > Pages hoặc job deploy.

URL thường là `https://USERNAME.github.io/dienviet360/`. Đường dẫn website đều tương đối để hỗ trợ repository con. Không cần tạo token API. GitHub có thể yêu cầu xác thực khi push; nếu muốn upload bằng web, phải đảm bảo file `.github/workflows/pages.yml` thực sự có mặt trong repo (tạo bằng Add file nếu bị bỏ qua).

## 2. Đồng bộ

Workflow chạy lúc phút 17 mỗi giờ (UTC), khi push main và khi chạy thủ công. GitHub có thể trì hoãn lịch chạy, và scheduled workflows của repo public có thể bị tắt sau 60 ngày không hoạt động. Website đọc `site/data/state.json`; nút Làm mới chỉ đọc bản đã xuất bản, không khởi chạy crawler. Trình duyệt đọc lại mỗi 2 phút; đồng hồ theo GMT+7 cập nhật 15 giây. Cache cũ >90 phút được cảnh báo. Lỗi nguồn không xóa bản ghi đã tải; GitHub Actions cache có thể bị thu hồi hoặc hết hạn, khi đó không đảm bảo giữ bản trước đó. Không có lịch hoặc nguồn lỗi không đồng nghĩa có điện. GitHub Pages không xác nhận có điện trở lại. 

Nguồn Báo Lâm Đồng được đọc tuần tự, kiểm tra robots.txt, không vượt chặn truy cập, tối thiểu 1.5 giây giữa yêu cầu và tôn trọng crawl delay được khai báo. `ENABLE_SOURCE_SYNC` mặc định tắt để tránh xuất bản dữ liệu của bên thứ ba khi chưa xác nhận quyền. Nếu cấu trúc HTML đổi hoặc không có bản ghi nhận diện được, báo lỗi/chưa xác minh và giữ cache; không suy ra lịch trống là có điện. Xem thông báo gốc và xác minh với EVN. 

## 3. Chạy thử tại máy

Không cần pip. Tại thư mục project:

```powershell
python -m http.server 8080 --directory site
```

Mở http://localhost:8080. Không mở trực tiếp file index.html bằng file:// vì trình duyệt có thể chặn fetch JSON. Sau khi xác nhận quyền nguồn, có thể chạy thử cập nhật ở máy có mạng:

```powershell
$env:ENABLE_SOURCE_SYNC='true'
python scripts/update.py
```

Kiểm thử `python -m unittest discover -s scripts -v` và `node --check site/app.js` (cần Node cho lệnh thứ hai).

## 4. Nguồn và giới hạn

- Lịch: https://baolamdong.vn/lich-cup-dien; liên kết đối chiếu EVN và LichCupDien.org. Không có API trạng thái điện trực tiếp. Dữ liệu nguồn có thể thiếu, cũ hoặc dùng địa danh trước sáp nhập.
- GeoJSON: https://github.com/truongdinh018/GeoVN; nguồn upstream https://github.com/thanglequoc/vietnamese-provinces-database (MIT). Website tải lớp tỉnh và lớp xã/phường theo tỉnh từ GeoVN GitHub Pages (fallback raw GitHub). Bản đồ nền OpenStreetMap/CARTO, Leaflet CDN. Cần mạng; dữ liệu ranh giới tham khảo, không phải phạm vi cấp điện. GPS chỉ sử dụng tại trình duyệt khi người dùng cho phép.
- Bộ lọc theo giờ, ngày, tỉnh, xã/phường, địa chỉ/trạm; danh sách yêu thích lưu trình duyệt, CSV, chế độ sáng/tối. Ranh giới chỉ thể hiện địa bàn có lịch khớp, không khẳng định toàn bộ địa bàn bị mất điện. Đường/thôn được thể hiện qua mô tả nguồn, không tự dựng tọa độ.
- Đã kiểm thử cú pháp JS, parser và logic giữ cache bằng dữ liệu mô phỏng. Chưa chạy workflow trên GitHub thật, chưa xác minh thu thập trực tiếp trên cả 34 tỉnh, GeoJSON/CORS và bản đồ thực tế. Bản ZIP không chứa lịch giả. 
