"""
app.py — Giao diện chính của CSV Scope Viewer.
Cho phép mở file CSV, chọn cột dữ liệu, và vẽ trên Scope window.
"""

import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import numpy as np

from csv_handler import (
    load_csv, get_file_info, get_numeric_columns, get_all_columns,
    validate_time_column, generate_time_column,
)
from scope_window import ScopeWindow, TRACE_COLORS


class App:
    """Ứng dụng CSV Scope Viewer — giao diện chính."""

    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("CSV Scope Viewer")
        self.root.geometry("700x550")
        self.root.minsize(500, 400)
        self.root.configure(bg="#2b2b2b")

        # State
        self._df = None          # DataFrame hiện tại
        self._file_info = None   # Thông tin file
        self._check_vars = {}    # {column_name: BooleanVar}
        self._scope_count = 0    # Đếm số scope đã mở

        self._build_ui()

    def _build_ui(self):
        """Xây dựng giao diện chính."""
        # ── Top frame: nút Open CSV ──
        top_frame = tk.Frame(self.root, bg="#3c3c3c", bd=1, relief=tk.RAISED)
        top_frame.pack(side=tk.TOP, fill=tk.X)

        btn_open = tk.Button(
            top_frame, text="📂 Open CSV", command=self._open_csv,
            bg="#4a4a4a", fg="#ffffff", activebackground="#5a5a5a",
            activeforeground="#ffffff", relief=tk.FLAT,
            padx=12, pady=6, font=("Segoe UI", 10, "bold"), cursor="hand2",
        )
        btn_open.pack(side=tk.LEFT, padx=8, pady=6)

        # File info label
        self._file_label = tk.Label(
            top_frame, text="Chưa mở file CSV nào",
            bg="#3c3c3c", fg="#888888", font=("Segoe UI", 10),
        )
        self._file_label.pack(side=tk.LEFT, padx=10, pady=6, fill=tk.X, expand=True)

        # ── X-Axis selection frame ──
        xaxis_frame = tk.LabelFrame(
            self.root, text="Trục X (X-Axis)", bg="#2b2b2b", fg="#cccccc",
            font=("Segoe UI", 10, "bold"), padx=8, pady=4,
        )
        xaxis_frame.pack(side=tk.TOP, fill=tk.X, padx=10, pady=(8, 4))

        tk.Label(
            xaxis_frame, text="Chọn cột trục X:", bg="#2b2b2b", fg="#aaaaaa",
            font=("Segoe UI", 9),
        ).pack(side=tk.LEFT, padx=(0, 6))

        self._xaxis_var = tk.StringVar(value="<Index>")
        self._xaxis_combo = ttk.Combobox(
            xaxis_frame, textvariable=self._xaxis_var, state="readonly", width=30,
        )
        self._xaxis_combo.pack(side=tk.LEFT, padx=4)

        # ── Column selection frame ──
        col_frame = tk.LabelFrame(
            self.root, text="Chọn dữ liệu để vẽ (Y-Axis Signals)",
            bg="#2b2b2b", fg="#cccccc",
            font=("Segoe UI", 10, "bold"), padx=8, pady=4,
        )
        col_frame.pack(side=tk.TOP, fill=tk.BOTH, expand=True, padx=10, pady=4)

        # Canvas + scrollbar cho danh sách cột
        canvas = tk.Canvas(col_frame, bg="#2b2b2b", highlightthickness=0)
        scrollbar = tk.Scrollbar(col_frame, orient=tk.VERTICAL, command=canvas.yview)
        self._columns_frame = tk.Frame(canvas, bg="#2b2b2b")

        self._columns_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all")),
        )
        canvas.create_window((0, 0), window=self._columns_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # Placeholder text
        self._placeholder = tk.Label(
            self._columns_frame,
            text="← Mở file CSV để xem các cột dữ liệu",
            bg="#2b2b2b", fg="#666666", font=("Segoe UI", 11, "italic"),
        )
        self._placeholder.pack(pady=20)

        # ── Bottom frame: Select All/Deselect All + Plot ──
        bottom_frame = tk.Frame(self.root, bg="#2b2b2b")
        bottom_frame.pack(side=tk.BOTTOM, fill=tk.X, padx=10, pady=8)

        btn_frame = tk.Frame(bottom_frame, bg="#2b2b2b")
        btn_frame.pack(side=tk.LEFT, fill=tk.X, expand=True)

        btn_sel_all = tk.Button(
            btn_frame, text="Select All", command=self._select_all,
            bg="#4a4a4a", fg="#ffffff", activebackground="#5a5a5a",
            relief=tk.FLAT, padx=8, pady=4, font=("Segoe UI", 9), cursor="hand2",
        )
        btn_sel_all.pack(side=tk.LEFT, padx=4)

        btn_desel_all = tk.Button(
            btn_frame, text="Deselect All", command=self._deselect_all,
            bg="#4a4a4a", fg="#ffffff", activebackground="#5a5a5a",
            relief=tk.FLAT, padx=8, pady=4, font=("Segoe UI", 9), cursor="hand2",
        )
        btn_desel_all.pack(side=tk.LEFT, padx=4)

        btn_plot = tk.Button(
            bottom_frame, text="📊 Plot on New Scope", command=self._plot_selected,
            bg="#0078d4", fg="#ffffff", activebackground="#106ebe",
            relief=tk.FLAT, padx=16, pady=8, font=("Segoe UI", 11, "bold"),
            cursor="hand2",
        )
        btn_plot.pack(side=tk.RIGHT, padx=4)

    # ─────────────────────────────────────────────
    # Actions
    # ─────────────────────────────────────────────

    def _open_csv(self):
        """Mở hộp thoại chọn file CSV."""
        filepath = filedialog.askopenfilename(
            title="Chọn file CSV",
            filetypes=[
                ("CSV Files", "*.csv"),
                ("TSV Files", "*.tsv"),
                ("Text Files", "*.txt"),
                ("All Files", "*.*"),
            ],
        )
        if not filepath:
            return

        try:
            self._df = load_csv(filepath)
            self._file_info = get_file_info(self._df, filepath)
        except Exception as e:
            messagebox.showerror("Lỗi đọc CSV", f"Không thể đọc file:\n{e}")
            return

        # Cập nhật file info
        info = self._file_info
        self._file_label.config(
            text=f"📄 {info['filename']}  |  {info['rows']} rows  |  {info['columns']} cols",
            fg="#ffffff",
        )

        # Cập nhật X-Axis combobox
        numeric_cols = info["numeric_columns"]
        all_cols = info["all_columns"]
        combo_values = ["<Index>"] + all_cols
        self._xaxis_combo["values"] = combo_values

        # Auto-detect cột thời gian
        time_col = self._detect_time_column(all_cols, numeric_cols)

        if time_col:
            # Validate cột Time — kiểm tra tăng dần + cách đều
            result = validate_time_column(self._df, time_col)

            if result["valid"]:
                # Hợp lệ: dùng luôn, hiển thị Ts
                self._xaxis_var.set(time_col)
                Ts = result["Ts"]
                self._file_label.config(
                    text=(
                        f"📄 {info['filename']}  |  {info['rows']} rows  |  "
                        f"{info['columns']} cols  |  Ts = {Ts:.6g} s"
                    ),
                    fg="#ffffff",
                )
            else:
                # Không hợp lệ: hỏi người dùng nhập Ts
                self._xaxis_var.set(time_col)
                suggested_Ts = result["Ts"] if result["Ts"] else 0.001
                self._ask_sampling_period(
                    time_col, result["reason"], suggested_Ts, result["n_rows"],
                )
        else:
            self._xaxis_var.set("<Index>")

        # Cập nhật danh sách cột
        self._populate_columns(all_cols, numeric_cols)

    def _populate_columns(self, all_columns: list, numeric_columns: list):
        """Tạo danh sách checkbox cho các cột."""
        # Xóa widgets cũ
        for widget in self._columns_frame.winfo_children():
            widget.destroy()
        self._check_vars.clear()

        numeric_set = set(numeric_columns)

        for i, col in enumerate(all_columns):
            is_numeric = col in numeric_set
            color = TRACE_COLORS[i % len(TRACE_COLORS)] if is_numeric else "#666666"

            var = tk.BooleanVar(value=False)
            self._check_vars[col] = var

            cb = tk.Checkbutton(
                self._columns_frame,
                text=f"  {col}",
                variable=var,
                bg="#2b2b2b",
                fg=color,
                selectcolor="#1a1a1a",
                activebackground="#2b2b2b",
                activeforeground=color,
                font=("Segoe UI", 10),
                state=tk.NORMAL if is_numeric else tk.DISABLED,
                cursor="hand2" if is_numeric else "arrow",
            )

            # Hiển thị indicator màu cho cột numeric
            if is_numeric:
                indicator = tk.Label(
                    self._columns_frame, text="━━", bg="#2b2b2b",
                    fg=color, font=("Segoe UI", 10),
                )
                indicator.grid(row=i, column=0, sticky="e", padx=(4, 0))
                cb.grid(row=i, column=1, sticky="w", padx=(0, 8), pady=1)
            else:
                type_label = tk.Label(
                    self._columns_frame, text="(text)", bg="#2b2b2b",
                    fg="#555555", font=("Segoe UI", 9, "italic"),
                )
                type_label.grid(row=i, column=0, sticky="e", padx=(4, 0))
                cb.grid(row=i, column=1, sticky="w", padx=(0, 8), pady=1)

    def _ask_sampling_period(self, time_col: str, reason: str,
                              suggested_Ts: float, n_rows: int):
        """Hiển thị dialog yêu cầu nhập chu kỳ trích mẫu Ts.

        Nếu cột Time không hợp lệ (không tăng dần hoặc không cách đều),
        người dùng cần nhập Ts để tạo lại cột Time theo t[k] = (k-1)*Ts.
        """
        dialog = tk.Toplevel(self.root)
        dialog.title("Cột Time không hợp lệ")
        dialog.geometry("480x280")
        dialog.resizable(False, False)
        dialog.configure(bg="#2b2b2b")
        dialog.transient(self.root)
        dialog.grab_set()

        # Căn giữa
        dialog.update_idletasks()
        px = self.root.winfo_x() + (self.root.winfo_width() // 2) - 240
        py = self.root.winfo_y() + (self.root.winfo_height() // 2) - 140
        dialog.geometry(f"+{px}+{py}")

        # Icon cảnh báo + mô tả
        tk.Label(
            dialog, text="⚠ Cột Time không hợp lệ", bg="#2b2b2b", fg="#ff9933",
            font=("Segoe UI", 12, "bold"),
        ).pack(pady=(12, 4))

        tk.Label(
            dialog, text=f"Cột: \"{time_col}\"", bg="#2b2b2b", fg="#ffffff",
            font=("Segoe UI", 10),
        ).pack()

        tk.Label(
            dialog, text=f"Lý do: {reason}", bg="#2b2b2b", fg="#ff6666",
            font=("Segoe UI", 9), wraplength=420,
        ).pack(pady=4)

        tk.Label(
            dialog,
            text="Vui lòng nhập chu kỳ trích mẫu Ts.\n"
                 "Cột Time sẽ được tạo lại: t[k] = (k-1) × Ts",
            bg="#2b2b2b", fg="#cccccc", font=("Segoe UI", 9),
            justify=tk.CENTER,
        ).pack(pady=6)

        # Entry Ts
        entry_frame = tk.Frame(dialog, bg="#2b2b2b")
        entry_frame.pack(pady=4)

        tk.Label(
            entry_frame, text="Ts (s):", bg="#2b2b2b", fg="#ffffff",
            font=("Segoe UI", 10),
        ).pack(side=tk.LEFT, padx=4)

        ts_var = tk.StringVar(value=f"{suggested_Ts:.6g}")
        ts_entry = tk.Entry(
            entry_frame, textvariable=ts_var, width=14,
            bg="#1a1a1a", fg="#ffffff", insertbackground="#ffffff",
            font=("Segoe UI", 10), relief=tk.FLAT,
        )
        ts_entry.pack(side=tk.LEFT, padx=4)
        ts_entry.select_range(0, tk.END)
        ts_entry.focus_set()

        # Nút
        btn_frame = tk.Frame(dialog, bg="#2b2b2b")
        btn_frame.pack(pady=10)

        def on_ok():
            try:
                Ts = float(ts_var.get())
                if Ts <= 0:
                    raise ValueError
            except ValueError:
                messagebox.showerror(
                    "Giá trị không hợp lệ",
                    "Ts phải là số dương.",
                    parent=dialog,
                )
                return

            # Tạo lại cột Time: t[k] = (k-1) * Ts
            self._df[time_col] = generate_time_column(n_rows, Ts)

            info = self._file_info
            self._file_label.config(
                text=(
                    f"📄 {info['filename']}  |  {info['rows']} rows  |  "
                    f"{info['columns']} cols  |  Ts = {Ts:.6g} s (re-generated)"
                ),
                fg="#66ccff",
            )
            dialog.destroy()

        def on_skip():
            # Không sửa cột Time, dùng Index thay
            self._xaxis_var.set("<Index>")
            dialog.destroy()

        btn_style = {
            "bg": "#4a4a4a", "fg": "#ffffff", "activebackground": "#5a5a5a",
            "relief": tk.FLAT, "padx": 14, "pady": 5,
            "font": ("Segoe UI", 10), "cursor": "hand2",
        }

        tk.Button(btn_frame, text="Tạo lại Time", command=on_ok,
                  bg="#0078d4", fg="#ffffff", activebackground="#106ebe",
                  relief=tk.FLAT, padx=14, pady=5,
                  font=("Segoe UI", 10, "bold"), cursor="hand2").pack(
            side=tk.LEFT, padx=4,
        )
        tk.Button(btn_frame, text="Bỏ qua (dùng Index)", command=on_skip,
                  **btn_style).pack(side=tk.LEFT, padx=4)

        dialog.bind("<Return>", lambda e: on_ok())
        dialog.wait_window()

    @staticmethod
    def _detect_time_column(all_columns: list, numeric_columns: list) -> str | None:
        """Tự động nhận diện cột thời gian dựa trên tên cột.

        Ưu tiên cột có tên phổ biến: Time, Timestamp, t, x, ...
        """
        time_keywords = [
            "time", "timestamp", "t(s)", "t (s)", "t(ms)", "t (ms)",
            "time(s)", "time (s)", "sec", "second", "seconds",
        ]
        numeric_set = set(numeric_columns)

        for col in all_columns:
            col_lower = col.strip().lower()
            if col_lower in time_keywords and col in numeric_set:
                return col

        # Fallback: cột bắt đầu bằng "time" hoặc "t"
        for col in all_columns:
            col_lower = col.strip().lower()
            if col_lower.startswith("time") and col in numeric_set:
                return col
            if col_lower == "t" and col in numeric_set:
                return col

        return None

    def _select_all(self):
        """Chọn tất cả các cột numeric."""
        if self._df is None:
            return
        numeric_cols = get_numeric_columns(self._df)
        for col in numeric_cols:
            if col in self._check_vars:
                self._check_vars[col].set(True)

    def _deselect_all(self):
        """Bỏ chọn tất cả các cột."""
        for var in self._check_vars.values():
            var.set(False)

    def _plot_selected(self):
        """Vẽ các cột đã chọn trên một Scope window mới."""
        if self._df is None:
            messagebox.showwarning("Chưa có dữ liệu", "Hãy mở file CSV trước.")
            return

        # Lấy danh sách cột được chọn
        selected = [col for col, var in self._check_vars.items() if var.get()]

        if not selected:
            messagebox.showwarning(
                "Chưa chọn cột",
                "Hãy chọn ít nhất một cột dữ liệu để vẽ.",
            )
            return

        # Chuẩn bị dữ liệu X
        x_col = self._xaxis_var.get()
        if x_col == "<Index>" or x_col not in self._df.columns:
            x_data = np.arange(len(self._df))
            x_label = "Sample"
        else:
            x_data = self._df[x_col].to_numpy(dtype=float)
            x_label = x_col

        # Chuẩn bị dữ liệu Y cho các cột đã chọn
        signals = {}
        for col in selected:
            signals[col] = self._df[col].to_numpy(dtype=float)

        # Tạo Scope window mới
        self._scope_count += 1
        filename = self._file_info["filename"] if self._file_info else ""
        scope_title = f"Scope #{self._scope_count}"
        if filename:
            scope_title += f" — {filename}"

        scope = ScopeWindow(self.root, title=scope_title)
        scope.plot_signals(
            x_data=x_data,
            signals=signals,
            x_label=x_label,
            y_label="Amplitude",
            title=scope_title,
        )
