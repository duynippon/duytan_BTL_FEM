import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import numpy as np
from FEMmodel import FEMModel
from Material import Material
from triangle_element import TriangleElement
from Node import Node

# =========================================================
# FEM 2D TRIANGLE CST SOLVER - BACKEND LOGIC FIXED
# =========================================================

np.set_printoptions(precision=4, suppress=True)


# =========================================================
# GUI APPLICATION
# =========================================================


class FEMApp:

    def __init__(self, root):

        self.root = root
        self.root.title("FEM 2D CST Solver")
        self.root.geometry("1200x850")

        self.model = FEMModel()

        self.build_ui()

    # =====================================================
    # BUILD UI
    # =====================================================

    def build_ui(self):

        notebook = ttk.Notebook(self.root)
        notebook.pack(fill="both", expand=True)

        # =====================================================
        # MATERIAL TAB
        # =====================================================

        self.material_tab = ttk.Frame(notebook)
        notebook.add(self.material_tab, text="Material")

        ttk.Label(self.material_tab, text="E (Pa)").grid(
            row=0, column=0, padx=5, pady=5
        )

        self.E_entry = ttk.Entry(self.material_tab)
        self.E_entry.grid(row=0, column=1)

        ttk.Label(self.material_tab, text="nu").grid(row=1, column=0, padx=5, pady=5)

        self.nu_entry = ttk.Entry(self.material_tab)
        self.nu_entry.grid(row=1, column=1)

        ttk.Label(self.material_tab, text="Thickness (m)").grid(
            row=2, column=0, padx=5, pady=5
        )

        self.t_entry = ttk.Entry(self.material_tab)
        self.t_entry.grid(row=2, column=1)

        ttk.Button(
            self.material_tab, text="Set Material", command=self.set_material
        ).grid(row=3, column=0, columnspan=2, pady=10)

        # =====================================================
        # NODE TAB
        # =====================================================

        self.node_tab = ttk.Frame(notebook)
        notebook.add(self.node_tab, text="Nodes")

        ttk.Label(self.node_tab, text="Number of Nodes").grid(row=0, column=0)

        self.num_nodes_entry = ttk.Entry(self.node_tab)
        self.num_nodes_entry.grid(row=0, column=1)

        ttk.Button(
            self.node_tab, text="Generate", command=self.generate_node_inputs
        ).grid(row=0, column=2)

        self.node_frame = ttk.Frame(self.node_tab)
        self.node_frame.grid(row=1, column=0, columnspan=3)

        self.node_entries = []

        # =====================================================
        # ELEMENT TAB
        # =====================================================

        self.element_tab = ttk.Frame(notebook)
        notebook.add(self.element_tab, text="Elements")

        ttk.Label(self.element_tab, text="Number of Elements").grid(row=0, column=0)

        self.num_elem_entry = ttk.Entry(self.element_tab)
        self.num_elem_entry.grid(row=0, column=1)

        ttk.Button(
            self.element_tab, text="Generate", command=self.generate_element_inputs
        ).grid(row=0, column=2)

        self.element_frame = ttk.Frame(self.element_tab)
        self.element_frame.grid(row=1, column=0, columnspan=4)

        self.element_entries = []

        # =====================================================
        # LOAD TAB
        # =====================================================

        self.load_tab = ttk.Frame(notebook)
        notebook.add(self.load_tab, text="Nodal Loads")

        ttk.Label(self.load_tab, text="Number of Loads").grid(row=0, column=0)

        self.num_load_entry = ttk.Entry(self.load_tab)
        self.num_load_entry.grid(row=0, column=1)

        ttk.Button(
            self.load_tab, text="Generate", command=self.generate_load_inputs
        ).grid(row=0, column=2)

        self.load_frame = ttk.Frame(self.load_tab)
        self.load_frame.grid(row=1, column=0, columnspan=4)

        self.load_entries = []

        # =====================================================
        # EDGE LOAD TAB
        # =====================================================

        self.edge_tab = ttk.Frame(notebook)
        notebook.add(self.edge_tab, text="Edge Loads")

        ttk.Label(self.edge_tab, text="Number of Edge Loads").grid(row=0, column=0)

        self.num_edge_entry = ttk.Entry(self.edge_tab)
        self.num_edge_entry.grid(row=0, column=1)

        ttk.Button(
            self.edge_tab, text="Generate", command=self.generate_edge_inputs
        ).grid(row=0, column=2)

        self.edge_frame = ttk.Frame(self.edge_tab)
        self.edge_frame.grid(row=1, column=0, columnspan=5)

        self.edge_entries = []

        # =====================================================
        # BOUNDARY CONDITION TAB
        # =====================================================

        self.bc_tab = ttk.Frame(notebook)
        notebook.add(self.bc_tab, text="Boundary")

        ttk.Label(self.bc_tab, text="Number of Constraints").grid(row=0, column=0)

        self.num_bc_entry = ttk.Entry(self.bc_tab)
        self.num_bc_entry.grid(row=0, column=1)

        ttk.Button(self.bc_tab, text="Generate", command=self.generate_bc_inputs).grid(
            row=0, column=2
        )

        self.bc_frame = ttk.Frame(self.bc_tab)
        self.bc_frame.grid(row=1, column=0, columnspan=3)

        self.bc_entries = []

        # =====================================================
        # SOLVE TAB
        # =====================================================

        self.solve_tab = ttk.Frame(notebook)
        notebook.add(self.solve_tab, text="Solve")

        ttk.Button(
            self.solve_tab, text="AUTO FILL TEST", command=self.autofill_test_case
        ).pack(pady=10)

        ttk.Button(self.solve_tab, text="RUN FEM", command=self.solve_model).pack(
            pady=10
        )

        # === BẮT ĐẦU CHÈN THÊM KHUNG NHẬP ĐIỂM A ===
        self.point_frame = ttk.LabelFrame(
            self.solve_tab, text="Nội suy chuyển vị tại điểm (Interpolation)"
        )
        self.point_frame.pack(pady=5, fill="x", padx=20)

        ttk.Label(self.point_frame, text="x:").grid(row=0, column=0, padx=5, pady=5)
        self.xA_entry = ttk.Entry(self.point_frame, width=15)
        self.xA_entry.grid(row=0, column=1, padx=5, pady=5)

        ttk.Label(self.point_frame, text="y:").grid(row=0, column=2, padx=5, pady=5)
        self.yA_entry = ttk.Entry(self.point_frame, width=15)
        self.yA_entry.grid(row=0, column=3, padx=5, pady=5)

        self.output = scrolledtext.ScrolledText(self.solve_tab, width=140, height=40)

        self.output.pack(fill="both", expand=True)

    # =====================================================
    # AUTO FILL TEST CASE
    # =====================================================

    def autofill_test_case(self):

        # RESET MODEL
        self.model = FEMModel()

        # =====================================================
        # MATERIAL
        # =====================================================

        self.E_entry.delete(0, tk.END)
        self.E_entry.insert(0, "210e9")

        self.nu_entry.delete(0, tk.END)
        self.nu_entry.insert(0, "0.3")

        self.t_entry.delete(0, tk.END)
        self.t_entry.insert(0, "0.015")

        # Tự động điền điểm A(3.5, 3) theo bài tập lớn
        self.xA_entry.delete(0, tk.END)
        self.xA_entry.insert(0, "3.5")
        self.yA_entry.delete(0, tk.END)
        self.yA_entry.insert(0, "3")

        messagebox.showinfo("DONE", "Test Case Loaded Successfully")

        self.set_material()

        # =====================================================
        # NODES
        # =====================================================

        self.num_nodes_entry.delete(0, tk.END)
        self.num_nodes_entry.insert(0, "6")

        self.generate_node_inputs()

        node_data = [(0, 0), (2, 0), (0, 2), (2, 2), (4, 2), (4, 4)]

        for i, (x, y) in enumerate(node_data):

            ex, ey = self.node_entries[i]

            ex.insert(0, str(x))
            ey.insert(0, str(y))

        self.import_nodes()

        # =====================================================
        # ELEMENTS
        # =====================================================

        self.num_elem_entry.delete(0, tk.END)
        self.num_elem_entry.insert(0, "4")

        self.generate_element_inputs()

        elem_data = [(1, 2, 3), (2, 4, 3), (2, 5, 4), (4, 5, 6)]

        for i, (n1, n2, n3) in enumerate(elem_data):

            e1, e2, e3 = self.element_entries[i]

            e1.insert(0, str(n1))
            e2.insert(0, str(n2))
            e3.insert(0, str(n3))

        self.import_elements()

        # =====================================================
        # NODAL LOADS
        # =====================================================

        self.num_load_entry.delete(0, tk.END)
        self.num_load_entry.insert(0, "0")

        self.generate_load_inputs()

        self.import_loads()

        # =====================================================
        # EDGE LOADS
        # =====================================================

        self.num_edge_entry.delete(0, tk.END)
        self.num_edge_entry.insert(0, "3")

        self.generate_edge_inputs()

        edge_data = [
            # (Element, Edge, Value, Type)
            (4, "3-1", 15000, "normal"),
            (4, "2-3", -15000, "normal"),
            (3, "1-2", 15000, "axial"),
        ]

        for i, data in enumerate(edge_data):

            ee, eg, ev, tc = self.edge_entries[i]

            ee.insert(0, str(data[0]))
            eg.insert(0, data[1])
            ev.insert(0, str(data[2]))

            tc.set(data[3])

        self.import_edge_loads()

        # =====================================================
        # BOUNDARY CONDITIONS
        # =====================================================

        self.num_bc_entry.delete(0, tk.END)
        self.num_bc_entry.insert(0, "7")

        self.generate_bc_inputs()

        bc_data = [(1, "x"), (1, "y"), (2, "y"), (3, "x"), (3, "y"), (5, "y"), (6, "x")]

        for i, (node, direction) in enumerate(bc_data):

            en, ed = self.bc_entries[i]

            en.insert(0, str(node))
            ed.insert(0, direction)

        self.import_constraints()

        messagebox.showinfo("DONE", "Test Case Loaded Successfully")

    # =====================================================
    # CALLBACKS
    # =====================================================

    def set_material(self):

        try:

            E = float(self.E_entry.get())
            nu = float(self.nu_entry.get())
            t = float(self.t_entry.get())

            self.model.set_material(E, nu, t)

            messagebox.showinfo("OK", "Material Set Successfully")

        except Exception as e:

            messagebox.showerror("Error", str(e))

    # =====================================================

    def generate_node_inputs(self):

        for widget in self.node_frame.winfo_children():
            widget.destroy()

        self.node_entries = []

        n = int(self.num_nodes_entry.get())

        for i in range(n):

            ttk.Label(self.node_frame, text=f"{i+1}").grid(row=i, column=0)

            ex = ttk.Entry(self.node_frame, width=10)
            ey = ttk.Entry(self.node_frame, width=10)

            ex.grid(row=i, column=1)
            ey.grid(row=i, column=2)

            self.node_entries.append((ex, ey))

        ttk.Button(
            self.node_frame, text="Import Nodes", command=self.import_nodes
        ).grid(row=n, column=0, columnspan=3)

    # =====================================================

    def import_nodes(self):

        try:

            for i, (ex, ey) in enumerate(self.node_entries):

                x = float(ex.get())
                y = float(ey.get())

                self.model.add_node(i + 1, x, y)

            messagebox.showinfo("OK", "Nodes Imported")

        except Exception as e:

            messagebox.showerror("Error", str(e))

    # =====================================================

    def generate_element_inputs(self):

        for widget in self.element_frame.winfo_children():
            widget.destroy()

        self.element_entries = []

        n = int(self.num_elem_entry.get())

        for i in range(n):

            ttk.Label(self.element_frame, text=f"{i+1}").grid(row=i, column=0)

            e1 = ttk.Entry(self.element_frame, width=8)
            e2 = ttk.Entry(self.element_frame, width=8)
            e3 = ttk.Entry(self.element_frame, width=8)

            e1.grid(row=i, column=1)
            e2.grid(row=i, column=2)
            e3.grid(row=i, column=3)

            self.element_entries.append((e1, e2, e3))

        ttk.Button(
            self.element_frame, text="Import Elements", command=self.import_elements
        ).grid(row=n, column=0, columnspan=4)

    # =====================================================

    def import_elements(self):

        try:

            for i, (e1, e2, e3) in enumerate(self.element_entries):

                n1 = int(e1.get())
                n2 = int(e2.get())
                n3 = int(e3.get())

                self.model.add_element(i + 1, n1, n2, n3)

            messagebox.showinfo("OK", "Elements Imported")

        except Exception as e:

            messagebox.showerror("Error", str(e))

    # =====================================================

    def generate_load_inputs(self):

        for widget in self.load_frame.winfo_children():
            widget.destroy()

        self.load_entries = []

        n = int(self.num_load_entry.get())

        for i in range(n):

            en = ttk.Entry(self.load_frame, width=8)
            ex = ttk.Entry(self.load_frame, width=10)
            ey = ttk.Entry(self.load_frame, width=10)

            en.grid(row=i, column=0)
            ex.grid(row=i, column=1)
            ey.grid(row=i, column=2)

            self.load_entries.append((en, ex, ey))

        ttk.Button(
            self.load_frame, text="Import Loads", command=self.import_loads
        ).grid(row=n, column=0, columnspan=3)

    # =====================================================

    def import_loads(self):

        try:

            for en, ex, ey in self.load_entries:

                node = int(en.get())
                fx = float(ex.get())
                fy = float(ey.get())

                self.model.add_force(node, fx, fy)

            messagebox.showinfo("OK", "Loads Imported")

        except Exception as e:

            messagebox.showerror("Error", str(e))

    # =====================================================

    def generate_edge_inputs(self):

        for widget in self.edge_frame.winfo_children():
            widget.destroy()

        self.edge_entries = []

        n = int(self.num_edge_entry.get())

        for i in range(n):

            ee = ttk.Entry(self.edge_frame, width=8)
            eg = ttk.Entry(self.edge_frame, width=8)
            ev = ttk.Entry(self.edge_frame, width=15)

            tc = ttk.Combobox(
                self.edge_frame, values=["normal", "axial"], width=10, state="readonly"
            )

            tc.set("normal")

            ee.grid(row=i, column=0)
            eg.grid(row=i, column=1)
            ev.grid(row=i, column=2)
            tc.grid(row=i, column=3)

            self.edge_entries.append((ee, eg, ev, tc))

        ttk.Button(
            self.edge_frame, text="Import Edge Loads", command=self.import_edge_loads
        ).grid(row=n, column=0, columnspan=4)

    # =====================================================

    def import_edge_loads(self):

        try:

            for ee, eg, ev, tc in self.edge_entries:

                elem_id = int(ee.get())
                edge = eg.get()
                val = float(ev.get())
                load_type = tc.get()

                self.model.add_edge_load(elem_id, edge, val, load_type)

            messagebox.showinfo("OK", "Edge Loads Imported")

        except Exception as e:

            messagebox.showerror("Error", str(e))

    # =====================================================

    def generate_bc_inputs(self):

        for widget in self.bc_frame.winfo_children():
            widget.destroy()

        self.bc_entries = []

        n = int(self.num_bc_entry.get())

        for i in range(n):

            en = ttk.Entry(self.bc_frame, width=8)
            ed = ttk.Entry(self.bc_frame, width=8)

            en.grid(row=i, column=0)
            ed.grid(row=i, column=1)

            self.bc_entries.append((en, ed))

        ttk.Button(
            self.bc_frame, text="Import Constraints", command=self.import_constraints
        ).grid(row=n, column=0, columnspan=2)

    # =====================================================

    def import_constraints(self):

        try:

            for en, ed in self.bc_entries:

                node = int(en.get())
                direction = ed.get().strip().lower()

                self.model.add_constraint(node, direction)

            messagebox.showinfo("OK", "Constraints Imported")

        except Exception as e:

            messagebox.showerror("Error", str(e))

    # =====================================================
    # SOLVE MODEL
    # =====================================================
    def solve_model(self):

        try:

            # =====================================================
            # RESET MODEL
            # =====================================================

            self.model.loads = []
            self.model.edge_loads = []
            self.model.constraints = []

            # =====================================================
            # MATERIAL
            # =====================================================

            E = float(self.E_entry.get())
            nu = float(self.nu_entry.get())
            t = float(self.t_entry.get())

            self.model.set_material(E, nu, t)

            # =====================================================
            # IMPORT NODES
            # =====================================================

            for i, (ex, ey) in enumerate(self.node_entries):

                x = float(ex.get())
                y = float(ey.get())

                self.model.add_node(i + 1, x, y)

            # =====================================================
            # IMPORT ELEMENTS
            # =====================================================

            for i, (e1, e2, e3) in enumerate(self.element_entries):

                n1 = int(e1.get())
                n2 = int(e2.get())
                n3 = int(e3.get())

                self.model.add_element(i + 1, n1, n2, n3)

            # =====================================================
            # IMPORT LOADS
            # =====================================================

            for en, ex, ey in self.load_entries:

                if en.get().strip() != "":

                    node = int(en.get())
                    fx = float(ex.get())
                    fy = float(ey.get())

                    self.model.add_force(node, fx, fy)

            # =====================================================
            # IMPORT EDGE LOADS
            # =====================================================

            for ee, eg, ev, tc in self.edge_entries:

                if ee.get().strip() != "":

                    elem_id = int(ee.get())
                    edge = eg.get()
                    val = float(ev.get())
                    load_type = tc.get()

                    self.model.add_edge_load(elem_id, edge, val, load_type)

            # =====================================================
            # IMPORT CONSTRAINTS
            # =====================================================

            for en, ed in self.bc_entries:

                if en.get().strip() != "":

                    node = int(en.get())
                    direction = ed.get().strip().lower()

                    self.model.add_constraint(node, direction)

            # =====================================================
            # ASSEMBLE
            # =====================================================

            K_global = self.model.assemble_K()
            F_global = self.model.assemble_F()

            # =====================================================
            # SOLVE
            # =====================================================

            U, R, _, _ = self.model.solve()

            # =====================================================
            # CLEAR OUTPUT
            # =====================================================

            self.output.delete(1.0, tk.END)

            self.output.insert(
                tk.END, "====================================================\n"
            )

            self.output.insert(tk.END, "FEM 2D CST RESULTS\n")

            self.output.insert(
                tk.END, "====================================================\n\n"
            )

            # =====================================================
            # ELEMENT STIFFNESS MATRICES
            # =====================================================

            self.output.insert(tk.END, "ELEMENT STIFFNESS MATRICES [Ke]\n\n")

            for elem_id, elem in self.model.elements.items():

                Ke = elem.stiffness_matrix()

                self.output.insert(tk.END, f"Element {elem_id}\n")

                self.output.insert(tk.END, f"{Ke}\n\n")

            # =====================================================
            # GLOBAL STIFFNESS MATRIX
            # =====================================================

            self.output.insert(tk.END, "GLOBAL STIFFNESS MATRIX [K]\n\n")

            self.output.insert(tk.END, f"{K_global}\n\n")

            # =====================================================
            # FORCE VECTOR
            # =====================================================

            self.output.insert(tk.END, "GLOBAL FORCE VECTOR [F]\n\n")

            self.output.insert(tk.END, f"{F_global}\n\n")

            # =====================================================
            # DISPLACEMENT
            # =====================================================

            self.output.insert(tk.END, "NODAL DISPLACEMENTS\n\n")

            for i in range(len(self.model.nodes)):

                ux = U[2 * i][0]
                uy = U[2 * i + 1][0]

                self.output.insert(
                    tk.END, f"Node {i+1}: " f"Ux = {ux:.6e} m, " f"Uy = {uy:.6e} m\n"
                )

            # =====================================================
            # REACTION FORCES
            # =====================================================

            self.output.insert(tk.END, "\nREACTION FORCES\n\n")

            for node, direction in self.model.constraints:

                dof = 2 * node - 2 if direction == "x" else 2 * node - 1

                reaction = R[dof][0]

                self.output.insert(
                    tk.END,
                    f"Node {node} " f"{direction.upper()} : " f"{reaction:.4f} N\n",
                )

            # =====================================================
            # ELEMENT STRESSES
            # =====================================================

            self.output.insert(tk.END, "\nELEMENT STRESSES\n\n")

            for elem_id, elem in self.model.elements.items():

                strain, stress = elem.stress(U)

                sx = float(stress[0, 0])
                sy = float(stress[1, 0])
                txy = float(stress[2, 0])

                von = np.sqrt(sx**2 - sx * sy + sy**2 + 3 * txy**2)

                self.output.insert(tk.END, f"Element {elem_id}\n")

                self.output.insert(tk.END, f"sigma_x = {sx:.4e} Pa\n")

                self.output.insert(tk.END, f"sigma_y = {sy:.4e} Pa\n")

                self.output.insert(tk.END, f"tau_xy = {txy:.4e} Pa\n")

                self.output.insert(tk.END, f"Von-Mises = {von:.4e} Pa\n\n")

            # =====================================================
            # NODAL AVERAGED STRESS
            # =====================================================

            self.output.insert(tk.END, "\nAVERAGED NODAL STRESSES\n\n")

            node_stress_sum = {}
            node_count = {}

            for node_id in self.model.nodes:

                node_stress_sum[node_id] = np.array([0.0, 0.0, 0.0])

                node_count[node_id] = 0

            # -----------------------------------------------------

            for elem in self.model.elements.values():

                strain, stress = elem.stress(U)

                sx = float(stress[0, 0])
                sy = float(stress[1, 0])
                txy = float(stress[2, 0])

                for node in elem.nodes:

                    node_stress_sum[node.id] += np.array([sx, sy, txy])

                    node_count[node.id] += 1

            # -----------------------------------------------------

            for n_id in sorted(self.model.nodes.keys()):

                if node_count[n_id] == 0:
                    continue

                # 1. Tính ứng suất trung bình tại nút (Stress Smoothing)
                avg_s = node_stress_sum[n_id] / node_count[n_id]

                sx = avg_s[0]
                sy = avg_s[1]
                txy = avg_s[2]

                von = np.sqrt(sx**2 - sx * sy + sy**2 + 3 * txy**2)

                # 2. Lấy thông số vật liệu để dùng định luật Hooke
                E = self.model.material.E
                nu = self.model.material.nu

                # 3. Tính tensor biến dạng (Strain) từ ứng suất
                eps_x = (1 / E) * (sx - nu * sy)
                eps_y = (1 / E) * (-nu * sx + sy)
                eps_xy = (1 / E) * (1 + nu) * txy

                # Tính biến dạng theo phương z (eps_z)
                eps_z = (-nu / (1 - nu)) * (eps_x + eps_y)

                # 4. Xuất kết quả ra giao diện UI
                self.output.insert(tk.END, f"Node {n_id}:\n")
                self.output.insert(
                    tk.END, f"  Stress: sx={sx:.4e}, sy={sy:.4e}, txy={txy:.4e} Pa\n"
                )
                self.output.insert(
                    tk.END,
                    f"  Strain: ex={eps_x:.4e}, ey={eps_y:.4e}, exy={eps_xy:.4e}, ez={eps_z:.4e}\n",
                )
                self.output.insert(tk.END, f"  Von-Mises = {von:.4e} Pa\n\n")

                # TÍNH CHUYỂN VỊ TẠI ĐIỂM BẤT KỲ (INPUT TỪ GUI)
                xA_str = self.xA_entry.get().strip()
                yA_str = self.yA_entry.get().strip()

                if xA_str and yA_str:  # Chỉ tính nếu người dùng có nhập số
                    try:
                        xA = float(xA_str)
                        yA = float(yA_str)

                        # Gọi hàm nội suy từ Backend
                        elem_id, ux_A, uy_A = self.model.get_displacement_at_point(
                            xA, yA, U
                        )

                        self.output.insert(
                            tk.END, "\n--- INTERPOLATED DISPLACEMENT ---\n"
                        )
                        if elem_id is not None:
                            self.output.insert(
                                tk.END,
                                f"Point A({xA}, {yA}) is inside Element {elem_id}\n",
                            )
                            self.output.insert(tk.END, f"  Ux = {ux_A:.6e} m\n")
                            self.output.insert(tk.END, f"  Uy = {uy_A:.6e} m\n\n")
                        else:
                            self.output.insert(
                                tk.END, f"Point A({xA}, {yA}) is OUTSIDE the model.\n\n"
                            )
                    except ValueError:
                        self.output.insert(
                            tk.END, "\n[Lỗi] Tọa độ điểm A phải là số!\n\n"
                        )
            # =====================================================
            # END
            # =====================================================

            self.output.insert(
                tk.END, "\n====================================================\n"
            )

            self.output.insert(tk.END, "FINISHED\n")

            self.output.insert(
                tk.END, "====================================================\n"
            )

            self.output.see(tk.END)

        except Exception as e:

            messagebox.showerror("ERROR", f"Lỗi tại solve_model:\n{str(e)}")


if __name__ == "__main__":
    root = tk.Tk()
    app = FEMApp(root)
    root.mainloop()
