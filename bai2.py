import numpy as np
from numpy.polynomial.legendre import leggauss
import math
import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
from itertools import product

# ==========================================
# HÀM TÍNH TÍCH PHÂN GAUSS
# ==========================================


def calculate():
    try:
        # 1. Lấy dữ liệu từ UI
        dim_str = entry_dim.get().strip()
        if not dim_str:
            raise ValueError("Vui lòng nhập số lớp tích phân!")
        dim = int(dim_str)

        func_str = entry_func.get().strip()
        if not func_str:
            raise ValueError("Vui lòng nhập công thức hàm!")

        n_str = entry_gauss.get().strip()
        if not n_str:
            raise ValueError("Vui lòng nhập số điểm Gauss (n)!")
        n = int(n_str)

        b_str = entry_b.get().strip()
        if not b_str:
            raise ValueError("Vui lòng nhập giá trị cho tham số b!")
        b_val = float(b_str)

        # 2. Lấy cận tích phân
        bounds = []
        for i in range(dim):
            a_s = entries_lower[i].get().strip()
            b_s = entries_upper[i].get().strip()
            if not a_s or not b_s:
                raise ValueError(f"Cận lớp {i+1} đang bị trống!")
            bounds.append((float(a_s), float(b_s)))

        # 3. Lấy bảng điểm và trọng số Gauss chuẩn (n điểm)
        # Ví dụ n=3 sẽ có 3 cặp (xi, wi)
        points, weights = leggauss(n)

        def transform(t, left, right):
            return 0.5 * (right - left) * t + 0.5 * (right + left)

        result = 0
        indices = list(product(range(n), repeat=dim))

        output.delete(1.0, tk.END)
        output.insert(tk.END, "==================================================\n")
        output.insert(tk.END, f" PHÂN TÍCH GAUSS: {n} ĐIỂM (BẬC n={n})\n")
        output.insert(tk.END, f" Tổng số tổ hợp điểm: {len(indices)}\n")
        output.insert(tk.END, "==================================================\n")

        count = 1
        var_names = ["x", "y", "z", "t", "u", "v", "w"]

        calc_env = {
            "np": np,
            "math": math,
            "b": b_val,
            "sin": np.sin,
            "cos": np.cos,
            "sqrt": np.sqrt,
            "pi": np.pi,
        }

        for idx in indices:
            vars_dict = calc_env.copy()
            weight_product = 1
            jacobian_total = 1
            display_info = []

            output.insert(tk.END, f"\n[ TỔ HỢP ĐIỂM {count} ]\n")

            for d in range(dim):
                left, right = bounds[d]

                # idx[d] là chỉ số (0, 1, 2...) của điểm Gauss đang dùng
                pos_idx = idx[d]
                xi_std = points[pos_idx]
                wi_std = weights[pos_idx]

                val = transform(xi_std, left, right)
                var_name = var_names[d]
                vars_dict[var_name] = val

                weight_product *= wi_std
                jacobian_total *= (right - left) / 2

                # Hiển thị rõ: dùng điểm thứ mấy, trọng số thứ mấy
                # (Cộng 1 vào chỉ số để hiển thị từ 1, 2, 3 cho dễ nhìn)
                info = f"Phương {var_name}: Dùng điểm ξ_{pos_idx+1}, trọng số ω_{pos_idx+1} = {wi_std:.6f}"
                output.insert(tk.END, f"  + {info}\n")
                output.insert(tk.END, f"    => Giá trị thực {var_name} = {val:.6f}\n")

            f_val = eval(func_str, {"__builtins__": None}, vars_dict)
            contribution = weight_product * f_val * jacobian_total

            output.insert(tk.END, f"  + Tích các trọng số (W) = {weight_product:.8f}\n")
            output.insert(tk.END, f"  + Giá trị f tại điểm này = {f_val:.8f}\n")
            output.insert(tk.END, f"  => Mức đóng góp = {contribution:.10f}\n")
            output.insert(tk.END, "-" * 45 + "\n")

            result += contribution
            count += 1

        output.insert(tk.END, "\n" + "=" * 50 + "\n")
        output.insert(tk.END, f" KẾT QUẢ CUỐI CÙNG = {result:.12f}\n")
        output.insert(tk.END, "=" * 50 + "\n")

    except Exception as e:
        messagebox.showerror("Lỗi", str(e))


# --- PHẦN GIAO DIỆN GIỮ NGUYÊN NHƯ CŨ ---
def create_bounds():
    try:
        dim = int(entry_dim.get().strip())
        for widget in frame_bounds.winfo_children():
            widget.destroy()
        entries_lower.clear()
        entries_upper.clear()
        var_names = ["x", "y", "z", "t", "u", "v", "w"]
        tk.Label(frame_bounds, text="Biến", font=("Arial", 9, "bold")).grid(
            row=0, column=0, padx=5
        )
        tk.Label(frame_bounds, text="Cận a", font=("Arial", 9, "bold")).grid(
            row=0, column=1, padx=5
        )
        tk.Label(frame_bounds, text="Cận b", font=("Arial", 9, "bold")).grid(
            row=0, column=2, padx=5
        )
        for i in range(dim):
            v_n = var_names[i] if i < len(var_names) else f"v{i+1}"
            tk.Label(frame_bounds, text=f"d{v_n}:").grid(
                row=i + 1, column=0, padx=5, pady=3
            )
            low = ttk.Entry(frame_bounds, width=12)
            low.grid(row=i + 1, column=1, padx=5)
            upp = ttk.Entry(frame_bounds, width=12)
            upp.grid(row=i + 1, column=2, padx=5)
            entries_lower.append(low)
            entries_upper.append(upp)
    except:
        messagebox.showerror("Lỗi", "Nhập số lớp hợp lệ!")


root = tk.Tk()
root.title("FEM_Bài 2")
root.geometry("900x750")
main_frame = tk.Frame(root)
main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
left_p = tk.Frame(main_frame)
left_p.pack(side=tk.LEFT, fill=tk.Y)
right_p = tk.Frame(main_frame)
right_p.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
lf1 = ttk.LabelFrame(left_p, text=" Cấu hình ", padding=10)
lf1.pack(fill=tk.X, pady=5)
tk.Label(lf1, text="Số lớp:").grid(row=0, column=0)
entry_dim = ttk.Entry(lf1, width=10)
entry_dim.grid(row=0, column=1)
tk.Button(lf1, text="Tạo ô cận", command=create_bounds, bg="#4CAF50", fg="white").grid(
    row=0, column=2, padx=5
)
tk.Label(lf1, text="n Gauss:").grid(row=1, column=0)
entry_gauss = ttk.Entry(lf1, width=15)
entry_gauss.grid(row=1, column=1)
tk.Label(lf1, text="Tham số b:").grid(row=2, column=0)
entry_b = ttk.Entry(lf1, width=15)
entry_b.grid(row=2, column=1)
lf2 = ttk.LabelFrame(left_p, text=" Cận ", padding=10)
lf2.pack(fill=tk.X, pady=5)
frame_bounds = tk.Frame(lf2)
frame_bounds.pack()
lf3 = ttk.LabelFrame(left_p, text=" Hàm số ", padding=10)
lf3.pack(fill=tk.X, pady=5)
entry_func = ttk.Entry(lf3, width=40)
entry_func.pack(pady=5)
btn_calc = tk.Button(
    left_p,
    text="🚀 TÍNH TÍCH PHÂN",
    command=calculate,
    bg="#0078D4",
    fg="white",
    font=("Arial", 11, "bold"),
)
btn_calc.pack(fill=tk.X, pady=20, ipady=10)
output = scrolledtext.ScrolledText(
    right_p, bg="#121212", fg="#FFFFFF", font=("Consolas", 10)
)
output.pack(fill=tk.BOTH, expand=True)
entries_lower = []
entries_upper = []
root.mainloop()
