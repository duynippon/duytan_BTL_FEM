import numpy as np
from Material import Material
from Node import Node
from Triangleelement import TriangleElement


class FEMModel:
    def __init__(self):
        self.nodes = {}
        self.elements = {}
        self.material = None
        self.loads = []
        self.edge_loads = []
        self.constraints = []

    # --- CÁC HÀM ADDER ĐỂ GUI GỌI ĐẾN ---
    def set_material(self, E, nu, t):
        self.material = Material(E, nu, t)

    def add_node(self, node_id, x, y):
        self.nodes[node_id] = Node(node_id, x, y)

    def add_element(self, elem_id, n1, n2, n3):
        nodes = [self.nodes[n1], self.nodes[n2], self.nodes[n3]]
        self.elements[elem_id] = TriangleElement(elem_id, nodes, self.material)

    def add_force(self, node, fx, fy):
        self.loads.append((node, fx, fy))

    def add_edge_load(self, elem_id, edge, val, load_type):
        self.edge_loads.append((elem_id, edge, val, load_type))

    def add_constraint(self, node, direction):
        self.constraints.append((node, direction))

    def assemble_K(self):
        ndof = 2 * len(self.nodes)
        K = np.zeros((ndof, ndof))
        for elem in self.elements.values():
            Ke = elem.stiffness_matrix()
            dof = elem.dof_map()
            for i in range(6):
                for j in range(6):
                    K[dof[i], dof[j]] += Ke[i, j]
        return K

    def assemble_F(self):
        ndof = 2 * len(self.nodes)
        F = np.zeros((ndof, 1))
        for node, fx, fy in self.loads:
            F[2 * node - 2] += fx
            F[2 * node - 1] += fy
        for elem_id, edge, val, load_type in self.edge_loads:
            fe = self.elements[elem_id].edge_load(edge, val, load_type)
            dof = self.elements[elem_id].dof_map()
            for i in range(6):
                F[dof[i]] += fe[i]
        return F

    def solve(self):
        K_global = self.assemble_K()
        F_global = self.assemble_F()
        ndof = 2 * len(self.nodes)
        fixed = []
        for node, direction in self.constraints:
            fixed.append(2 * node - 2 if direction.lower() == "x" else 2 * node - 1)
        free = np.setdiff1d(np.arange(ndof), fixed)
        Uf = np.linalg.solve(K_global[np.ix_(free, free)], F_global[free])
        U = np.zeros((ndof, 1))
        U[free] = Uf
        R = K_global @ U - F_global
        return U, R, K_global, F_global
