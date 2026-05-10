import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import numpy as np
from FEMmodel import FEMModel
from Material import Material
from triangle_element import TriangleElement
from Node import Node

# =========================================================
# FEM 2D TRIANGLE CST SOLVER - IMPROVED UI
# =========================================================

np.set_printoptions(precision=4, suppress=True)

# UI Constants
PADDING = 10
SMALL_PADDING = 5
WINDOW_WIDTH = 1300
WINDOW_HEIGHT = 900


class FEMApp:
    """FEM 2D CST Solver GUI Application with improved usability."""

    def __init__(self, root):
        """Initialize the FEM application."""
        self.root = root
        self.root.title("FEM 2D CST Solver - Plane Stress Analysis")
        self.root.geometry(f"{WINDOW_WIDTH}x{WINDOW_HEIGHT}")
        self.root.minsize(1000, 700)

        self.model = FEMModel()
        self.build_ui()

    def build_ui(self):
        """Build the main UI with tabs."""
        # Main title frame
        title_frame = ttk.Frame(self.root)
        title_frame.pack(fill="x", padx=PADDING, pady=PADDING)

        title_label = ttk.Label(
            title_frame,
            text="FEM 2D CST SOLVER - Constant Strain Triangle Element",
            font=("Arial", 13, "bold"),
        )
        title_label.pack()

        # Notebook for tabs
        notebook = ttk.Notebook(self.root)
        notebook.pack(fill="both", expand=True, padx=PADDING, pady=(0, PADDING))

        # Create all tabs
        self._create_material_tab(notebook)
        self._create_node_tab(notebook)
        self._create_element_tab(notebook)
        self._create_load_tab(notebook)
        self._create_edge_tab(notebook)
        self._create_bc_tab(notebook)
        self._create_solve_tab(notebook)

    def _create_material_tab(self, notebook):
        """Create Material Properties tab."""
        material_tab = ttk.Frame(notebook)
        notebook.add(material_tab, text="📋 Material")

        # Input Frame
        input_frame = ttk.LabelFrame(
            material_tab, text="Material Properties", padding=PADDING
        )
        input_frame.pack(fill="x", padx=PADDING, pady=PADDING)

        # Young's Modulus
        ttk.Label(
            input_frame, text="Young's Modulus (E) [Pa]:", font=("Arial", 10)
        ).grid(row=0, column=0, sticky="w", padx=SMALL_PADDING, pady=SMALL_PADDING)
        self.E_entry = ttk.Entry(input_frame, width=25)
        self.E_entry.grid(
            row=0, column=1, padx=SMALL_PADDING, pady=SMALL_PADDING, sticky="w"
        )
        ttk.Label(input_frame, text="e.g., 210e9", font=("Arial", 8, "italic")).grid(
            row=0, column=2, sticky="w", padx=SMALL_PADDING
        )

        # Poisson's Ratio
        ttk.Label(input_frame, text="Poisson's Ratio (ν):", font=("Arial", 10)).grid(
            row=1, column=0, sticky="w", padx=SMALL_PADDING, pady=SMALL_PADDING
        )
        self.nu_entry = ttk.Entry(input_frame, width=25)
        self.nu_entry.grid(
            row=1, column=1, padx=SMALL_PADDING, pady=SMALL_PADDING, sticky="w"
        )
        ttk.Label(input_frame, text="0 - 0.5", font=("Arial", 8, "italic")).grid(
            row=1, column=2, sticky="w", padx=SMALL_PADDING
        )

        # Thickness
        ttk.Label(input_frame, text="Thickness (t) [m]:", font=("Arial", 10)).grid(
            row=2, column=0, sticky="w", padx=SMALL_PADDING, pady=SMALL_PADDING
        )
        self.t_entry = ttk.Entry(input_frame, width=25)
        self.t_entry.grid(
            row=2, column=1, padx=SMALL_PADDING, pady=SMALL_PADDING, sticky="w"
        )
        ttk.Label(input_frame, text="e.g., 0.015", font=("Arial", 8, "italic")).grid(
            row=2, column=2, sticky="w", padx=SMALL_PADDING
        )

        # Set Material Button
        button_frame = ttk.Frame(material_tab)
        button_frame.pack(fill="x", padx=PADDING, pady=SMALL_PADDING)
        ttk.Button(
            button_frame, text="✓ Set Material", command=self.set_material, width=20
        ).pack(side="left", padx=SMALL_PADDING)

    def _create_node_tab(self, notebook):
        """Create Nodes tab."""
        node_tab = ttk.Frame(notebook)
        notebook.add(node_tab, text="📍 Nodes")

        # Input control frame
        ctrl_frame = ttk.LabelFrame(node_tab, text="Node Definition", padding=PADDING)
        ctrl_frame.pack(fill="x", padx=PADDING, pady=PADDING)

        ttk.Label(ctrl_frame, text="Number of Nodes:", font=("Arial", 10)).pack(
            side="left", padx=SMALL_PADDING
        )
        self.num_nodes_entry = ttk.Entry(ctrl_frame, width=10)
        self.num_nodes_entry.pack(side="left", padx=SMALL_PADDING)
        ttk.Button(
            ctrl_frame, text="Generate Fields", command=self.generate_node_inputs
        ).pack(side="left", padx=SMALL_PADDING)

        # Data frame with headers
        data_frame = ttk.LabelFrame(
            node_tab, text="Node Coordinates [x (m), y (m)]", padding=PADDING
        )
        data_frame.pack(fill="both", expand=True, padx=PADDING, pady=PADDING)

        # Headers
        ttk.Label(data_frame, text="Node #", font=("Arial", 9, "bold")).grid(
            row=0, column=0, padx=SMALL_PADDING, pady=SMALL_PADDING
        )
        ttk.Label(data_frame, text="X [m]", font=("Arial", 9, "bold")).grid(
            row=0, column=1, padx=SMALL_PADDING, pady=SMALL_PADDING
        )
        ttk.Label(data_frame, text="Y [m]", font=("Arial", 9, "bold")).grid(
            row=0, column=2, padx=SMALL_PADDING, pady=SMALL_PADDING
        )

        self.node_frame = ttk.Frame(data_frame)
        self.node_frame.grid(row=1, column=0, columnspan=3, sticky="nsew")

        # Add scrollbar
        scrollbar = ttk.Scrollbar(data_frame)
        scrollbar.grid(row=1, column=3, sticky="ns")

        self.node_entries = []

        # Import button
        btn_frame = ttk.Frame(node_tab)
        btn_frame.pack(fill="x", padx=PADDING, pady=SMALL_PADDING)
        ttk.Button(
            btn_frame, text="✓ Import Nodes", command=self.import_nodes, width=20
        ).pack(side="left", padx=SMALL_PADDING)

    def _create_element_tab(self, notebook):
        """Create Elements tab."""
        elem_tab = ttk.Frame(notebook)
        notebook.add(elem_tab, text="⬠ Elements")

        # Input control frame
        ctrl_frame = ttk.LabelFrame(
            elem_tab, text="Element Definition", padding=PADDING
        )
        ctrl_frame.pack(fill="x", padx=PADDING, pady=PADDING)

        ttk.Label(ctrl_frame, text="Number of Elements:", font=("Arial", 10)).pack(
            side="left", padx=SMALL_PADDING
        )
        self.num_elem_entry = ttk.Entry(ctrl_frame, width=10)
        self.num_elem_entry.pack(side="left", padx=SMALL_PADDING)
        ttk.Button(
            ctrl_frame, text="Generate Fields", command=self.generate_element_inputs
        ).pack(side="left", padx=SMALL_PADDING)

        # Data frame with headers
        data_frame = ttk.LabelFrame(
            elem_tab, text="Element Node Connectivity", padding=PADDING
        )
        data_frame.pack(fill="both", expand=True, padx=PADDING, pady=PADDING)

        # Headers
        ttk.Label(data_frame, text="Elem #", font=("Arial", 9, "bold")).grid(
            row=0, column=0, padx=SMALL_PADDING, pady=SMALL_PADDING
        )
        ttk.Label(data_frame, text="Node i", font=("Arial", 9, "bold")).grid(
            row=0, column=1, padx=SMALL_PADDING, pady=SMALL_PADDING
        )
        ttk.Label(data_frame, text="Node j", font=("Arial", 9, "bold")).grid(
            row=0, column=2, padx=SMALL_PADDING, pady=SMALL_PADDING
        )
        ttk.Label(data_frame, text="Node m", font=("Arial", 9, "bold")).grid(
            row=0, column=3, padx=SMALL_PADDING, pady=SMALL_PADDING
        )

        self.element_frame = ttk.Frame(data_frame)
        self.element_frame.grid(row=1, column=0, columnspan=4, sticky="nsew")

        self.element_entries = []

        # Import button
        btn_frame = ttk.Frame(elem_tab)
        btn_frame.pack(fill="x", padx=PADDING, pady=SMALL_PADDING)
        ttk.Button(
            btn_frame, text="✓ Import Elements", command=self.import_elements, width=20
        ).pack(side="left", padx=SMALL_PADDING)

    def _create_load_tab(self, notebook):
        """Create Nodal Loads tab."""
        load_tab = ttk.Frame(notebook)
        notebook.add(load_tab, text="⬇ Nodal Loads")

        # Input control frame
        ctrl_frame = ttk.LabelFrame(
            load_tab, text="Nodal Load Definition", padding=PADDING
        )
        ctrl_frame.pack(fill="x", padx=PADDING, pady=PADDING)

        ttk.Label(ctrl_frame, text="Number of Loads:", font=("Arial", 10)).pack(
            side="left", padx=SMALL_PADDING
        )
        self.num_load_entry = ttk.Entry(ctrl_frame, width=10)
        self.num_load_entry.pack(side="left", padx=SMALL_PADDING)
        ttk.Button(
            ctrl_frame, text="Generate Fields", command=self.generate_load_inputs
        ).pack(side="left", padx=SMALL_PADDING)

        # Data frame with headers
        data_frame = ttk.LabelFrame(
            load_tab, text="Nodal Forces [Fx, Fy in N]", padding=PADDING
        )
        data_frame.pack(fill="both", expand=True, padx=PADDING, pady=PADDING)

        # Headers
        ttk.Label(data_frame, text="Node", font=("Arial", 9, "bold")).grid(
            row=0, column=0, padx=SMALL_PADDING, pady=SMALL_PADDING
        )
        ttk.Label(data_frame, text="Fx [N]", font=("Arial", 9, "bold")).grid(
            row=0, column=1, padx=SMALL_PADDING, pady=SMALL_PADDING
        )
        ttk.Label(data_frame, text="Fy [N]", font=("Arial", 9, "bold")).grid(
            row=0, column=2, padx=SMALL_PADDING, pady=SMALL_PADDING
        )

        self.load_frame = ttk.Frame(data_frame)
        self.load_frame.grid(row=1, column=0, columnspan=3, sticky="nsew")

        self.load_entries = []

        # Import button
        btn_frame = ttk.Frame(load_tab)
        btn_frame.pack(fill="x", padx=PADDING, pady=SMALL_PADDING)
        ttk.Button(
            btn_frame, text="✓ Import Loads", command=self.import_loads, width=20
        ).pack(side="left", padx=SMALL_PADDING)

    def _create_edge_tab(self, notebook):
        """Create Edge Loads tab."""
        edge_tab = ttk.Frame(notebook)
        notebook.add(edge_tab, text="➡ Edge Loads")

        # Input control frame
        ctrl_frame = ttk.LabelFrame(
            edge_tab, text="Edge Load Definition", padding=PADDING
        )
        ctrl_frame.pack(fill="x", padx=PADDING, pady=PADDING)

        ttk.Label(ctrl_frame, text="Number of Edge Loads:", font=("Arial", 10)).pack(
            side="left", padx=SMALL_PADDING
        )
        self.num_edge_entry = ttk.Entry(ctrl_frame, width=10)
        self.num_edge_entry.pack(side="left", padx=SMALL_PADDING)
        ttk.Button(
            ctrl_frame, text="Generate Fields", command=self.generate_edge_inputs
        ).pack(side="left", padx=SMALL_PADDING)

        # Data frame with headers
        data_frame = ttk.LabelFrame(
            edge_tab, text="Edge Load Parameters", padding=PADDING
        )
        data_frame.pack(fill="both", expand=True, padx=PADDING, pady=PADDING)

        # Headers
        ttk.Label(data_frame, text="Element", font=("Arial", 9, "bold")).grid(
            row=0, column=0, padx=SMALL_PADDING, pady=SMALL_PADDING
        )
        ttk.Label(data_frame, text="Edge", font=("Arial", 9, "bold")).grid(
            row=0, column=1, padx=SMALL_PADDING, pady=SMALL_PADDING
        )
        ttk.Label(data_frame, text="Value [N/m]", font=("Arial", 9, "bold")).grid(
            row=0, column=2, padx=SMALL_PADDING, pady=SMALL_PADDING
        )
        ttk.Label(data_frame, text="Type", font=("Arial", 9, "bold")).grid(
            row=0, column=3, padx=SMALL_PADDING, pady=SMALL_PADDING
        )

        self.edge_frame = ttk.Frame(data_frame)
        self.edge_frame.grid(row=1, column=0, columnspan=4, sticky="nsew")

        self.edge_entries = []

        # Import button
        btn_frame = ttk.Frame(edge_tab)
        btn_frame.pack(fill="x", padx=PADDING, pady=SMALL_PADDING)
        ttk.Button(
            btn_frame,
            text="✓ Import Edge Loads",
            command=self.import_edge_loads,
            width=20,
        ).pack(side="left", padx=SMALL_PADDING)

    def _create_bc_tab(self, notebook):
        """Create Boundary Conditions tab."""
        bc_tab = ttk.Frame(notebook)
        notebook.add(bc_tab, text="🔒 Boundary")

        # Input control frame
        ctrl_frame = ttk.LabelFrame(
            bc_tab, text="Boundary Condition Definition", padding=PADDING
        )
        ctrl_frame.pack(fill="x", padx=PADDING, pady=PADDING)

        ttk.Label(ctrl_frame, text="Number of Constraints:", font=("Arial", 10)).pack(
            side="left", padx=SMALL_PADDING
        )
        self.num_bc_entry = ttk.Entry(ctrl_frame, width=10)
        self.num_bc_entry.pack(side="left", padx=SMALL_PADDING)
        ttk.Button(
            ctrl_frame, text="Generate Fields", command=self.generate_bc_inputs
        ).pack(side="left", padx=SMALL_PADDING)

        # Data frame with headers
        data_frame = ttk.LabelFrame(
            bc_tab, text="Fixed Degrees of Freedom", padding=PADDING
        )
        data_frame.pack(fill="both", expand=True, padx=PADDING, pady=PADDING)

        # Headers
        ttk.Label(data_frame, text="Node", font=("Arial", 9, "bold")).grid(
            row=0, column=0, padx=SMALL_PADDING, pady=SMALL_PADDING
        )
        ttk.Label(data_frame, text="Direction (x/y)", font=("Arial", 9, "bold")).grid(
            row=0, column=1, padx=SMALL_PADDING, pady=SMALL_PADDING
        )

        self.bc_frame = ttk.Frame(data_frame)
        self.bc_frame.grid(row=1, column=0, columnspan=2, sticky="nsew")

        self.bc_entries = []

        # Import button
        btn_frame = ttk.Frame(bc_tab)
        btn_frame.pack(fill="x", padx=PADDING, pady=SMALL_PADDING)
        ttk.Button(
            btn_frame,
            text="✓ Import Constraints",
            command=self.import_constraints,
            width=20,
        ).pack(side="left", padx=SMALL_PADDING)

    def _create_solve_tab(self, notebook):
        """Create Solve and Results tab."""
        solve_tab = ttk.Frame(notebook)
        notebook.add(solve_tab, text="▶ Solve & Results")

        # Control Frame
        ctrl_frame = ttk.LabelFrame(solve_tab, text="Solver Control", padding=PADDING)
        ctrl_frame.pack(fill="x", padx=PADDING, pady=PADDING)

        col1 = ttk.Frame(ctrl_frame)
        col1.pack(side="left", padx=SMALL_PADDING)

        ttk.Button(
            col1,
            text="🧪 AUTO FILL TEST CASE",
            command=self.autofill_test_case,
            width=25,
        ).pack(pady=SMALL_PADDING, fill="x")

        ttk.Button(
            col1, text="▶ RUN FEM ANALYSIS", command=self.solve_model, width=25
        ).pack(pady=SMALL_PADDING, fill="x")

        # Interpolation Frame
        interp_frame = ttk.LabelFrame(
            solve_tab,
            text="Displacement Interpolation at Arbitrary Point",
            padding=PADDING,
        )
        interp_frame.pack(pady=PADDING, fill="x", padx=PADDING)

        ttk.Label(interp_frame, text="Point Coordinates:", font=("Arial", 10)).grid(
            row=0, column=0, padx=SMALL_PADDING, pady=SMALL_PADDING
        )

        ttk.Label(interp_frame, text="X [m]:").grid(
            row=0, column=1, sticky="e", padx=SMALL_PADDING, pady=SMALL_PADDING
        )
        self.xA_entry = ttk.Entry(interp_frame, width=15)
        self.xA_entry.grid(row=0, column=2, padx=SMALL_PADDING, pady=SMALL_PADDING)

        ttk.Label(interp_frame, text="Y [m]:").grid(
            row=0, column=3, sticky="e", padx=SMALL_PADDING, pady=SMALL_PADDING
        )
        self.yA_entry = ttk.Entry(interp_frame, width=15)
        self.yA_entry.grid(row=0, column=4, padx=SMALL_PADDING, pady=SMALL_PADDING)

        # Output Frame
        output_frame = ttk.LabelFrame(
            solve_tab, text="Analysis Results", padding=SMALL_PADDING
        )
        output_frame.pack(fill="both", expand=True, padx=PADDING, pady=PADDING)

        self.output = scrolledtext.ScrolledText(
            output_frame, width=160, height=25, font=("Courier", 8)
        )
        self.output.pack(fill="both", expand=True)

    # =====================================================
    # CALLBACK FUNCTIONS
    # =====================================================

    def set_material(self):
        """Set material properties."""
        try:
            E = float(self.E_entry.get())
            nu = float(self.nu_entry.get())
            t = float(self.t_entry.get())

            self.model.set_material(E, nu, t)
            messagebox.showinfo("✓ Success", "Material properties set successfully!")

        except ValueError:
            messagebox.showerror(
                "❌ Error", "Please enter valid numbers for all material properties"
            )
        except Exception as e:
            messagebox.showerror("❌ Error", str(e))

    def generate_node_inputs(self):
        """Generate input fields for node coordinates."""
        try:
            for widget in self.node_frame.winfo_children():
                widget.destroy()

            self.node_entries = []
            n = int(self.num_nodes_entry.get())

            for i in range(n):
                ttk.Label(self.node_frame, text=f"{i+1}", font=("Arial", 9)).grid(
                    row=i, column=0, padx=SMALL_PADDING, pady=SMALL_PADDING
                )

                ex = ttk.Entry(self.node_frame, width=15)
                ey = ttk.Entry(self.node_frame, width=15)

                ex.grid(row=i, column=1, padx=SMALL_PADDING, pady=SMALL_PADDING)
                ey.grid(row=i, column=2, padx=SMALL_PADDING, pady=SMALL_PADDING)

                self.node_entries.append((ex, ey))
        except ValueError:
            messagebox.showerror("❌ Error", "Please enter a valid number of nodes")

    def import_nodes(self):
        """Import node data from input fields."""
        try:
            for i, (ex, ey) in enumerate(self.node_entries):
                x = float(ex.get())
                y = float(ey.get())
                self.model.add_node(i + 1, x, y)

            messagebox.showinfo(
                "✓ Success", f"✓ Imported {len(self.node_entries)} nodes successfully!"
            )
        except ValueError:
            messagebox.showerror(
                "❌ Error", "Please enter valid numbers for all coordinates"
            )
        except Exception as e:
            messagebox.showerror("❌ Error", str(e))

    def generate_element_inputs(self):
        """Generate input fields for element connectivity."""
        try:
            for widget in self.element_frame.winfo_children():
                widget.destroy()

            self.element_entries = []
            n = int(self.num_elem_entry.get())

            for i in range(n):
                ttk.Label(self.element_frame, text=f"{i+1}", font=("Arial", 9)).grid(
                    row=i, column=0, padx=SMALL_PADDING, pady=SMALL_PADDING
                )

                e1 = ttk.Entry(self.element_frame, width=10)
                e2 = ttk.Entry(self.element_frame, width=10)
                e3 = ttk.Entry(self.element_frame, width=10)

                e1.grid(row=i, column=1, padx=SMALL_PADDING, pady=SMALL_PADDING)
                e2.grid(row=i, column=2, padx=SMALL_PADDING, pady=SMALL_PADDING)
                e3.grid(row=i, column=3, padx=SMALL_PADDING, pady=SMALL_PADDING)

                self.element_entries.append((e1, e2, e3))
        except ValueError:
            messagebox.showerror("❌ Error", "Please enter a valid number of elements")

    def import_elements(self):
        """Import element connectivity from input fields."""
        try:
            for i, (e1, e2, e3) in enumerate(self.element_entries):
                n1 = int(e1.get())
                n2 = int(e2.get())
                n3 = int(e3.get())
                self.model.add_element(i + 1, n1, n2, n3)

            messagebox.showinfo(
                "✓ Success",
                f"✓ Imported {len(self.element_entries)} elements successfully!",
            )
        except ValueError:
            messagebox.showerror(
                "❌ Error", "Please enter valid node numbers for all elements"
            )
        except Exception as e:
            messagebox.showerror("❌ Error", str(e))

    def generate_load_inputs(self):
        """Generate input fields for nodal loads."""
        try:
            for widget in self.load_frame.winfo_children():
                widget.destroy()

            self.load_entries = []
            n = int(self.num_load_entry.get())

            for i in range(n):
                en = ttk.Entry(self.load_frame, width=10)
                ex = ttk.Entry(self.load_frame, width=15)
                ey = ttk.Entry(self.load_frame, width=15)

                en.grid(row=i, column=0, padx=SMALL_PADDING, pady=SMALL_PADDING)
                ex.grid(row=i, column=1, padx=SMALL_PADDING, pady=SMALL_PADDING)
                ey.grid(row=i, column=2, padx=SMALL_PADDING, pady=SMALL_PADDING)

                self.load_entries.append((en, ex, ey))
        except ValueError:
            messagebox.showerror("❌ Error", "Please enter a valid number of loads")

    def import_loads(self):
        """Import nodal load data from input fields."""
        try:
            for en, ex, ey in self.load_entries:
                if en.get().strip():
                    node = int(en.get())
                    fx = float(ex.get())
                    fy = float(ey.get())
                    self.model.add_force(node, fx, fy)

            messagebox.showinfo("✓ Success", "✓ Nodal loads imported successfully!")
        except ValueError:
            messagebox.showerror("❌ Error", "Please enter valid numbers for all loads")
        except Exception as e:
            messagebox.showerror("❌ Error", str(e))

    def generate_edge_inputs(self):
        """Generate input fields for edge loads."""
        try:
            for widget in self.edge_frame.winfo_children():
                widget.destroy()

            self.edge_entries = []
            n = int(self.num_edge_entry.get())

            for i in range(n):
                ee = ttk.Entry(self.edge_frame, width=10)
                eg = ttk.Entry(self.edge_frame, width=10)
                ev = ttk.Entry(self.edge_frame, width=15)
                tc = ttk.Combobox(
                    self.edge_frame,
                    values=["normal", "axial"],
                    width=12,
                    state="readonly",
                )
                tc.set("normal")

                ee.grid(row=i, column=0, padx=SMALL_PADDING, pady=SMALL_PADDING)
                eg.grid(row=i, column=1, padx=SMALL_PADDING, pady=SMALL_PADDING)
                ev.grid(row=i, column=2, padx=SMALL_PADDING, pady=SMALL_PADDING)
                tc.grid(row=i, column=3, padx=SMALL_PADDING, pady=SMALL_PADDING)

                self.edge_entries.append((ee, eg, ev, tc))
        except ValueError:
            messagebox.showerror(
                "❌ Error", "Please enter a valid number of edge loads"
            )

    def import_edge_loads(self):
        """Import edge load data from input fields."""
        try:
            for ee, eg, ev, tc in self.edge_entries:
                if ee.get().strip():
                    elem_id = int(ee.get())
                    edge = eg.get()
                    val = float(ev.get())
                    load_type = tc.get()
                    self.model.add_edge_load(elem_id, edge, val, load_type)

            messagebox.showinfo("✓ Success", "✓ Edge loads imported successfully!")
        except ValueError:
            messagebox.showerror(
                "❌ Error", "Please enter valid numbers for all edge loads"
            )
        except Exception as e:
            messagebox.showerror("❌ Error", str(e))

    def generate_bc_inputs(self):
        """Generate input fields for boundary conditions."""
        try:
            for widget in self.bc_frame.winfo_children():
                widget.destroy()

            self.bc_entries = []
            n = int(self.num_bc_entry.get())

            for i in range(n):
                en = ttk.Entry(self.bc_frame, width=10)
                ed = ttk.Entry(self.bc_frame, width=15)

                en.grid(row=i, column=0, padx=SMALL_PADDING, pady=SMALL_PADDING)
                ed.grid(row=i, column=1, padx=SMALL_PADDING, pady=SMALL_PADDING)

                self.bc_entries.append((en, ed))
        except ValueError:
            messagebox.showerror(
                "❌ Error", "Please enter a valid number of constraints"
            )

    def import_constraints(self):
        """Import boundary condition data from input fields."""
        try:
            for en, ed in self.bc_entries:
                if en.get().strip():
                    node = int(en.get())
                    direction = ed.get().strip().lower()
                    self.model.add_constraint(node, direction)

            messagebox.showinfo(
                "✓ Success", "✓ Boundary conditions imported successfully!"
            )
        except ValueError:
            messagebox.showerror(
                "❌ Error", "Please enter valid values for all constraints"
            )
        except Exception as e:
            messagebox.showerror("❌ Error", str(e))

    def autofill_test_case(self):
        """Auto-fill test case data for quick testing."""
        try:
            self.model = FEMModel()

            # Material
            self.E_entry.delete(0, tk.END)
            self.E_entry.insert(0, "210e9")
            self.nu_entry.delete(0, tk.END)
            self.nu_entry.insert(0, "0.3")
            self.t_entry.delete(0, tk.END)
            self.t_entry.insert(0, "0.015")

            # Interpolation point
            self.xA_entry.delete(0, tk.END)
            self.xA_entry.insert(0, "3.5")
            self.yA_entry.delete(0, tk.END)
            self.yA_entry.insert(0, "3")

            self.set_material()

            # Nodes
            self.num_nodes_entry.delete(0, tk.END)
            self.num_nodes_entry.insert(0, "6")
            self.generate_node_inputs()

            node_data = [(0, 0), (2, 0), (0, 2), (2, 2), (4, 2), (4, 4)]
            for i, (x, y) in enumerate(node_data):
                ex, ey = self.node_entries[i]
                ex.insert(0, str(x))
                ey.insert(0, str(y))
            self.import_nodes()

            # Elements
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

            # Nodal Loads
            self.num_load_entry.delete(0, tk.END)
            self.num_load_entry.insert(0, "0")
            self.generate_load_inputs()
            self.import_loads()

            # Edge Loads
            self.num_edge_entry.delete(0, tk.END)
            self.num_edge_entry.insert(0, "3")
            self.generate_edge_inputs()

            edge_data = [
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

            # Boundary Conditions
            self.num_bc_entry.delete(0, tk.END)
            self.num_bc_entry.insert(0, "7")
            self.generate_bc_inputs()

            bc_data = [
                (1, "x"),
                (1, "y"),
                (2, "y"),
                (3, "x"),
                (3, "y"),
                (5, "y"),
                (6, "x"),
            ]
            for i, (node, direction) in enumerate(bc_data):
                en, ed = self.bc_entries[i]
                en.insert(0, str(node))
                ed.insert(0, direction)
            self.import_constraints()

            messagebox.showinfo(
                "✓ Done",
                "Test case loaded successfully!\n\nClick 'RUN FEM ANALYSIS' to solve.",
            )

        except Exception as e:
            messagebox.showerror("❌ Error", f"Error loading test case:\n{str(e)}")

    def solve_model(self):
        """Run FEM analysis and display results."""
        try:
            self.model.loads = []
            self.model.edge_loads = []
            self.model.constraints = []

            # Material
            E = float(self.E_entry.get())
            nu = float(self.nu_entry.get())
            t = float(self.t_entry.get())
            self.model.set_material(E, nu, t)

            # Nodes
            for i, (ex, ey) in enumerate(self.node_entries):
                x = float(ex.get())
                y = float(ey.get())
                self.model.add_node(i + 1, x, y)

            # Elements
            for i, (e1, e2, e3) in enumerate(self.element_entries):
                n1 = int(e1.get())
                n2 = int(e2.get())
                n3 = int(e3.get())
                self.model.add_element(i + 1, n1, n2, n3)

            # Loads
            for en, ex, ey in self.load_entries:
                if en.get().strip():
                    node = int(en.get())
                    fx = float(ex.get())
                    fy = float(ey.get())
                    self.model.add_force(node, fx, fy)

            # Edge Loads
            for ee, eg, ev, tc in self.edge_entries:
                if ee.get().strip():
                    elem_id = int(ee.get())
                    edge = eg.get()
                    val = float(ev.get())
                    load_type = tc.get()
                    self.model.add_edge_load(elem_id, edge, val, load_type)

            # Constraints
            for en, ed in self.bc_entries:
                if en.get().strip():
                    node = int(en.get())
                    direction = ed.get().strip().lower()
                    self.model.add_constraint(node, direction)

            # Solve
            K_global = self.model.assemble_K()
            F_global = self.model.assemble_F()
            U, R, _, _ = self.model.solve()

            # Display results
            self.output.delete(1.0, tk.END)

            self.output.insert(tk.END, "=" * 80 + "\n")
            self.output.insert(tk.END, "FEM 2D CST ANALYSIS RESULTS\n")
            self.output.insert(tk.END, "=" * 80 + "\n\n")

            # Displacements
            self.output.insert(tk.END, "NODAL DISPLACEMENTS\n")
            self.output.insert(tk.END, "-" * 50 + "\n")
            for i in range(len(self.model.nodes)):
                ux = U[2 * i][0]
                uy = U[2 * i + 1][0]
                self.output.insert(
                    tk.END, f"Node {i+1:3d}: Ux = {ux:12.6e} m,  Uy = {uy:12.6e} m\n"
                )

            # Reactions
            self.output.insert(tk.END, "\nREACTION FORCES\n")
            self.output.insert(tk.END, "-" * 50 + "\n")
            for node, direction in self.model.constraints:
                dof = 2 * node - 2 if direction == "x" else 2 * node - 1
                reaction = R[dof][0]
                self.output.insert(
                    tk.END, f"Node {node:3d} {direction.upper()}: {reaction:12.4f} N\n"
                )

            # Element stresses
            self.output.insert(tk.END, "\nELEMENT STRESSES\n")
            self.output.insert(tk.END, "-" * 50 + "\n")
            for elem_id, elem in self.model.elements.items():
                strain, stress = elem.stress(U)
                sx = float(stress[0, 0])
                sy = float(stress[1, 0])
                txy = float(stress[2, 0])
                von = np.sqrt(sx**2 - sx * sy + sy**2 + 3 * txy**2)
                self.output.insert(tk.END, f"Element {elem_id}:\n")
                self.output.insert(
                    tk.END,
                    f"  σx = {sx:12.4e} Pa,  σy = {sy:12.4e} Pa,  τxy = {txy:12.4e} Pa\n",
                )
                self.output.insert(tk.END, f"  Von-Mises = {von:12.4e} Pa\n\n")

            # Interpolation at point
            xA_str = self.xA_entry.get().strip()
            yA_str = self.yA_entry.get().strip()

            if xA_str and yA_str:
                try:
                    xA = float(xA_str)
                    yA = float(yA_str)
                    elem_id, ux_A, uy_A = self.model.get_displacement_at_point(
                        xA, yA, U
                    )

                    self.output.insert(tk.END, "INTERPOLATED DISPLACEMENT AT POINT\n")
                    self.output.insert(tk.END, "-" * 50 + "\n")
                    if elem_id is not None:
                        self.output.insert(
                            tk.END, f"Point A({xA}, {yA}) is inside Element {elem_id}\n"
                        )
                        self.output.insert(tk.END, f"  Ux = {ux_A:12.6e} m\n")
                        self.output.insert(tk.END, f"  Uy = {uy_A:12.6e} m\n\n")
                    else:
                        self.output.insert(
                            tk.END, f"Point A({xA}, {yA}) is OUTSIDE the model.\n\n"
                        )
                except ValueError:
                    self.output.insert(
                        tk.END, "[ERROR] Point coordinates must be numbers!\n\n"
                    )

            self.output.insert(tk.END, "=" * 80 + "\n")
            self.output.insert(tk.END, "ANALYSIS FINISHED SUCCESSFULLY\n")
            self.output.insert(tk.END, "=" * 80 + "\n")

            self.output.see(tk.END)
            messagebox.showinfo("✓ Success", "FEM analysis completed successfully!")

        except Exception as e:
            messagebox.showerror("❌ Error", f"Error during analysis:\n{str(e)}")
        # =====================================================
        # ELEMENT DATA (STIFFNESS & STRESS/STRAIN)
        # =====================================================
        self.output.insert(tk.END, "ELEMENT DATA: STIFFNESS & STRAIN/STRESS\n")
        self.output.insert(tk.END, "-" * 50 + "\n\n")

        # Dictionary để lưu trữ biến dạng cộng dồn tại nút để tính trung bình
        node_strain_sum = {node_id: np.zeros(3) for node_id in self.model.nodes}
        node_count = {node_id: 0 for node_id in self.model.nodes}

        for elem_id, elem in self.model.elements.items():
            Ke = elem.stiffness_matrix()
            strain, stress = elem.stress(U)  # strain = [eps_x, eps_y, gamma_xy]
            # Tính Strain Z (epsilon_z) cho Plane Stress
            sz = -(nu / E) * (sx + sy)
            # In Ma trận độ cứng phần tử
            self.output.insert(tk.END, f"Element {elem_id} Stiffness Matrix [Ke]:\n")
            self.output.insert(tk.END, f"{Ke}\n")

            # In Biến dạng phần tử (Constant Strain)
            self.output.insert(tk.END, f"Element {elem_id} Constant Strain:\n")
            self.output.insert(
                tk.END,
                f"  εx = {strain[0,0]:.6e}, εy = {strain[1,0]:.6e}, γxy = {strain[2,0]:.6e}\n\n,εz = {sz:12.4e}\n",
            )

            # Lưu dữ liệu để tính biến dạng trung bình tại nút
            for node in elem.nodes:
                node_strain_sum[node.id] += strain.flatten()
                node_count[node.id] += 1

        # Tính và in biến dạng trung bình tại nút
        # --- PHẦN VIẾT THÊM: TENSOR BIẾN DẠNG TẠI NÚT ---
        node_strains = self.calculate_node_strains(U)

        self.output.insert(tk.END, "\nNODAL STRAIN TENSORS (Averaged)\n")
        self.output.insert(tk.END, "-" * 50 + "\n")
        self.output.insert(
            tk.END, f"{'Node':<8} {'eps_x':<15} {'eps_y':<15} {'gamma_xy':<15}\n"
        )

        for node_id, s in node_strains.items():
            ex = float(s[0, 0])
            ey = float(s[1, 0])
            gxy = float(s[2, 0])
            self.output.insert(
                tk.END, f"{node_id:<8} {ex:12.6e}    {ey:12.6e}    {gxy:12.6e}\n"
            )

        # Nếu bạn muốn hiển thị thêm Strain Z tại nút (tương tự như phần trước)
        nu = float(self.nu_entry.get())
        # Lưu ý: eps_z tại nút cần dựa trên ứng suất trung bình tại nút đó
        # hoặc tính trực tiếp từ eps_x, eps_y trung bình: eps_z = -nu/(1-nu) * (ex + ey)
        # (Công thức này dành cho Plane Stress khi tính trực tiếp từ biến dạng phẳng)
        # --------------------------------
        self.output.insert(tk.END, "ELEMENT DATA & NODAL STRAIN TENSORS\n")
        self.output.insert(tk.END, "-" * 50 + "\n\n")

        # Khởi tạo dictionary để lưu trữ tổng biến dạng và số lượng phần tử chia sẻ nút
        # Mảng 4 phần tử: [eps_x, eps_y, eps_xy_tensor, eps_z]
        node_strain_sum = {node_id: np.zeros(4) for node_id in self.model.nodes}
        node_count = {node_id: 0 for node_id in self.model.nodes}

        for elem_id, elem in self.model.elements.items():
            Ke = elem.stiffness_matrix()
            strain, stress = elem.stress(U)

            # strain FEM tính ra là [eps_x, eps_y, gamma_xy]
            ex = float(strain[0, 0])
            ey = float(strain[1, 0])
            gxy = float(strain[2, 0])  # gamma_xy (Engineering shear strain)

            # Chuyển đổi gamma_xy sang epsilon_xy cho Tensor (eps_xy = gamma_xy / 2)
            exy_tensor = gxy / 2.0

            # Tính Epsilon Z cho bài toán ứng suất phẳng
            # eps_z = -nu / (1 - nu) * (eps_x + eps_y)
            ez = (-nu / (1 - nu)) * (ex + ey)

            # In thông tin phần tử
            self.output.insert(
                tk.END, f"Element {elem_id} Stiffness Matrix [Ke] (excerpt):\n"
            )
            self.output.insert(
                tk.END, f"Trích xuất ma trận 3x3 góc trái trên...\n\n"
            )  # Rút gọn để UI không bị quá tải

            self.output.insert(tk.END, f"Element {elem_id} Strains:\n")
            self.output.insert(
                tk.END, f"  εx = {ex:12.6e}, εy = {ey:12.6e}, γxy = {gxy:12.6e}\n"
            )
            self.output.insert(tk.END, f"  εz (Plane Stress) = {ez:12.6e}\n\n")

            # Cộng dồn biến dạng vào các nút thuộc phần tử này
            for node in elem.nodes:
                node_strain_sum[node.id] += np.array([ex, ey, exy_tensor, ez])
                node_count[node.id] += 1

        # Tính và in Tensor biến dạng (3x3) tại từng nút
        self.output.insert(tk.END, "AVERAGED NODAL STRAIN TENSORS (3x3)\n")
        self.output.insert(tk.END, "-" * 50 + "\n")

        for node_id in self.model.nodes:
            if node_count[node_id] > 0:
                # Tính trung bình cộng
                avg_strain = node_strain_sum[node_id] / node_count[node_id]

                # avg_strain = [eps_x, eps_y, eps_xy_tensor, eps_z]
                tensor = np.array(
                    [
                        [avg_strain[0], avg_strain[2], 0.0],
                        [avg_strain[2], avg_strain[1], 0.0],
                        [0.0, 0.0, avg_strain[3]],
                    ]
                )

                self.output.insert(tk.END, f"Node {node_id} Strain Tensor:\n")
                self.output.insert(
                    tk.END,
                    f"[[{tensor[0,0]:12.6e}, {tensor[0,1]:12.6e}, {tensor[0,2]:12.6e}]\n",
                )
                self.output.insert(
                    tk.END,
                    f" [{tensor[1,0]:12.6e}, {tensor[1,1]:12.6e}, {tensor[1,2]:12.6e}]\n",
                )
                self.output.insert(
                    tk.END,
                    f" [{tensor[2,0]:12.6e}, {tensor[2,1]:12.6e}, {tensor[2,2]:12.6e}]]\n\n",
                )

        self.output.see(tk.END)


if __name__ == "__main__":
    root = tk.Tk()
    app = FEMApp(root)
    root.mainloop()
