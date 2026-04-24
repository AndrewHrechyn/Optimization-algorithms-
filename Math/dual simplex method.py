# import numpy as np
#
# MAX_MODE = 'MAX'
# MIN_MODE = 'MIN'
#
#
# class SimplexMethod:
#     def __init__(self, c, a, b, mode):
#         self.main_variables_count = a.shape[1]
#         self.restrictions_count = a.shape[0]
#         self.variables_count = self.main_variables_count + \
#             self.restrictions_count
#         self.mode = mode
#
#         self.c = np.concatenate([c, np.zeros((self.restrictions_count + 1))])
#         self.f = np.zeros((self.variables_count + 1))
#         self.basis = [
#             i + self.main_variables_count for i in range(self.restrictions_count)]
#
#         self.init_table(a, b)
#
#     def init_table(self, a, b):
#         self.table = np.zeros(
#             (self.restrictions_count, self.variables_count + 1))
#         for i in range(self.restrictions_count):
#             for j in range(self.main_variables_count):
#                 self.table[i][j] = a[i][j]
#
#             for j in range(self.restrictions_count):
#                 self.table[i][j + self.main_variables_count] = int(i == j)
#                 self.table[i][-1] = b[i]
#
#     def get_negative_b_row(self):
#         row = -1
#         for i, a_row in enumerate(self.table):
#             if a_row[-1] < 0 and (row == -1 or abs(a_row[-1]) > abs(self.table[row][-1])):
#                 row = i
#         return row
#
#     def get_negative_b_column(self, row):
#         column = -1
#
#         for i, aij in enumerate(self.table[row][:-1]):
#             if aij < 0 and (column == -1 or abs(aij) > abs(self.table[row][column])):
#                 column = i
#
#         return column
#
#     def remove_negative_b(self):
#         while True:
#             row = self.get_negative_b_row()
#
#             if row == -1:
#                 return True
#
#             column = self.get_negative_b_column(row)
#
#             if column == -1:
#                 return False
#             self.gauss(row, column)
#             self.calculate_f()
#             print('\nLeaving variable has been removed in row:', row + 1)
#             self.print_table()
#
#     def gauss(self, row, column):
#         self.table[row] /= self.table[row][column]
#         for i in range(self.restrictions_count):
#             if i != row:
#                 self.table[i] -= self.table[row] * self.table[i][column]
#
#         self.basis[row] = column
#
#
#     def calculate_f(self):
#         for i in range(self.variables_count + 1):
#             self.f[i] = -self.c[i]
#
#             for j in range(self.restrictions_count):
#                 self.f[i] += self.c[self.basis[j]] * self.table[j][i]
#
#
#     def get_relations(self, column):
#         q = []
#
#         for i in range(self.restrictions_count):
#             if self.table[i][column] == 0:
#                 q.append(np.inf)
#
#             else:
#                 q_i = self.table[i][-1] / \
#                     self.table[i][column]
#                 q.append(q_i if q_i >= 0 else np.inf)
#
#         return q
#
#     def get_solve(self):
#         y = np.zeros((self.variables_count))
#
#         for i in range(self.restrictions_count):
#             y[self.basis[i]] = self.table[i][-1]
#
#         return y
#
#     # decision
#     def solve(self):
#         print('\nIteration 0')
#         self.calculate_f()
#         self.print_table()
#
#         if not self.remove_negative_b():
#             print('Solve does not exist')
#             return False
#
#         iteration = 1
#
#         while True:
#             self.calculate_f()
#             print('\nIteration', iteration)
#             self.print_table()
#
#             if all(fi >= 0 if self.mode == MAX_MODE else fi <= 0 for fi in self.f[:-1]):
#                 break
#
#             column = (np.argmin if self.mode == MAX_MODE else np.argmax)(
#                 self.f[:-1])
#             q = self.get_relations(column)
#
#             if all(qi == np.inf for qi in q):
#                 print('Solve does not exist')
#                 return False
#
#             self.gauss(np.argmin(q), column)
#             iteration += 1
#
#         return True
#
#
#     def print_table(self):
#         print('     |' + ''.join(['   y%-3d |' % (i + 1)
#               for i in range(self.variables_count)]) + '    b   |')
#
#         for i in range(self.restrictions_count):
#             print('%4s |' % ('y' + str(self.basis[i] + 1)) + ''.join(
#                 [' %6.2f |' % aij for j, aij in enumerate(self.table[i])]))
#
#         print('   F |' + ''.join([' %6.2f |' % aij for aij in self.f]))
#         print('   y |' + ''.join([' %6.2f |' % xi for xi in self.get_solve()]))
#
#     def print_coef(self, ai, i):
#         if ai == 1:
#             return 'y%d' % (i + 1)
#
#         if ai == -1:
#             return '-y%d' % (i + 1)
#
#         return '%.2fy%d' % (ai, i + 1)
#
#     def print_task(self, full=False):
#         print(' + '.join(['%.2fy%d' % (ci, i + 1) for i, ci in enumerate(
#             self.c[:self.main_variables_count]) if ci != 0]), '-> ', self.mode)
#
#         for row in self.table:
#             if full:
#                 print(' + '.join([self.print_coef(ai, i) for i, ai in enumerate(
#                     row[:self.variables_count]) if ai != 0]), '=', row[-1])
#             else:
#                 print(' + '.join([self.print_coef(ai, i) for i, ai in enumerate(
#                     row[:self.main_variables_count]) if ai != 0]), '<=', row[-1])
#
#
#
# def make_dual(a, b, c):
#     return -a.T, -c, b
#
#
# c = np.array([1, -2])  # RHS
# a = np.array([
#     [5, -2],
#     [1, 1],
#     [-3, 1]
# ])
#
# b = np.array([3, 1, 3])
#
# a, b, c = make_dual(a, b, c)
# simplex = SimplexMethod(c, a, b, MIN_MODE)
#
# print("Dual task:")
# simplex.print_task()
# simplex.solve()


import numpy as np

MAX_MODE = 'MAX'
MIN_MODE = 'MIN'


def init_table(a, b, c, main_variables_count, restrictions_count, variables_count):
    table = np.zeros((restrictions_count, variables_count + 1))
    for i in range(restrictions_count):
        for j in range(main_variables_count):
            table[i][j] = a[i][j]

        for j in range(restrictions_count):
            table[i][j + main_variables_count] = int(i == j)
            table[i][-1] = b[i]

    return table


def get_negative_b_row(table):
    row = -1
    for i, a_row in enumerate(table):
        if a_row[-1] < 0 and (row == -1 or abs(a_row[-1]) > abs(table[row][-1])):
            row = i
    return row


def get_negative_b_column(table, row):
    column = -1
    for i, aij in enumerate(table[row][:-1]):
        if aij < 0 and (column == -1 or abs(aij) > abs(table[row][column])):
            column = i
    return column


def gauss(table, row, column, restrictions_count, basis):
    table[row] /= table[row][column]
    for i in range(restrictions_count):
        if i != row:
            table[i] -= table[row] * table[i][column]
    basis[row] = column
    return table, basis


def calculate_f(table, c, basis, variables_count, restrictions_count):
    f = np.zeros((variables_count + 1))
    for i in range(variables_count + 1):
        f[i] = -c[i]
        for j in range(restrictions_count):
            f[i] += c[basis[j]] * table[j][i]
    return f


def remove_negative_b(table, c, basis, variables_count, restrictions_count):
    while True:
        row = get_negative_b_row(table)
        if row == -1:
            return True, table, basis

        column = get_negative_b_column(table, row)
        if column == -1:
            return False, table, basis

        table, basis = gauss(table, row, column, restrictions_count, basis)
        f = calculate_f(table, c, basis, variables_count, restrictions_count)

        # print('\nLeaving variable has been removed in row:', row + 1)
        # print_table(table, f, basis, variables_count, restrictions_count)

    return True, table, basis


def get_relations(table, column, restrictions_count):
    q = []
    for i in range(restrictions_count):
        if table[i][column] == 0:
            q.append(np.inf)
        else:
            q_i = table[i][-1] / table[i][column]
            q.append(q_i if q_i >= 0 else np.inf)
    return q


def get_solve(table, basis, variables_count, restrictions_count):
    y = np.zeros((variables_count))
    for i in range(restrictions_count):
        y[basis[i]] = table[i][-1]
    return y


def print_table(table, f, basis, variables_count, restrictions_count):
    # print('     |' + ''.join(['   y%-3d |' % (i + 1) for i in range(variables_count)]) + '    b   |')
    #
    # for i in range(restrictions_count):
    #     print('%4s |' % ('y' + str(basis[i] + 1)) + ''.join(
    #         [' %6.2f |' % aij for j, aij in enumerate(table[i])]))
    #
    # print('   F |' + ''.join([' %6.2f |' % aij for aij in f]))
    #
    # y = get_solve(table, basis, variables_count, restrictions_count)
    # print('   y |' + ''.join([' %6.2f |' % xi for xi in y]))
    pass


def print_coef(ai, i):
    if ai == 1:
        return 'y%d' % (i + 1)
    if ai == -1:
        return '-y%d' % (i + 1)
    return '%.2fy%d' % (ai, i + 1)


def print_task(c, table, main_variables_count, variables_count, mode, full=False):
    print(' + '.join(['%.2fy%d' % (ci, i + 1) for i, ci in enumerate(
        c[:main_variables_count]) if ci != 0]), '-> ', mode)

    for row in table:
        if full:
            print(' + '.join([print_coef(ai, i) for i, ai in enumerate(
                row[:variables_count]) if ai != 0]), '=', row[-1])
        else:
            print(' + '.join([print_coef(ai, i) for i, ai in enumerate(
                row[:main_variables_count]) if ai != 0]), '<=', row[-1])


def make_dual(a, b, c):
    return -a.T, -c, b


def simplex_method(c, a, b, mode):
    main_variables_count = a.shape[1]
    restrictions_count = a.shape[0]
    variables_count = main_variables_count + restrictions_count

    c_extended = np.concatenate([c, np.zeros((restrictions_count + 1))])

    basis = [i + main_variables_count for i in range(restrictions_count)]

    table = init_table(a, b, c_extended, main_variables_count, restrictions_count, variables_count)

    f = calculate_f(table, c_extended, basis, variables_count, restrictions_count)

    # print('\nIteration 0')
    print_table(table, f, basis, variables_count, restrictions_count)

    success, table, basis = remove_negative_b(table, c_extended, basis, variables_count, restrictions_count)
    if not success:
        print('Solve does not exist')
        return False, None, None

    iteration = 1

    while True:
        f = calculate_f(table, c_extended, basis, variables_count, restrictions_count)
        # print('\nIteration', iteration)
        print_table(table, f, basis, variables_count, restrictions_count)

        if all(fi >= 0 if mode == MAX_MODE else fi <= 0 for fi in f[:-1]):
            break

        column = (np.argmin if mode == MAX_MODE else np.argmax)(f[:-1])
        q = get_relations(table, column, restrictions_count)

        if all(qi == np.inf for qi in q):
            print('Solve does not exist')
            return False, None, None

        table, basis = gauss(table, np.argmin(q), column, restrictions_count, basis)
        iteration += 1

    solution = get_solve(table, basis, variables_count, restrictions_count)
    return True, table, solution


def main():
    # c = np.array([1, -2])  # RHS
    # a = np.array([
    #     [5, -2],
    #     [1, 1],
    #     [-3, 1]
    # ])
    # b = np.array([3, 1, 3])

    c = np.array([-2, 1])
    a = np.array([
        [2, 3],
        [1, 3],
        [3, 1]
    ])
    b = np.array([8, 6, 3])

    a_dual, b_dual, c_dual = make_dual(a, b, c)

    print("Dual task:")
    main_variables_count = a_dual.shape[1]
    restrictions_count = a_dual.shape[0]
    variables_count = main_variables_count + restrictions_count

    table_dual = init_table(a_dual, b_dual, c_dual, main_variables_count, restrictions_count, variables_count)
    print_task(c_dual, table_dual, main_variables_count, variables_count, MIN_MODE)

    success, final_table, solution = simplex_method(c_dual, a_dual, b_dual, MIN_MODE)

    if success:
        # print("\nOptimal solution:")
        # for i, val in enumerate(solution[:main_variables_count]):
        #     if val != 0:
        #         print(f"y{i + 1} = {val:.2f}")

        sol = []

        for i, val in enumerate(solution[:main_variables_count]):
            sol.append(float(val))

        formatted_sol = [f"{v:.1f}".rstrip('0').rstrip('.') + '.' if '.' in f"{v:.1f}" else f"{v:.1f}" for v in sol]

        print(f"\nOptimal solution: [{', '.join(formatted_sol)}]")

        obj_value = sum(c_dual[i] * solution[i] for i in range(main_variables_count))
        print(f"Optimal value: {obj_value:.10f}")


if __name__ == "__main__":
    main()