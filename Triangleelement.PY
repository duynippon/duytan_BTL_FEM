import numpy as np


class TriangleElement:
    def __init__(self, elem_id, nodes, material):
        self.id = elem_id
        self.nodes = nodes  # Thứ tự nút i, j, m
        self.material = material

    # viet ham ma tran dien tich Ae
    def area(self):
        x1, y1 = self.nodes[0].x, self.nodes[0].y
        x2, y2 = self.nodes[1].x, self.nodes[1].y
        x3, y3 = self.nodes[2].x, self.nodes[2].y
        return 0.5 * abs(x1 * (y2 - y3) + x2 * (y3 - y1) + x3 * (y1 - y2))

    # viet ham ma tran bien dang
    def B_matrix(self):
        x1, y1 = self.nodes[0].x, self.nodes[0].y
        x2, y2 = self.nodes[1].x, self.nodes[1].y
        x3, y3 = self.nodes[2].x, self.nodes[2].y
        A = self.area()
        b = [y2 - y3, y3 - y1, y1 - y2]
        c = [x3 - x2, x1 - x3, x2 - x1]
        B = (1 / (2 * A)) * np.array(
            [
                [b[0], 0, b[1], 0, b[2], 0],
                [0, c[0], 0, c[1], 0, c[2]],
                [c[0], b[0], c[1], b[1], c[2], b[2]],
            ]
        )
        return B

    # giai ma tran K
    def stiffness_matrix(self):
        A = self.area()
        B = self.B_matrix()
        D = self.material.D_matrix()
        return self.material.t * A * (B.T @ D @ B)

    # viet ma tran boolean dof_map de xac dinh dof cua phan tu
    def dof_map(self):
        dof = []
        for node in self.nodes:
            dof.extend([2 * node.id - 2, 2 * node.id - 1])
        return dof

    # Tính ứng suất từ chuyển vị nút tổng thể
    def stress(self, U_global):

        dof = self.dof_map()
        #Ue này có thể giải được    
        Ue = U_global[dof]
        B = self.B_matrix()
        D = self.material.D_matrix()
        strain = B @ Ue
        stress = D @ strain
        return strain, stress

    # check xem diem (x,y) co nam trong phan tu hay khong, neu co tra ve true va tra ve ham so shape function tai diem do
    def is_inside(self, x, y):
        x1, y1 = self.nodes[0].x, self.nodes[0].y
        x2, y2 = self.nodes[1].x, self.nodes[1].y
        x3, y3 = self.nodes[2].x, self.nodes[2].y
        A = self.area()
        N1 = 0.5 * abs(x * (y2 - y3) + x2 * (y3 - y) + x3 * (y - y2)) / A
        N2 = 0.5 * abs(x1 * (y - y3) + x * (y3 - y1) + x3 * (y1 - y)) / A
        N3 = 0.5 * abs(x1 * (y2 - y) + x2 * (y - y1) + x * (y1 - y2)) / A
        return abs(N1 + N2 + N3 - 1.0) < 1e-6, (N1, N2, N3)

    def edge_load(self, local_edge, val, load_type):
        t = self.material.t
        edge_map = {"1-2": (0, 1), "2-3": (1, 2), "3-1": (2, 0)}
        if local_edge not in edge_map:
            return np.zeros((6, 1))
        idx_i, idx_j = edge_map[local_edge]
        node_i, node_j = self.nodes[idx_i], self.nodes[idx_j]
        L = np.sqrt((node_j.x - node_i.x) ** 2 + (node_j.y - node_i.y) ** 2)
        nx, ny = -(node_j.y - node_i.y) / L, (node_j.x - node_i.x) / L
        tx, ty = (node_j.x - node_i.x) / L, (node_j.y - node_i.y) / L
        qx, qy = (val * nx, val * ny) if load_type == "normal" else (val * tx, val * ty)
        fe = np.zeros((6, 1))
        # Phân bổ về 2 nút của cạnh (local index trong phần tử là idx_i và idx_j)
        for i in [idx_i, idx_j]:
            fe[2 * i] += qx * t * L / 2
            fe[2 * i + 1] += qy * t * L / 2
        return fe
