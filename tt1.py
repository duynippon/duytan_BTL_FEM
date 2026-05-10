import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import numpy as np
from FEMmodel import FEMModel


class FEMApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Hệ Thống Phân Tích FEM 2D - CST Solver")
        self.root.geometry("1300x900")
        self.root.configure(bg="#f0f0f0")

        self.model = FEMModel()

        # Cấu hình Style cho UI
        self.style = ttk.Style()
        self.style.theme_use("clam")
        self.style.configure("TFrame", background="#f0f0f0")
        self.style.configure("TLabel", background="#f0f0f0", font=("Segoe UI", 10))
        self.style.configure("TButton", font=("Segoe UI", 10, "bold"))

        self.build_ui()

    def build_ui(self):
        # Chia màn hình thành 2 cột: Trái (Nhập liệu) - Phải (Kết quả)
        main_paned = tk.PanedWindow(
            self.root, orient=tk.HORIZONTAL, bg="#cccccc", sashwidth=4
        )
        main_paned.pack(fill="both", expand=True)

        # --- KHỐI NHẬP LIỆU (Bên trái) ---
        input_container = ttk.Frame(main_paned)
        main_paned.add(input_container, width=450)

        notebook = ttk.Notebook(input_container)
        notebook.pack(fill="both", expand=True, padx=5, pady=5)

        # Các Tab nhập liệu
        self.tab_material = self.create_scrollable_tab(notebook, "Vật Liệu")
        self.tab_nodes = self.create_scrollable_tab(notebook, "Nút (Nodes)")
        self.tab_elements = self.create_scrollable_tab(notebook, "Phần Tử")
        self.tab_bc = self.create_scrollable_tab(notebook, "Ràng Buộc/Tải")

        self.setup_material_ui()
        self.setup_nodes_ui()
        self.setup_elements_ui()
        self.setup_bc_loads_ui()

        # --- KHỐI KẾT QUẢ (Bên phải) ---
        output_container = tk.Frame(main_paned, bg="#1e1e1e")  # Nền đen đậm
        main_paned.add(output_container)

        # Toolbar cho kết quả
        btn_frame = tk.Frame(output_container, bg="#2d2d2d")
        btn_frame.pack(fill="x")

        ttk.Button(
            btn_frame, text="⚡ CHẠY MÔ PHỎNG (RUN)", command=self.solve_model
        ).pack(side="left", padx=10, pady=10)
        ttk.Button(
            btn_frame, text="📋 TEST CASE MẪU", command=self.autofill_test_case
        ).pack(side="left", padx=5)

        # Khu vực nhập điểm nội suy nhanh
        interp_frame = tk.Frame(btn_frame, bg="#2d2d2d")
        interp_frame.pack(side="right", padx=10)
        tk.Label(interp_frame, text="Điểm A(x,y):", fg="white", bg="#2d2d2d").pack(
            side="left"
        )
        self.xA_entry = tk.Entry(
            interp_frame, width=5, bg="#3d3d3d", fg="white", insertbackground="white"
        )
        self.xA_entry.pack(side="left", padx=2)
        self.yA_entry = tk.Entry(
            interp_frame, width=5, bg="#3d3d3d", fg="white", insertbackground="white"
        )
        self.yA_entry.pack(side="left", padx=2)

        # Console hiển thị kết quả (Đen chữ trắng/xanh)
        self.output = scrolledtext.ScrolledText(
            output_container,
            bg="#000000",
            fg="#00FF00",  # Chữ xanh lá kiểu Terminal hoặc thay bằng "white"
            font=("Consolas", 11),
            padx=15,
            pady=15,
            insertbackground="white",
        )
        self.output.pack(fill="both", expand=True)

    def create_scrollable_tab(self, notebook, text):
        frame = ttk.Frame(notebook)
        notebook.add(frame, text=text)
        canvas = tk.Canvas(frame, bg="#f0f0f0", highlightthickness=0)
        scrollbar = ttk.Scrollbar(frame, orient="vertical", command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas)

        scrollable_frame.bind(
            "<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        return scrollable_frame

    # --- SETUP CÁC THÀNH PHẦN NHẬP LIỆU ---
    def setup_material_ui(self):
        f = self.tab_material
        group = ttk.LabelFrame(f, text=" Thông số vật liệu (Plane Stress) ")
        group.pack(fill="x", padx=10, pady=10)

        labels = [
            ("Modun đàn hồi E (Pa):", "210e9"),
            ("Hệ số Poisson nu:", "0.3"),
            ("Độ dày t (m):", "0.01"),
        ]
        self.mat_vars = {}
        for i, (txt, default) in enumerate(labels):
            ttk.Label(group, text=txt).grid(row=i, column=0, sticky="w", padx=5, pady=5)
            ent = ttk.Entry(group)
            ent.insert(0, default)
            ent.grid(row=i, column=1, padx=5, pady=5)
            self.mat_vars[txt] = ent

    def setup_nodes_ui(self):
        f = self.tab_nodes
        top = ttk.Frame(f)
        top.pack(fill="x", pady=5)
        ttk.Label(top, text="Số lượng nút:").pack(side="left", padx=5)
        self.num_nodes_entry = ttk.Entry(top, width=10)
        self.num_nodes_entry.pack(side="left", padx=5)
        ttk.Button(top, text="Tạo bảng", command=self.generate_node_inputs).pack(
            side="left"
        )

        self.node_table_frame = ttk.Frame(f)
        self.node_table_frame.pack(fill="both", expand=True, padx=10)

    def setup_elements_ui(self):
        f = self.tab_elements
        top = ttk.Frame(f)
        top.pack(fill="x", pady=5)
        ttk.Label(top, text="Số phần tử:").pack(side="left", padx=5)
        self.num_elem_entry = ttk.Entry(top, width=10)
        self.num_elem_entry.pack(side="left", padx=5)
        ttk.Button(top, text="Tạo bảng", command=self.generate_element_inputs).pack(
            side="left"
        )

        self.elem_table_frame = ttk.Frame(f)
        self.elem_table_frame.pack(fill="both", expand=True, padx=10)

    def setup_bc_loads_ui(self):
        f = self.tab_bc
        # Chia làm 2 phần: Tải trọng và Ngàm
        load_group = ttk.LabelFrame(f, text=" Tải trọng nút ")
        load_group.pack(fill="x", padx=10, pady=5)
        self.num_load_entry = ttk.Entry(load_group, width=5)
        self.num_load_entry.pack(side="left", padx=5)
        ttk.Button(load_group, text="Thêm tải", command=self.generate_load_inputs).pack(
            side="left"
        )
        self.load_frame = ttk.Frame(load_group)
        self.load_frame.pack(fill="x")

        bc_group = ttk.LabelFrame(f, text=" Điều kiện biên (Ngàm) ")
        bc_group.pack(fill="x", padx=10, pady=5)
        self.num_bc_entry = ttk.Entry(bc_group, width=5)
        self.num_bc_entry.pack(side="left", padx=5)
        ttk.Button(bc_group, text="Thêm ngàm", command=self.generate_bc_inputs).pack(
            side="left"
        )
        self.bc_frame = ttk.Frame(bc_group)
        self.bc_frame.pack(fill="x")

    # --- LOGIC XỬ LÝ (GIỮ NGUYÊN TỪ BẢN CŨ VÀ CẬP NHẬT) ---
    def log(self, message, tag=None):
        self.output.insert(tk.END, message)
        self.output.see(tk.END)

    def solve_model(self):
        try:
            self.output.delete(1.0, tk.END)
            self.log(">>> ĐANG KHỞI CHẠY PHÂN TÍCH FEM...\n", "bold")

            # Reset Model và nạp dữ liệu từ giao diện...
            # (Phần này bạn copy logic từ solve_model cũ của bạn sang)
            # Lưu ý: Thay đổi cách lấy E, nu, t từ self.mat_vars

            self.log("-" * 60 + "\n")
            self.log(" KẾT QUẢ GIẢI HỆ PHƯƠNG TRÌNH\n")
            self.log("-" * 60 + "\n")

            # Ví dụ hiển thị:
            self.log(f"Trạng thái: THÀNH CÔNG\n")

            # Gọi hàm solve của Backend...
            # U, R, K_global, F_global = self.model.solve()

            # Hiển thị các bảng Ke, K, Stress như code cũ của bạn
            # ... (phần log kết quả)

        except Exception as e:
            messagebox.showerror("Lỗi", f"Quá trình giải bị gián đoạn:\n{str(e)}")

    # Thêm các hàm generate_... và import_... tương tự bản cũ nhưng trỏ vào các Frame mới
    # ...
if __name__ == "__main__":
    root = tk.Tk()
    app = FEMApp(root)
    root.mainloop()