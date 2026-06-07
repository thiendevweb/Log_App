"""
scope_window.py — Cửa sổ Scope mô phỏng Simulink Scope block.
Nền đen, grid mờ, nhiều trace màu, toolbar điều khiển, Scope Settings.
"""

import tkinter as tk
from tkinter import filedialog, ttk, colorchooser
import numpy as np

from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk


# Màu trace theo thứ tự Simulink
TRACE_COLORS = [
    "#FFFF00",  # Vàng
    "#00FFFF",  # Cyan
    "#FF00FF",  # Magenta
    "#00FF00",  # Xanh lá
    "#FF0000",  # Đỏ
    "#FFFFFF",  # Trắng
    "#0000FF",  # Xanh dương
    "#FFA500",  # Cam
    "#FF69B4",  # Hồng
    "#00CED1",  # DarkTurquoise
]

# Cấu hình màu Simulink Scope
SCOPE_BG = "#000000"
SCOPE_AXES_BG = "#000000"
SCOPE_GRID_COLOR = "#333333"
SCOPE_TICK_COLOR = "#AAAAAA"
SCOPE_SPINE_COLOR = "#555555"

# Line style map
LINE_STYLES = {
    "Solid": "-",
    "Dashed": "--",
    "Dotted": ":",
    "DashDot": "-.",
    "Steps": "steps-pre",
    "Stems": "stems",
}


# ─────────────────────────────────────────────────────
# Scope Settings Dialog — mô phỏng Simulink Scope Parameters
# ─────────────────────────────────────────────────────
class ScopeSettingsDialog:
    """Hộp thoại cấu hình Scope (giống Simulink Scope Parameters).

    Tabs:
      - General: Time range, Y-limits, tick labels
      - Style:   Line width, line style, marker
    """

    def __init__(self, parent: tk.Toplevel, scope: "ScopeWindow",
                 current_settings: dict):
        self.scope = scope
        self.result = False  # True nếu user nhấn OK
        self._settings = current_settings  # Trạng thái settings hiện tại

        self.dialog = tk.Toplevel(parent)
        self.dialog.title("Scope Parameters")
        self.dialog.geometry("420x500")
        self.dialog.resizable(False, False)
        self.dialog.configure(bg="#2b2b2b")
        self.dialog.transient(parent)
        self.dialog.grab_set()

        # Căn giữa so với parent
        self.dialog.update_idletasks()
        px = parent.winfo_x() + (parent.winfo_width() // 2) - 210
        py = parent.winfo_y() + (parent.winfo_height() // 2) - 250
        self.dialog.geometry(f"+{px}+{py}")

        self._build_notebook()
        self._build_buttons()

    def _build_notebook(self):
        """Tạo Notebook (tabs) cho settings."""
        style = ttk.Style()
        style.theme_use("default")
        style.configure(
            "Dark.TNotebook", background="#2b2b2b", borderwidth=0,
        )
        style.configure(
            "Dark.TNotebook.Tab", background="#3c3c3c", foreground="#cccccc",
            padding=[12, 4],
        )
        style.map(
            "Dark.TNotebook.Tab",
            background=[("selected", "#4a4a4a")],
            foreground=[("selected", "#ffffff")],
        )

        self.notebook = ttk.Notebook(self.dialog, style="Dark.TNotebook")
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=8, pady=(8, 0))

        self._build_general_tab()
        self._build_style_tab()

    def _make_label(self, parent, text, row, col=0):
        """Tạo label chuẩn cho form."""
        lbl = tk.Label(
            parent, text=text, bg="#2b2b2b", fg="#cccccc",
            font=("Segoe UI", 10), anchor="w",
        )
        lbl.grid(row=row, column=col, sticky="w", padx=(8, 4), pady=4)
        return lbl

    def _make_entry(self, parent, var, row, col=1, width=14):
        """Tạo entry chuẩn cho form."""
        ent = tk.Entry(
            parent, textvariable=var, width=width,
            bg="#1a1a1a", fg="#ffffff", insertbackground="#ffffff",
            font=("Segoe UI", 10), relief=tk.FLAT,
        )
        ent.grid(row=row, column=col, sticky="w", padx=4, pady=4)
        return ent

    # ── Tab General ──────────────────────────────────
    def _build_general_tab(self):
        tab = tk.Frame(self.notebook, bg="#2b2b2b")
        self.notebook.add(tab, text="  General  ")

        row = 0
        # Section: Axes
        section = tk.Label(
            tab, text="Axes", bg="#2b2b2b", fg="#ffffff",
            font=("Segoe UI", 11, "bold"), anchor="w",
        )
        section.grid(row=row, column=0, columnspan=3, sticky="w", padx=8, pady=(10, 2))
        row += 1

        # Time range
        self._make_label(tab, "Time range:", row)
        tr = self._settings.get("time_range")
        self._time_range_var = tk.StringVar(
            value="auto" if tr is None else str(tr)
        )
        self._make_entry(tab, self._time_range_var, row)
        hint = tk.Label(
            tab, text='(số hoặc "auto")', bg="#2b2b2b", fg="#888888",
            font=("Segoe UI", 8),
        )
        hint.grid(row=row, column=2, sticky="w", padx=4)
        row += 1

        # Y-min
        self._make_label(tab, "Y-min:", row)
        ymin = self._settings.get("ymin")
        self._ymin_var = tk.StringVar(
            value="auto" if ymin is None else str(ymin)
        )
        self._make_entry(tab, self._ymin_var, row)
        hint2 = tk.Label(
            tab, text='(số hoặc "auto")', bg="#2b2b2b", fg="#888888",
            font=("Segoe UI", 8),
        )
        hint2.grid(row=row, column=2, sticky="w", padx=4)
        row += 1

        # Y-max
        self._make_label(tab, "Y-max:", row)
        ymax = self._settings.get("ymax")
        self._ymax_var = tk.StringVar(
            value="auto" if ymax is None else str(ymax)
        )
        self._make_entry(tab, self._ymax_var, row)
        hint3 = tk.Label(
            tab, text='(số hoặc "auto")', bg="#2b2b2b", fg="#888888",
            font=("Segoe UI", 8),
        )
        hint3.grid(row=row, column=2, sticky="w", padx=4)
        row += 1

        # Separator
        sep = ttk.Separator(tab, orient=tk.HORIZONTAL)
        sep.grid(row=row, column=0, columnspan=3, sticky="ew", padx=8, pady=8)
        row += 1

        # Section: Display
        section2 = tk.Label(
            tab, text="Display", bg="#2b2b2b", fg="#ffffff",
            font=("Segoe UI", 11, "bold"), anchor="w",
        )
        section2.grid(row=row, column=0, columnspan=3, sticky="w", padx=8, pady=(2, 2))
        row += 1

        # Show tick labels
        self._show_ticks_var = tk.BooleanVar(
            value=self._settings.get("show_ticks", True)
        )
        cb_ticks = tk.Checkbutton(
            tab, text="Show tick labels", variable=self._show_ticks_var,
            bg="#2b2b2b", fg="#cccccc", selectcolor="#1a1a1a",
            activebackground="#2b2b2b", activeforeground="#cccccc",
            font=("Segoe UI", 10),
        )
        cb_ticks.grid(row=row, column=0, columnspan=2, sticky="w", padx=12, pady=2)
        row += 1

        # Show grid
        self._show_grid_var = tk.BooleanVar(
            value=self._settings.get("show_grid", True)
        )
        cb_grid = tk.Checkbutton(
            tab, text="Show grid", variable=self._show_grid_var,
            bg="#2b2b2b", fg="#cccccc", selectcolor="#1a1a1a",
            activebackground="#2b2b2b", activeforeground="#cccccc",
            font=("Segoe UI", 10),
        )
        cb_grid.grid(row=row, column=0, columnspan=2, sticky="w", padx=12, pady=2)
        row += 1

        # Show legend
        self._show_legend_var = tk.BooleanVar(
            value=self._settings.get("show_legend", True)
        )
        cb_legend = tk.Checkbutton(
            tab, text="Show legend", variable=self._show_legend_var,
            bg="#2b2b2b", fg="#cccccc", selectcolor="#1a1a1a",
            activebackground="#2b2b2b", activeforeground="#cccccc",
            font=("Segoe UI", 10),
        )
        cb_legend.grid(row=row, column=0, columnspan=2, sticky="w", padx=12, pady=2)
        row += 1

        # Separator
        sep2 = ttk.Separator(tab, orient=tk.HORIZONTAL)
        sep2.grid(row=row, column=0, columnspan=3, sticky="ew", padx=8, pady=8)
        row += 1

        # Section: Data
        section3 = tk.Label(
            tab, text="Data", bg="#2b2b2b", fg="#ffffff",
            font=("Segoe UI", 11, "bold"), anchor="w",
        )
        section3.grid(row=row, column=0, columnspan=3, sticky="w", padx=8, pady=(2, 2))
        row += 1

        # Max points (downsampling)
        self._make_label(tab, "Max points:", row)
        self._max_points_var = tk.StringVar(
            value=str(self._settings.get("max_points", 5000))
        )
        self._make_entry(tab, self._max_points_var, row)
        hint4 = tk.Label(
            tab, text="(downsample nếu quá nhiều)", bg="#2b2b2b", fg="#888888",
            font=("Segoe UI", 8),
        )
        hint4.grid(row=row, column=2, sticky="w", padx=4)

    # ── Tab Style ────────────────────────────────────
    def _build_style_tab(self):
        tab = tk.Frame(self.notebook, bg="#2b2b2b")
        self.notebook.add(tab, text="  Style  ")

        row = 0
        # Section: Line
        section = tk.Label(
            tab, text="Line Properties", bg="#2b2b2b", fg="#ffffff",
            font=("Segoe UI", 11, "bold"), anchor="w",
        )
        section.grid(row=row, column=0, columnspan=3, sticky="w", padx=8, pady=(10, 2))
        row += 1

        # Line width
        self._make_label(tab, "Line width:", row)
        self._linewidth_var = tk.StringVar(
            value=str(self._settings.get("linewidth", 1.2))
        )
        self._make_entry(tab, self._linewidth_var, row)
        row += 1

        # Line style
        self._make_label(tab, "Line style:", row)
        # Tìm tên style từ giá trị matplotlib linestyle
        current_ls = self._settings.get("linestyle", "-")
        style_name = "Solid"  # default
        for name, val in LINE_STYLES.items():
            if val == current_ls:
                style_name = name
                break
        self._linestyle_var = tk.StringVar(value=style_name)
        style_combo = ttk.Combobox(
            tab, textvariable=self._linestyle_var, state="readonly",
            values=list(LINE_STYLES.keys()), width=12,
        )
        style_combo.grid(row=row, column=1, sticky="w", padx=4, pady=4)
        row += 1

        # Separator
        sep = ttk.Separator(tab, orient=tk.HORIZONTAL)
        sep.grid(row=row, column=0, columnspan=3, sticky="ew", padx=8, pady=8)
        row += 1

        # Section: Axes Colors
        section2 = tk.Label(
            tab, text="Colors", bg="#2b2b2b", fg="#ffffff",
            font=("Segoe UI", 11, "bold"), anchor="w",
        )
        section2.grid(row=row, column=0, columnspan=3, sticky="w", padx=8, pady=(2, 2))
        row += 1

        # Background color
        self._make_label(tab, "Background:", row)
        bg_col = self._settings.get("bg_color", SCOPE_AXES_BG)
        self._bg_color_var = tk.StringVar(value=bg_col)
        self._bg_preview = tk.Label(
            tab, text="    ", bg=bg_col, width=4, relief=tk.SUNKEN,
        )
        self._bg_preview.grid(row=row, column=1, sticky="w", padx=4, pady=4)
        btn_bg = tk.Button(
            tab, text="Pick", command=self._pick_bg_color,
            bg="#4a4a4a", fg="#ffffff", relief=tk.FLAT, padx=6, font=("Segoe UI", 9),
        )
        btn_bg.grid(row=row, column=2, sticky="w", padx=4, pady=4)
        row += 1

        # Grid color
        self._make_label(tab, "Grid:", row)
        grid_col = self._settings.get("grid_color", SCOPE_GRID_COLOR)
        self._grid_color_var = tk.StringVar(value=grid_col)
        self._grid_preview = tk.Label(
            tab, text="    ", bg=grid_col, width=4, relief=tk.SUNKEN,
        )
        self._grid_preview.grid(row=row, column=1, sticky="w", padx=4, pady=4)
        btn_grid = tk.Button(
            tab, text="Pick", command=self._pick_grid_color,
            bg="#4a4a4a", fg="#ffffff", relief=tk.FLAT, padx=6, font=("Segoe UI", 9),
        )
        btn_grid.grid(row=row, column=2, sticky="w", padx=4, pady=4)

    def _pick_bg_color(self):
        color = colorchooser.askcolor(
            initialcolor=self._bg_color_var.get(), title="Chọn màu nền",
        )
        if color[1]:
            self._bg_color_var.set(color[1])
            self._bg_preview.configure(bg=color[1])

    def _pick_grid_color(self):
        color = colorchooser.askcolor(
            initialcolor=self._grid_color_var.get(), title="Chọn màu grid",
        )
        if color[1]:
            self._grid_color_var.set(color[1])
            self._grid_preview.configure(bg=color[1])

    # ── Buttons OK / Cancel / Apply ──────────────────
    def _build_buttons(self):
        btn_frame = tk.Frame(self.dialog, bg="#2b2b2b")
        btn_frame.pack(fill=tk.X, padx=8, pady=10)

        btn_style = {
            "bg": "#4a4a4a", "fg": "#ffffff", "activebackground": "#5a5a5a",
            "relief": tk.FLAT, "padx": 14, "pady": 5, "font": ("Segoe UI", 10),
            "cursor": "hand2",
        }

        tk.Button(
            btn_frame, text="OK", command=self._on_ok, **btn_style,
        ).pack(side=tk.RIGHT, padx=4)

        tk.Button(
            btn_frame, text="Cancel", command=self._on_cancel, **btn_style,
        ).pack(side=tk.RIGHT, padx=4)

        tk.Button(
            btn_frame, text="Apply", command=self._on_apply, **btn_style,
        ).pack(side=tk.RIGHT, padx=4)

    def _on_ok(self):
        self._on_apply()
        self.result = True
        self.dialog.destroy()

    def _on_cancel(self):
        self.dialog.destroy()

    def _on_apply(self):
        """Áp dụng settings vào Scope."""
        self.scope.apply_settings(self._collect_settings())

    def _collect_settings(self) -> dict:
        """Thu thập tất cả settings từ dialog."""
        def _float_or_none(var):
            val = var.get().strip().lower()
            if val == "auto" or val == "":
                return None
            try:
                return float(val)
            except ValueError:
                return None

        return {
            "time_range": _float_or_none(self._time_range_var),
            "ymin": _float_or_none(self._ymin_var),
            "ymax": _float_or_none(self._ymax_var),
            "show_ticks": self._show_ticks_var.get(),
            "show_grid": self._show_grid_var.get(),
            "show_legend": self._show_legend_var.get(),
            "max_points": int(self._max_points_var.get()) if self._max_points_var.get().isdigit() else 5000,
            "linewidth": float(self._linewidth_var.get()) if self._linewidth_var.get() else 1.2,
            "linestyle": LINE_STYLES.get(self._linestyle_var.get(), "-"),
            "bg_color": self._bg_color_var.get(),
            "grid_color": self._grid_color_var.get(),
        }

    def show(self) -> bool:
        """Hiển thị dialog (blocking). Trả về True nếu nhấn OK."""
        self.dialog.wait_window()
        return self.result


# ─────────────────────────────────────────────────────
# Scope Window
# ─────────────────────────────────────────────────────
class ScopeWindow:
    """Cửa sổ Scope mô phỏng Simulink Scope block.

    Features:
    - Nền đen với grid mờ (Simulink style)
    - Nhiều trace với màu sắc đặc trưng
    - Toolbar: Autoscale, Grid toggle, Legend toggle, Zoom, Pan, Save PNG
    - Scope Settings dialog (giống Simulink Parameters)
    - Auto-scaling Y-axis
    """

    def __init__(self, parent: tk.Tk, title: str = "Scope"):
        self.parent = parent
        self.window = tk.Toplevel(parent)
        self.window.title(title)
        self.window.geometry("1000x650")
        self.window.minsize(600, 400)
        self.window.configure(bg="#2b2b2b")

        self._show_grid = True
        self._show_legend = True
        self._show_ticks = True
        self._lines = []
        self._signals = {}       # {name: y_data}
        self._x_data = None      # x_data gốc
        self._x_label = "Sample"
        self._y_label = "Amplitude"
        self._title = title

        # Settings mặc định
        self._settings = {
            "time_range": None,   # None = auto
            "ymin": None,
            "ymax": None,
            "show_ticks": True,
            "show_grid": True,
            "show_legend": True,
            "max_points": 5000,
            "linewidth": 1.2,
            "linestyle": "-",
            "bg_color": SCOPE_AXES_BG,
            "grid_color": SCOPE_GRID_COLOR,
        }

        self._build_toolbar()
        self._build_plot()

    def _build_toolbar(self):
        """Tạo toolbar cho Scope window."""
        toolbar = tk.Frame(self.window, bg="#3c3c3c", bd=1, relief=tk.RAISED)
        toolbar.pack(side=tk.TOP, fill=tk.X)

        btn_style = {
            "bg": "#4a4a4a",
            "fg": "#ffffff",
            "activebackground": "#5a5a5a",
            "activeforeground": "#ffffff",
            "relief": tk.FLAT,
            "padx": 8,
            "pady": 3,
            "font": ("Segoe UI", 9),
            "cursor": "hand2",
        }

        # Nút Autoscale
        self._btn_autoscale = tk.Button(
            toolbar, text="↦ Autoscale",
            command=self._autoscale, **btn_style,
        )
        self._btn_autoscale.pack(side=tk.LEFT, padx=2, pady=3)

        # Separator
        ttk.Separator(toolbar, orient=tk.VERTICAL).pack(
            side=tk.LEFT, fill=tk.Y, padx=4, pady=3,
        )

        # Nút Grid toggle
        self._btn_grid = tk.Button(
            toolbar, text="▧ Grid: ON",
            command=self._toggle_grid, **btn_style,
        )
        self._btn_grid.pack(side=tk.LEFT, padx=2, pady=3)

        # Nút Legend toggle
        self._btn_legend = tk.Button(
            toolbar, text="☰ Legend: ON",
            command=self._toggle_legend, **btn_style,
        )
        self._btn_legend.pack(side=tk.LEFT, padx=2, pady=3)

        # Separator
        ttk.Separator(toolbar, orient=tk.VERTICAL).pack(
            side=tk.LEFT, fill=tk.Y, padx=4, pady=3,
        )

        # Nút Scope Settings (Parameters) — giống Simulink
        btn_settings = tk.Button(
            toolbar, text="⚙ Settings",
            command=self._open_settings, **btn_style,
        )
        btn_settings.pack(side=tk.LEFT, padx=2, pady=3)

        # Nút Save PNG
        btn_save = tk.Button(
            toolbar, text="\U0001f4be Save PNG",
            command=self._save_figure, **btn_style,
        )
        btn_save.pack(side=tk.LEFT, padx=2, pady=3)

        # Spacer
        tk.Frame(toolbar, bg="#3c3c3c").pack(side=tk.LEFT, fill=tk.X, expand=True)

        # Label thông tin
        self._info_label = tk.Label(
            toolbar, text="", bg="#3c3c3c", fg="#aaaaaa",
            font=("Segoe UI", 9),
        )
        self._info_label.pack(side=tk.RIGHT, padx=8, pady=3)

    def _build_plot(self):
        """Tạo figure và canvas matplotlib với style Simulink."""
        self.fig = Figure(figsize=(10, 5.5), dpi=100, facecolor=SCOPE_BG)
        self.ax = self.fig.add_subplot(111)
        self._apply_axes_style()

        self.fig.subplots_adjust(left=0.08, right=0.96, top=0.93, bottom=0.1)

        # Canvas nhúng vào Tkinter
        self.canvas = FigureCanvasTkAgg(self.fig, master=self.window)
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

        # Matplotlib navigation toolbar (zoom, pan)
        nav_frame = tk.Frame(self.window, bg="#3c3c3c")
        nav_frame.pack(side=tk.BOTTOM, fill=tk.X)
        self.nav_toolbar = NavigationToolbar2Tk(self.canvas, nav_frame)
        self.nav_toolbar.update()

        # ── Cursor tracking ──
        # Crosshair lines
        self._crosshair_v = self.ax.axvline(
            x=0, color="#888888", linewidth=0.5, linestyle="--", visible=False,
        )
        self._crosshair_h = self.ax.axhline(
            y=0, color="#888888", linewidth=0.5, linestyle="--", visible=False,
        )

        # Annotation hiển thị toạ độ
        self._cursor_annotation = self.ax.annotate(
            "", xy=(0, 0), xytext=(15, 15),
            textcoords="offset points",
            fontsize=9, fontfamily="monospace",
            color="#00ff00",
            bbox=dict(boxstyle="round,pad=0.4", facecolor="#1a1a1a",
                      edgecolor="#00ff00", alpha=0.9),
            arrowprops=dict(arrowstyle="->", color="#00ff00", lw=0.8),
            visible=False,
        )

        # Markers cho từng signal khi click
        self._click_markers = []

        # Info bar dưới đồ thị (hiện toạ độ khi click)
        self._coord_bar = tk.Frame(self.window, bg="#1a1a1a")
        self._coord_bar.pack(side=tk.BOTTOM, fill=tk.X)
        self._coord_label = tk.Label(
            self._coord_bar, text="  Click vào đồ thị để xem toạ độ",
            bg="#1a1a1a", fg="#00cc00", font=("Consolas", 10),
            anchor="w",
        )
        self._coord_label.pack(fill=tk.X, padx=4, pady=2)

        # Bind sự kiện chuột
        self.canvas.mpl_connect("motion_notify_event", self._on_mouse_move)
        self.canvas.mpl_connect("button_press_event", self._on_mouse_click)

    def _apply_axes_style(self):
        """Áp dụng style Simulink lên axes."""
        bg = self._settings.get("bg_color", SCOPE_AXES_BG)
        grid_color = self._settings.get("grid_color", SCOPE_GRID_COLOR)

        self.ax.set_facecolor(bg)
        self.ax.tick_params(
            colors=SCOPE_TICK_COLOR if self._show_ticks else "none",
            which="both",
        )
        self.ax.xaxis.label.set_color(SCOPE_TICK_COLOR)
        self.ax.yaxis.label.set_color(SCOPE_TICK_COLOR)
        self.ax.title.set_color(SCOPE_TICK_COLOR)

        for spine in self.ax.spines.values():
            spine.set_color(SCOPE_SPINE_COLOR)

        if self._show_grid:
            self.ax.grid(True, color=grid_color, linestyle="--", linewidth=0.5, alpha=0.7)

    def _downsample(self, data: np.ndarray, max_pts: int) -> np.ndarray:
        """Downsample mảng nếu quá dài."""
        if len(data) <= max_pts:
            return data
        step = len(data) / max_pts
        indices = np.arange(0, len(data), step).astype(int)
        return data[indices]

    def plot_signals(
        self,
        x_data: np.ndarray,
        signals: dict[str, np.ndarray],
        x_label: str = "Sample",
        y_label: str = "Amplitude",
        title: str = "Scope",
    ):
        """Vẽ nhiều tín hiệu lên Scope."""
        # Lưu dữ liệu gốc để re-plot khi thay đổi settings
        self._x_data = x_data
        self._signals = signals.copy()
        self._x_label = x_label
        self._y_label = y_label
        self._title = title

        self._redraw()

    def _redraw(self):
        """Vẽ lại toàn bộ đồ thị với settings hiện tại."""
        self.ax.clear()
        self._apply_axes_style()

        settings = self._settings
        max_pts = settings.get("max_points", 5000)
        linewidth = settings.get("linewidth", 1.2)
        linestyle = settings.get("linestyle", "-")

        # Downsample nếu cần
        x_plot = self._downsample(self._x_data, max_pts)

        self._lines = []

        for i, (name, y_data) in enumerate(self._signals.items()):
            color = TRACE_COLORS[i % len(TRACE_COLORS)]
            y_plot = self._downsample(y_data, max_pts)

            if linestyle == "stems":
                # Stem plot đặc biệt
                markerline, stemlines, baseline = self.ax.stem(
                    x_plot, y_plot, linefmt=color, markerfmt=" ",
                )
                plt_set_color(markerline, color)
                plt_set_color(stemlines, color)
                plt_set_color(baseline, SCOPE_SPINE_COLOR)
                self._lines.append(stemlines)
            else:
                (line,) = self.ax.plot(
                    x_plot, y_plot,
                    color=color,
                    linewidth=linewidth,
                    linestyle=linestyle,
                    label=name,
                )
                self._lines.append(line)

        # Axis labels
        self.ax.set_xlabel(self._x_label, fontsize=10)
        self.ax.set_ylabel(self._y_label, fontsize=10)
        self.ax.set_title(self._title, fontsize=12, fontweight="bold")

        # Apply limits
        time_range = settings.get("time_range")
        ymin = settings.get("ymin")
        ymax = settings.get("ymax")

        if time_range is not None:
            x_max = self._x_data[-1] if len(self._x_data) > 0 else time_range
            self.ax.set_xlim(max(0, x_max - time_range), x_max)
        else:
            self.ax.set_xlim(auto=True)

        if ymin is not None or ymax is not None:
            self.ax.set_ylim(
                bottom=ymin if ymin is not None else self.ax.get_ylim()[0],
                top=ymax if ymax is not None else self.ax.get_ylim()[1],
            )
        else:
            self.ax.relim()
            self.ax.autoscale_view(scalex=time_range is None, scaley=True)

        # Legend
        if self._show_legend and self._signals:
            self.ax.legend(
                loc="upper right",
                fontsize=9,
                facecolor="#1a1a1a",
                edgecolor="#555555",
                labelcolor="#ffffff",
            )

        self.canvas.draw_idle()

        # Cập nhật info label
        n_signals = len(self._signals)
        n_points = len(self._x_data)
        self._info_label.config(text=f"{n_signals} signals | {n_points} samples")

    # ─────────────────────────────────────────────────
    # Cursor / Click coordinate tracking
    # ─────────────────────────────────────────────────

    def _on_mouse_move(self, event):
        """Hiển thị crosshair khi di chuột trên đồ thị."""
        if event.inaxes != self.ax or event.xdata is None:
            self._crosshair_v.set_visible(False)
            self._crosshair_h.set_visible(False)
            self._cursor_annotation.set_visible(False)
            self.canvas.draw_idle()
            return

        self._crosshair_v.set_xdata([event.xdata, event.xdata])
        self._crosshair_v.set_visible(True)
        self._crosshair_h.set_ydata([event.ydata, event.ydata])
        self._crosshair_h.set_visible(True)

        # Hiện toạ độ tại vị trí chuột
        self._cursor_annotation.xy = (event.xdata, event.ydata)
        self._cursor_annotation.set_text(
            f"t={event.xdata:.6g}  y={event.ydata:.6g}"
        )
        self._cursor_annotation.set_visible(True)

        self.canvas.draw_idle()

    def _on_mouse_click(self, event):
        """Click vào đồ thị → hiện toạ độ (Time, Value) trên từng signal."""
        if event.inaxes != self.ax or event.xdata is None:
            return
        if not self._lines or self._x_data is None:
            return

        x_click = event.xdata

        # Xóa markers cũ
        for m in self._click_markers:
            try:
                m.remove()
            except Exception:
                pass
        self._click_markers.clear()

        # Tìm giá trị Y tại x_click cho từng signal (interpolate)
        lines_parts = []
        for i, (name, y_data) in enumerate(self._signals.items()):
            color = TRACE_COLORS[i % len(TRACE_COLORS)]
            x = self._x_data
            y = y_data

            # Tìm index gần nhất
            idx = np.searchsorted(x, x_click, side="right") - 1
            idx = max(0, min(idx, len(x) - 1))

            # Interpolate giữa 2 điểm gần nhất
            if 0 < idx < len(x) - 1:
                x0, x1 = x[idx], x[idx + 1]
                y0, y1 = y[idx], y[idx + 1]
                ratio = (x_click - x0) / (x1 - x0) if x1 != x0 else 0
                y_val = y0 + ratio * (y1 - y0)
            else:
                y_val = y[idx]

            # Vẽ marker
            (marker,) = self.ax.plot(
                x_click, y_val, "o",
                color=color, markersize=8, markeredgecolor="white",
                markeredgewidth=1.5, zorder=10,
            )
            self._click_markers.append(marker)

            lines_parts.append(f"{name} = {y_val:.6g}")

        # Cập nhật coord bar
        coord_text = (
            f"  Time = {x_click:.6g}  |  "
            + "  |  ".join(lines_parts)
        )
        self._coord_label.config(text=coord_text)

        self.canvas.draw_idle()

    def apply_settings(self, settings: dict):
        """Nhận settings từ dialog và áp dụng."""
        self._settings.update(settings)
        self._show_grid = settings.get("show_grid", True)
        self._show_legend = settings.get("show_legend", True)
        self._show_ticks = settings.get("show_ticks", True)

        # Cập nhật nút toggle
        grid_state = "ON" if self._show_grid else "OFF"
        self._btn_grid.config(text=f"▧ Grid: {grid_state}")
        legend_state = "ON" if self._show_legend else "OFF"
        self._btn_legend.config(text=f"☰ Legend: {legend_state}")

        self._redraw()

    def _autoscale(self):
        """Auto-scale axes để fit toàn bộ dữ liệu."""
        self._settings["time_range"] = None
        self._settings["ymin"] = None
        self._settings["ymax"] = None
        self._redraw()

    def _toggle_grid(self):
        """Bật/tắt grid."""
        self._show_grid = not self._show_grid
        self._settings["show_grid"] = self._show_grid
        state = "ON" if self._show_grid else "OFF"
        self._btn_grid.config(text=f"▧ Grid: {state}")
        self._redraw()

    def _toggle_legend(self):
        """Bật/tắt legend."""
        self._show_legend = not self._show_legend
        self._settings["show_legend"] = self._show_legend
        state = "ON" if self._show_legend else "OFF"
        self._btn_legend.config(text=f"☰ Legend: {state}")
        self._redraw()

    def _open_settings(self):
        """Mở Scope Parameters dialog."""
        dialog = ScopeSettingsDialog(
            self.window, self, dict(self._settings),
        )
        dialog.show()

    def _save_figure(self):
        """Lưu figure thành file PNG."""
        filepath = filedialog.asksaveasfilename(
            defaultextension=".png",
            filetypes=[("PNG Image", "*.png"), ("All Files", "*.*")],
            title="Save Scope as PNG",
        )
        if filepath:
            self.fig.savefig(
                filepath,
                dpi=150,
                facecolor=self.fig.get_facecolor(),
                edgecolor="none",
                bbox_inches="tight",
            )


def plt_set_color(collection, color):
    """Set color cho matplotlib line collection."""
    try:
        collection.set_color(color)
    except Exception:
        pass
