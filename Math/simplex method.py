import numpy as np
import itertools

M = 1e6

def check_b(b):
    for i in b:
        if i < 0:
            raise ValueError("План має бути невідʼємним")

def print_simplex_table(table):
    header = ["Базис", "C_базисні", "b"] + [f"x{j}" for j in range(1, table.shape[1] - 2)]

    print("-" * (len(header) * 12))
    print("{:<10} {:<10} {:<11}".format(header[0], header[1], header[2]), end="")
    for h in header[3:]:
        print(f"{h:<11}", end="")
    print()
    print("-" * (len(header) * 12))

    for row in table:
        print(f"x{int(row[0]):<9} {row[1]:<10.2f} {row[2]:<10.2f}", end=" ")
        for val in row[3:]:
            print(f"{val:<10.2f}", end=" ")
        print()
    print("-" * (len(header) * 12))

def print_solution_vector(basis, solution_size, table):
    x_star = np.zeros(solution_size)
    for i, index in enumerate(basis):
        x_star[index] = table[i, 2]

    return x_star

def find_basis(A):
    m, n = A.shape
    candidate_cols = [j for j in range(n) if np.count_nonzero(A[:, j]) == 1 and np.sum(A[:, j]) == 1]

    for basis_indices in itertools.combinations(candidate_cols, m):
        submatrix = A[:, list(basis_indices)]

        if np.linalg.det(submatrix) != 0:
            sorted_indices = sorted(list(basis_indices), key=lambda idx: np.where(A[:, idx] == 1)[0][0])
            return sorted_indices, []

    return [], candidate_cols

def add_artificial_variables(A, c):
    m, n = A.shape
    basis, candidate_cols = find_basis(A)

    if basis:
        return A, [], basis, c, True  # Базис знайдено, штучні змінні не потрібні

    covered_rows = set()
    for col in candidate_cols:
        row_index = np.where(A[:, col] == 1)[0]
        if len(row_index) == 1:
            covered_rows.add(row_index[0])

    uncovered_rows = [i for i in range(m) if i not in covered_rows]

    artificial_vars = np.zeros((m, len(uncovered_rows)))
    for i, row in enumerate(uncovered_rows):
        artificial_vars[row, i] = 1

    A_extended = np.hstack((A, artificial_vars))

    artificial_indices = list(range(n, n + len(uncovered_rows)))

    initial_basis = find_basis(A_extended)[0]

    new_c = np.zeros(len(c) + len(artificial_indices))
    new_c[:len(c)] = c
    for i in artificial_indices:
        new_c[i] = -M  # Штучні змінні додаються з коефіцієнтом -M

    return A_extended, artificial_indices, initial_basis, new_c, False

def create_simplex_table(A, b, c, basis):
    c_b = c[basis]

    basis = np.array(basis).reshape(-1, 1) + 1
    c_b = c_b.reshape(-1, 1)
    b = b.reshape(-1, 1)
    A_extended = np.hstack((basis, c_b, b, A))

    return A_extended

def simplex_method(table, c, basis, goal):
    m, n = table.shape
    table = table.astype(np.float64)

    while True:
        z_row = np.zeros(n)
        z_row[2] = np.dot(table[:, 1], table[:, 2])
        for j in range(3, n):
            z_row[j] = (np.dot(table[:, 1], table[:, j]) - c[j - 3])

        if all(z >= 0 for z in z_row[3:]) and goal == "max":
            return table, z_row

        if all(z <= 0 for z in z_row[3:]) and goal == "min":
            return table, z_row

        if goal == "max":
            column_index = np.argmin(z_row[3:]) + 3
        else:
            column_index = np.argmax(z_row[3:]) + 3

        column_index_x = column_index - 2

        if all(a <= 0 for a in table[:, column_index]):
            print("Розв'язку немає")
            return None, None

        mark = np.full(m, np.inf)
        for i in range(m):
            if table[i, column_index] > 0:
                mark[i] = table[i, 2] / table[i, column_index]
        min_index_i = np.argmin(mark)
        result = table[min_index_i, column_index]

        new_table = np.copy(table)
        new_table[min_index_i, 0] = column_index_x
        new_table[min_index_i, 1] = c[column_index_x - 1]
        new_table[min_index_i , 2:] = table[min_index_i, 2:] / result
        basis[min_index_i] = column_index_x - 1

        for i in range(m):
            for j in range(2, n):
                if i != min_index_i:
                    new_table[i, j] = table[i, j] - table[min_index_i, j] * (table[i, column_index] / table[min_index_i, column_index])

        table = np.copy(new_table)


if __name__ == "__main__":

    np.set_printoptions(precision=3, suppress=True)

    print("-" * 10 + "Задача 1" + "-" * 10)

    A_1 = np.array([
        [1, 2, -1, 0, 1, 0],  # задача №1.27
        [3, 1, 0, -1, 0, 1],
    ])

    b_1 = np.array([10, 15])

    c_1 = np.array([-2, 3, 0, 0, 0, 0])

    check_b(b_1)

    A, artificial_indices, basis, c, has_artificial_variables = add_artificial_variables(A_1, c_1)

    table = create_simplex_table(A, b_1, c, basis)

    table, z_row = simplex_method(table, c, basis, "max")

    if table is None:
        print("Подальші обчислення не проводяться.")
    else:
        print_simplex_table(table)
        x_star = print_solution_vector(basis, len(c), table)
        f_max = 0

        for i in range(len(c_1)):
            f_max += c_1[i] * x_star[i]

        print(f"F_max = {f_max:.2f}")

        print("Вектор оптимального розв'язку:")
        print("X =", x_star)


    print("-" * 10 + "Задача 2" + "-" * 10)

    A_2 = np.array([
        [1, 1, -1, 0, 0, 0],  # задача №1.23
        [-5, 1, 0, 1, 0, 0],
        [-1, 5, 0, 0, -1, 0],
        [1, 1, 0, 0, 0, 1],
    ])

    b_2 = np.array([1, 0, 0, 6])

    c_2 = np.array([1, 1, 0, 0, 0, 0])

    check_b(b_2)

    A, artificial_indices, basis, c, has_artificial_variables = add_artificial_variables(A_2, c_2)

    table = create_simplex_table(A, b_2, c, basis)

    table, z_row = simplex_method(table, c, basis, "max")

    if table is None:
        print("Подальші обчислення не проводяться.")
    else:
        print_simplex_table(table)
        x_star = print_solution_vector(basis, len(c), table)
        f_max = 0

        for i in range(len(c_2)):
            f_max += c_2[i] * x_star[i]

        print(f"F_max = {f_max:.2f}")

        print("Вектор оптимального розв'язку:")
        print("X =", x_star)


    print("-" * 10 + "Задача 3" + "-" * 10)

    A_3 = np.array([
        [5, -2],
        [-1, 1],
        [1, 1],
    ])

    b_3 = np.array([7, 5, 6])

    c_3 = np.array([1, 1])

    check_b(b_3)

    A, artificial_indices, basis, c, has_artificial_variables = add_artificial_variables(A_3, c_3)

    table = create_simplex_table(A, b_3, c, basis)

    table, z_row = simplex_method(table, c, basis, "max")

    if table is None:
        print("Подальші обчислення не проводяться.")
    else:
        print_simplex_table(table)

        x_star = print_solution_vector(basis, len(c), table)
        f_max = 0

        for i in range(len(c_3)):
            f_max += c_3[i] * x_star[i]

        print(f"F_max = {f_max:.2f}")

        print("Вектор оптимального розв'язку:")
        print("X =", x_star)


    print("-" * 10 + "Задача 4" + "-" * 10)

    A_4 = np.array([
        [2, 1, 1, 0, 0, 0],
        [1, 1, 0, 1, 0, 0],
        [-3, 2, 0, 0, -1, -1]
    ])

    b_4 = np.array([8, 6, 3])

    c_4 = np.array([2, -1, 0, 0, 0, 0])

    check_b(b_4)

    A, artificial_indices, basis, c, has_artificial_variables = add_artificial_variables(A_4, c_4)

    table = create_simplex_table(A, b_4, c, basis)

    table, z_row = simplex_method(table, c, basis, "max")

    if table is None:
        print("Подальші обчислення не проводяться.")
    else:
        print_simplex_table(table)

        x_star = print_solution_vector(basis, len(c), table)
        f_max = 0

        for i in range(len(c_4)):
            f_max += c_4[i] * x_star[i]

        print(f"F_max = {f_max:.2f}")

        print("Вектор оптимального розв'язку:")
        print("X =", x_star)


    print("-" * 10 + "Задача 5" + "-" * 10)

    A_5 = np.array([
        [5, -2, 1, 0, 0, 0],
        [1, 1, 0, -1, 0, 1],
        [-3, 1, 0, 0, 1, 0]
    ])

    b_5 = np.array([3, 1, 3])

    c_5 = np.array([1, -2, 0, 0, 0, 0])

    check_b(b_5)

    A, artificial_indices, basis, c, has_artificial_variables = add_artificial_variables(A_5, c_5)

    table = create_simplex_table(A, b_5, c, basis)

    table, z_row = simplex_method(table, c, basis, "max")

    if table is None:
        print("Подальші обчислення не проводяться.")
    else:
        print_simplex_table(table)

        x_star = print_solution_vector(basis, len(c), table)
        f_max = 0

        for i in range(len(c_5)):
            f_max += c_5[i] * x_star[i]

        print(f"F_max = {f_max:.2f}")

        print("Вектор оптимального розв'язку:")
        print("X =", x_star)


    print("-" * 10 + "Задача 6" + "-" * 10)

    A_6 = np.array([
        [3, -2, -1, 0, 1, 0],
        [1, 1, 0, -1, 0, 1]
    ])

    b_6 = np.array([-6, 3])

    c_6 = np.array([2, 2, 0, 0, 0, 0])

    check_b(b_6)

    A, artificial_indices, basis, c, has_artificial_variables = add_artificial_variables(A_6, c_6)

    table = create_simplex_table(A, b_6, c, basis)

    table, z_row = simplex_method(table, c, basis, "max")

    if table is None:
        print("Подальші обчислення не проводяться.")
    else:
        print_simplex_table(table)

        x_star = print_solution_vector(basis, len(c), table)
        f_max = 0

        for i in range(len(c_6)):
            f_max += c_6[i] * x_star[i]

        print(f"F_max = {f_max:.2f}")

        print("Вектор оптимального розв'язку:")
        print("X =", x_star)

