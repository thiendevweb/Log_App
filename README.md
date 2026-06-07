# CSV Scope Viewer

Ứng dụng desktop Python cho phép mở file CSV, chọn dữ liệu và vẽ đồ thị trên cửa sổ Scope mô phỏng tính năng **Scope block** trong Simulink (MATLAB). Hỗ trợ vẽ nhiều đồ thị cùng lúc, cursor tracking, và cấu hình scope linh hoạt.

---

## Tính năng

### Main Window
| Tính năng | Mô tả |
|---|---|
| **Mở file CSV** | File picker hỗ trợ `.csv`, `.tsv`, `.txt`. Tự thử nhiều encoding (UTF-8, Latin-1, CP1252) |
| **Auto-detect cột Time** | Tự nhận diện cột thời gian theo tên (`Time`, `Timestamp`, `t`, `Time(s)`, ...) |
| **Validate cột Time** | Kiểm tra giá trị tăng dần + cách đều. Nếu không hợp lệ → hỏi nhập chu kỳ Ts, tạo lại `t[k] = (k-1) × Ts` |
| **Chọn cột trục X** | Combobox cho phép chọn cột làm trục X, hoặc dùng `<Index>` mặc định |
| **Chọn dữ liệu Y** | Checkbox cho từng cột. Cột numeric bật được, cột text bị disable |
| **Select All / Deselect All** | Chọn/bỏ nhanh tất cả cột numeric |
| **Plot on New Scope** | Mỗi lần nhấn mở thêm 1 Scope window độc lập |

### Scope Window (Simulink-style)

#### Giao diện
- Nền đen `#000000` với grid mờ dashed — giống Simulink Scope
- 10 màu trace theo thứ tự Simulink: Vàng → Cyan → Magenta → Xanh lá → Đỏ → Trắng → Xanh dương → Cam → Hồng → DarkTurquoise
- Legend, tick labels, axis labels đầy đủ

#### Toolbar
| Nút | Chức năng |
|---|---|
| **↦ Autoscale** | Fit trục X/Y hiển thị toàn bộ dữ liệu |
| **▧ Grid ON/OFF** | Bật/tắt đường grid |
| **☰ Legend ON/OFF** | Bật/tắt chú thích signal |
| **⚙ Settings** | Mở Scope Parameters dialog |
| **💾 Save PNG** | Xuất đồ thị 150 DPI |

#### Navigation Toolbar (matplotlib)
- Zoom to rectangle, Pan, Home, Forward/Back

#### Cursor Tracking
| Tương tác | Kết quả |
|---|---|
| **Di chuột** | Crosshair (dọc + ngang) + tooltip xanh lá hiện toạ độ tức thời `t=... y=...` |
| **Click** | Marker (chấm tròn viền trắng) trên mỗi signal + coordinate bar dưới đáy scope hiển thị `Time = ... | Signal1 = ... | Signal2 = ...` |

#### Scope Parameters (Settings Dialog)
Mở bằng nút **⚙ Settings** trên toolbar. Gồm 2 tab:

**Tab General:**

| Setting | Mô tả | Mặc định |
|---|---|---|
| Time range | Khoảng hiển thị trục X, hoặc `"auto"` | `auto` |
| Y-min | Giới hạn dưới trục Y | `auto` |
| Y-max | Giới hạn trên trục Y | `auto` |
| Show tick labels | Hiện/ẩn số trên trục | ON |
| Show grid | Hiện/ẩn đường grid | ON |
| Show legend | Hiện/ẩn chú thích | ON |
| Max points | Giới hạn điểm vẽ (downsample) | `5000` |

**Tab Style:**

| Setting | Mô tả | Mặc định |
|---|---|---|
| Line width | Độ dày đường | `1.2` |
| Line style | Solid / Dashed / Dotted / DashDot / Steps / Stems | `Solid` |
| Background color | Màu nền đồ thị (color picker) | `#000000` |
| Grid color | Màu đường grid (color picker) | `#333333` |

- Nút **Apply** áp dụng ngay, **OK** áp dụng + đóng, **Cancel** bỏ qua
- Mở lại Settings sẽ giữ nguyên giá trị lần cấu hình gần nhất

---

## Cài đặt

### Yêu cầu
- Python 3.10+
- pip

### Cài dependencies

```bash
cd csv_scope_viewer
pip install -r requirements.txt
```

Các package cần thiết:
- `matplotlib >= 3.7.0`
- `pandas >= 2.0.0`
- `numpy >= 1.24.0`

> `tkinter` đi kèm Python mặc định, không cần cài thêm.

---

## Sử dụng

### Khởi động

```bash
python main.py
```

### Quy trình sử dụng

1. Nhấn **📂 Open CSV** → chọn file CSV
2. App tự detect cột Time và validate:
   - Nếu Time hợp lệ → dùng luôn, hiển thị Ts
   - Nếu Time không hợp lệ → popup hỏi nhập Ts → tạo lại cột Time theo `(k-1) × Ts`
   - Nếu không có cột Time → dùng Index
3. Chọn cột dữ liệu (checkbox) muốn vẽ
4. Nhấn **📊 Plot on New Scope** → mở Scope window
5. Tương tác trên Scope:
   - Di chuột để xem crosshair + toạ độ
   - Click để hiện giá trị chính xác trên từng signal
   - Dùng **⚙ Settings** để cấu hình scope
   - Dùng toolbar matplotlib để zoom/pan
   - Nhấn **📊 Plot on New Scope** thêm để mở scope khác

### File CSV mẫu

Project kèm file `sample_data.csv` với 51 mẫu, 8 cột:

```
Time, Temperature, Pressure, Voltage, Current, Speed, Flow_Rate, Status
0.000, 25.3, 101.2, 5.01, 0.100, 1200.0, 10.5, 1
0.001, 25.4, 101.3, 5.02, 0.102, 1201.2, 10.6, 1
...
```

Ts = 0.001 s, cột Time hợp lệ.

---

## Cấu trúc project

```
csv_scope_viewer/
├── main.py              # Entry point
├── app.py               # Giao diện chính (Tkinter)
├── scope_window.py      # Scope window + Settings dialog
├── csv_handler.py       # Đọc CSV, validate Time, generate Time
├── requirements.txt     # Dependencies
├── sample_data.csv      # File CSV mẫu
└── README.md            # Tài liệu này
```

### Chi tiết module

| File | Trách nhiệm |
|---|---|
| `main.py` | Khởi tạo Tk root, DPI scaling, căn giữa cửa sổ |
| `app.py` | GUI chính: mở CSV, auto-detect Time, validate Time, chọn cột, gọi Scope |
| `scope_window.py` | `ScopeWindow` — cửa sổ Scope + cursor tracking; `ScopeSettingsDialog` — dialog Parameters |
| `csv_handler.py` | `load_csv()`, `validate_time_column()`, `generate_time_column()`, `get_file_info()` |

---

## License

MIT
