"""
csv_handler.py — Module đọc và xử lý file CSV cho CSV Scope Viewer.
"""

import pandas as pd
import numpy as np
from pathlib import Path


def load_csv(filepath: str) -> pd.DataFrame:
    """Đọc file CSV và trả về DataFrame.

    Args:
        filepath: Đường dẫn đến file CSV.

    Returns:
        pandas DataFrame chứa dữ liệu CSV.

    Raises:
        FileNotFoundError: File không tồn tại.
        ValueError: File rỗng hoặc không đọc được.
    """
    path = Path(filepath)
    if not path.exists():
        raise FileNotFoundError(f"File không tồn tại: {filepath}")
    if path.stat().st_size == 0:
        raise ValueError("File rỗng.")

    # Thử đọc với các encoding phổ biến
    for encoding in ("utf-8", "utf-8-sig", "latin-1", "cp1252"):
        try:
            df = pd.read_csv(filepath, encoding=encoding)
            break
        except UnicodeDecodeError:
            continue
    else:
        raise ValueError(f"Không thể đọc file CSV: {filepath}")

    if df.empty:
        raise ValueError("File CSV không có dữ liệu.")

    return df


def get_all_columns(df: pd.DataFrame) -> list[str]:
    """Trả về danh sách tất cả tên cột."""
    return list(df.columns)


def get_numeric_columns(df: pd.DataFrame) -> list[str]:
    """Trả về danh sách các cột có kiểu dữ liệu số (int, float)."""
    return list(df.select_dtypes(include=[np.number]).columns)


def get_column_data(df: pd.DataFrame, column: str) -> pd.Series:
    """Trả về dữ liệu của một cột dưới dạng Series."""
    if column not in df.columns:
        raise KeyError(f"Cột '{column}' không tồn tại.")
    return df[column]


def validate_time_column(df: pd.DataFrame, col_name: str,
                         tolerance: float = 1e-6) -> dict:
    """Kiểm tra xem một cột có phải là chuỗi thời gian hợp lệ không.

    Điều kiện hợp lệ:
    - Các giá trị tăng dần (strictly increasing).
    - Các khoảng cách giữa các giá trị liên tiếp bằng nhau (cách đều).

    Args:
        df: DataFrame chứa dữ liệu.
        col_name: Tên cột cần kiểm tra.
        tolerance: Sai số cho phép khi so sánh khoảng cách (default 1e-6).

    Returns:
        Dict chứa:
          - "valid": True/False
          - "reason": Mô tả lý do (nếu không hợp lệ)
          - "Ts": Chu kỳ trích mẫu phát hiện được (nếu hợp lệ)
          - "n_rows": Số hàng
    """
    if col_name not in df.columns:
        return {"valid": False, "reason": f"Cột '{col_name}' không tồn tại.", "Ts": None, "n_rows": len(df)}

    values = df[col_name].to_numpy(dtype=float)

    if len(values) < 2:
        return {"valid": False, "reason": "Cần ít nhất 2 mẫu.", "Ts": None, "n_rows": len(values)}

    # Kiểm tra tăng dần
    diffs = np.diff(values)
    if not np.all(diffs > 0):
        return {"valid": False, "reason": "Giá trị không tăng dần.", "Ts": None, "n_rows": len(values)}

    # Kiểm tra cách đều
    if len(diffs) < 2:
        return {"valid": True, "reason": None, "Ts": float(diffs[0]), "n_rows": len(values)}

    ts_mean = np.mean(diffs)
    max_deviation = np.max(np.abs(diffs - ts_mean))
    if max_deviation > tolerance * max(abs(ts_mean), 1.0):
        return {
            "valid": False,
            "reason": f"Khoảng cách không đều (Ts trung bình={ts_mean:.6g}, max deviation={max_deviation:.6g}).",
            "Ts": float(ts_mean),
            "n_rows": len(values),
        }

    return {"valid": True, "reason": None, "Ts": float(ts_mean), "n_rows": len(values)}


def generate_time_column(n_rows: int, Ts: float) -> np.ndarray:
    """Tạo cột thời gian cách đều: t[k] = (k-1) * Ts, k=1..n_rows.

    Args:
        n_rows: Số hàng.
        Ts: Chu kỳ trích mẫu.

    Returns:
        numpy array chứa các giá trị thời gian.
    """
    k = np.arange(1, n_rows + 1)
    return (k - 1) * Ts


def get_file_info(df: pd.DataFrame, filepath: str) -> dict:
    """Trả về thông tin tổng quan về file CSV.

    Returns:
        Dict chứa: filename, rows, columns, numeric_columns, all_columns.
    """
    return {
        "filename": Path(filepath).name,
        "filepath": filepath,
        "rows": len(df),
        "columns": len(df.columns),
        "numeric_columns": get_numeric_columns(df),
        "all_columns": get_all_columns(df),
    }
