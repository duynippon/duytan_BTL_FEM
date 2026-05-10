import numpy as np
np.set_printoptions(precision=4, suppress=True)

class Material:
    def __init__(self, E, nu, t):
        self.E = E
        self.nu = nu
        self.t = t

    def D_matrix(self):
        # Ma trận đàn hồi cho bài toán ứng suất phẳng (Plane Stress)
        D = (self.E / (1 - self.nu**2)) * np.array(
            [[1, self.nu, 0], [self.nu, 1, 0], [0, 0, (1 - self.nu) / 2]]
        )
        return D
