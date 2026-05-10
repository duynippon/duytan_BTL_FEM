import numpy as np
from numpy.polynomial.legendre import leggauss
import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext

# ==========================================
# CÁC HÀM TÍNH TOÁN FEM
# ==========================================


def calculate_shape_functions(xi, eta):
    """Tính 4 hàm dạng N1, N2, N3, N4"""
    N1 = 0.25 * (1 - xi) * (1 - eta)
    N2 = 0.25 * (1 + xi) * (1 - eta)
    N3 = 0.25 * (1 + xi) * (1 + eta)
    N4 = 0.25 * (1 - xi) * (1 + eta)
    return np.array([N1, N2, N3, N4])


def get_derivatives(xi, eta):
    """Tính đạo hàm hàm dạng theo xi và eta"""
    dN_dxi = np.array(
        [-0.25 * (1 - eta), 0.25 * (1 - eta), 0.25 * (1 + eta), -0.25 * (1 + eta)]
    )
    dN_deta = np.array(
        [-0.25 * (1 - xi), -0.25 * (1 + xi), 0.25 * (1 + xi), 0.25 * (1 - xi)]
    )
    return dN_dxi, dN_deta


# ==========================================
# HÀM XỬ LÝ CHÍNH
# ==========================================


def solve_problem():
    try:
        txt_output.delete(1.0, tk.END)

        # 1. Lấy dữ liệu MSSV
        mssv = entry_mssv.get().strip()
        if len(mssv) < 2 or not mssv.isdigit():
            raise ValueError("MSSV phải là chuỗi số có ít nhất 2 chữ số!")
        a, b = int(mssv[-2]), int(mssv[-1])

        # 2. Lấy và tính toán công thức xi, eta linh hoạt
        f_xi = entry_formula_xi.get().strip()
        f_eta = entry_formula_eta.get().strip()

        # Tạo môi trường an toàn để tính công thức từ chuỗi nhập
        calc_env = {"a": a, "b": b, "np": np}
        xi_val = eval(f_xi, {"__builtins__": None}, calc_env)
        eta_val = eval(f_eta, {"__builtins__": None}, calc_env)

        # 3. Lấy số điểm Gauss và tọa độ nút
        n_input = entry_gauss.get().strip()
        if not n_input:
            raise ValueError("Chưa nhập số điểm Gauss!")
        n_gauss = int(n_input)

        nodes = []
        for i in range(4):
            x_s = entries_coords[i][0].get().strip()
            y_s = entries_coords[i][1].get().strip()
            if not x_s or not y_s:
                raise ValueError(f"Nút {i+1} còn trống tọa độ!")
            nodes.append([float(x_s), float(y_s)])
        nodes = np.array(nodes)

        # --- XUẤT KẾT QUẢ ---
        txt_output.insert(
            tk.END, f"--- PHÂN TÍCH DỮ LIỆU ---\nMSSV: {mssv} => a={a}, b={b}\n"
        )
        txt_output.insert(tk.END, f"Giá trị ξ tính được: {xi_val:.6f}\n")
        txt_output.insert(tk.END, f"Giá trị η tính được: {eta_val:.6f}\n\n")

        # Câu b: Tọa độ
        N = calculate_shape_functions(xi_val, eta_val)
        xp = np.sum(N * nodes[:, 0])
        yp = np.sum(N * nodes[:, 1])
        txt_output.insert(
            tk.END, f">>> CÂU b: Tọa độ nội suy x, y\n x = {xp:.6f}\n y = {yp:.6f}\n\n"
        )

        # Câu c: Tích phân Gauss
        txt_output.insert(
            tk.END, f">>> CÂU c: Tính diện tích (Gauss {n_gauss}x{n_gauss})\n"
        )
        txt_output.insert(tk.END, "=" * 55 + "\n")

        pts, wts = leggauss(n_gauss)
        area_total = 0
        idx = 1

        for i in range(n_gauss):
            for j in range(n_gauss):
                xi_g, eta_g = pts[i], pts[j]
                omg1, omg2 = wts[i], wts[j]  # Trọng số từng phương
                w_total = omg1 * omg2  # Tích trọng số

                dNxi, dNeta = get_derivatives(xi_g, eta_g)

                # Ma trận Jacobian
                J = np.array(
                    [
                        [np.sum(dNxi * nodes[:, 0]), np.sum(dNxi * nodes[:, 1])],
                        [np.sum(dNeta * nodes[:, 0]), np.sum(dNeta * nodes[:, 1])],
                    ]
                )
                detJ = np.linalg.det(J)
                area_total += w_total * detJ

                # Hiển thị chi tiết từng điểm
                txt_output.insert(tk.END, f"[ ĐIỂM GAUSS {idx} ]\n")
                txt_output.insert(tk.END, f" Vị trí: ξ = {xi_g:.5f}, η = {eta_g:.5f}\n")
                txt_output.insert(
                    tk.END, f" Trọng số: ω1 = {omg1:.6f}, ω2 = {omg2:.6f}\n"
                )
                txt_output.insert(tk.END, f" Tích trọng số (w): {w_total:.6f}\n")
                txt_output.insert(tk.END, f" Ma trận Jacobian J:\n {J}\n")
                txt_output.insert(tk.END, f" Định thức det(J) = {detJ:.6f}\n")
                txt_output.insert(tk.END, "-" * 35 + "\n")
                idx += 1

        txt_output.insert(tk.END, f"\n==> DIỆN TÍCH CUỐI CÙNG = {area_total:.6f}\n")
        txt_output.insert(tk.END, "=" * 55 + "\n")

    except Exception as e:
        messagebox.showerror(
            "Lỗi thực thi",
            f"Chi tiết: {e}\n\nLưu ý: Công thức phải dùng dấu '*' (VD: 2*b).",
        )


# ==========================================
# GIAO DIỆN ĐỒ HỌA (UI)
# ==========================================

root = tk.Tk()
root.title("FEM_Bài 1")
root.geometry("1000x750")

# Layout chia trái - phải
main_container = ttk.Frame(root, padding="15")
main_container.pack(fill=tk.BOTH, expand=True)

left_side = ttk.Frame(main_container)
left_side.pack(side=tk.LEFT, fill=tk.Y, padx=10)

right_side = ttk.Frame(main_container)
right_side.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

# --- NHẬP LIỆU (Bên trái) ---
# 1. Cơ bản
f1 = ttk.LabelFrame(left_side, text="Nhập thông tin:", padding=10)
f1.pack(fill=tk.X, pady=5)
ttk.Label(f1, text="MSSV:").grid(row=0, column=0, sticky=tk.W)
entry_mssv = ttk.Entry(f1, width=18)
entry_mssv.grid(row=0, column=1, pady=2)
ttk.Label(f1, text="Số điểm Gauss:").grid(row=1, column=0, sticky=tk.W)
entry_gauss = ttk.Entry(f1, width=18)
entry_gauss.grid(row=1, column=1, pady=2)

# 2. Công thức linh hoạt
f2 = ttk.LabelFrame(left_side, text=" Nhập công thức (dùng a, b): ", padding=10)
f2.pack(fill=tk.X, pady=5)
ttk.Label(f2, text="ξ =").grid(row=0, column=0)
entry_formula_xi = ttk.Entry(f2, width=22)
entry_formula_xi.grid(row=0, column=1, pady=2)
ttk.Label(f2, text="η =").grid(row=1, column=0)
entry_formula_eta = ttk.Entry(f2, width=22)
entry_formula_eta.grid(row=1, column=1, pady=2)

# 3. Tọa độ nút (Để trống hoàn toàn)
f3 = ttk.LabelFrame(left_side, text=" Tọa độ các nút: ", padding=10)
f3.pack(fill=tk.X, pady=5)
entries_coords = []
for i in range(4):
    ttk.Label(f3, text=f"Node {i+1}:").grid(row=i, column=0, pady=3)
    ex = ttk.Entry(f3, width=9)
    ex.grid(row=i, column=1, padx=2)
    ey = ttk.Entry(f3, width=9)
    ey.grid(row=i, column=2, padx=2)
    entries_coords.append((ex, ey))

# Nút thực hiện
btn_run = tk.Button(
    left_side,
    text="Tính toán",
    bg="#009688",
    fg="white",
    font=("Helvetica", 11, "bold"),
    command=solve_problem,
)
btn_run.pack(fill=tk.X, pady=20, ipady=10)

# --- HIỂN THỊ (Bên phải - Chữ trắng nền đen) ---
txt_output = scrolledtext.ScrolledText(
    right_side,
    bg="#1a1a1a",
    fg="#ffffff",
    insertbackground="white",
    font=("Consolas", 10),
)
txt_output.pack(fill=tk.BOTH, expand=True)
txt_output.insert(
    tk.END, "Vui lòng nhập dữ liệu và nhấn RUN ANALYSIS để xem kết quả..."
)

root.mainloop()
