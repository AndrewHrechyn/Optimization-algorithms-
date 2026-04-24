import sys


class Option:
    def __init__(self, matrix, active_rows, active_columns, edges_in_path, global_result, option_string):
        self.matrix = matrix
        self.active_rows = active_rows
        self.active_columns = active_columns
        self.global_result = global_result
        self.edges_in_path = edges_in_path
        self.option_string = option_string.copy() if option_string else []

    @staticmethod
    def check_better_option(current_grade, edges_in_path, options_list, current_option_string):
        for option in options_list:
            if option.global_result < current_grade:
                for i in range(min(len(option.option_string), len(current_option_string))):
                    if option.option_string[i] != current_option_string[i]:
                        return option
        return None

    @staticmethod
    def options_to_string(options):
        return ''.join(map(str, options))


class Salesman:
    path_replacement = False
    options_list = []
    INF = 1000000
    inf = "∞"

    @staticmethod
    def write_message(message):
        print(f"\033[36m{message}\033[0m")

    @staticmethod
    def no_active_cells(active_rows):
        active = 0
        for i in range(len(active_rows)):
            if active_rows[i]:
                active += 1
        return active == 0

    @staticmethod
    def print_matrix_with_left_column(matrix, left_column, active_rows, active_columns):
        print(" " * 5, end="")
        print("\033[31m", end="")
        for j in range(len(matrix[0])):
            if active_columns[j]:
                print(f"{j + 1}".ljust(5), end="")
        print("\033[0m")

        for i in range(len(matrix)):
            if active_rows[i]:
                print("\033[31m", end="")
                print(f"{i + 1}".ljust(4) + " ", end="")
                print("\033[0m", end="")

                for j in range(len(matrix[i])):
                    if active_columns[j]:
                        if matrix[i][j] == Salesman.INF:
                            print(f"{Salesman.inf}".ljust(5), end="")
                        else:
                            print(str(matrix[i][j]).ljust(4) + " ", end="")

                print("\033[32m", end="")
                if left_column[i] < Salesman.INF:
                    print(left_column[i])
                else:
                    print(f"{Salesman.inf}")
                print("\033[0m", end="")

    @staticmethod
    def print_matrix_with_left_column_and_bottom_row_with_sum_element(matrix, left_column, bottom_row,
                                                                      active_rows, active_columns, sum_element=True):
        Salesman.print_matrix_with_left_column(matrix, left_column, active_rows, active_columns)
        print(" " * 5, end="")
        print("\033[33m", end="")

        for i in range(len(bottom_row)):
            if active_columns[i]:
                if bottom_row[i] < Salesman.INF:
                    print(str(bottom_row[i]).ljust(4) + " ", end="")
                else:
                    print(f"{Salesman.inf}".ljust(4) + " ", end="")

        print("\033[0m", end="")

        output_sum = 0
        for i in range(len(left_column)):
            if active_rows[i]:
                output_sum += left_column[i]

        for j in range(len(bottom_row)):
            if active_columns[j]:
                output_sum += bottom_row[j]

        print("\033[34m", end="")
        if output_sum < Salesman.INF:
            print(output_sum)
        else:
            print(f"{Salesman.inf}")
        print("\033[0m", end="")

        return output_sum

    @staticmethod
    def perform_row_reduction(matrix, active_rows, active_columns):
        row_min = [Salesman.INF] * len(matrix)

        for i in range(len(matrix)):
            if active_rows[i]:
                for j in range(len(matrix[i])):
                    if active_columns[j] and matrix[i][j] < row_min[i]:
                        row_min[i] = matrix[i][j]

        Salesman.write_message("Finding mins in rows:")
        Salesman.print_matrix_with_left_column(matrix, row_min, active_rows, active_columns)

        for i in range(len(matrix)):
            if active_rows[i]:
                for j in range(len(matrix[i])):
                    if active_columns[j]:
                        if matrix[i][j] != Salesman.INF:
                            matrix[i][j] -= row_min[i]
                        if matrix[i][j] == Salesman.INF and row_min[i] >= Salesman.INF:
                            matrix[i][j] -= Salesman.INF

        Salesman.write_message("Reduction by rows:")
        Salesman.print_matrix_with_left_column(matrix, row_min, active_rows, active_columns)

        return matrix, row_min

    @staticmethod
    def perform_column_reduction(matrix, row_min, active_rows, active_columns):
        column_min = [Salesman.INF] * len(matrix[0])

        for j in range(len(matrix[0])):
            if active_columns[j]:
                for i in range(len(matrix)):
                    if active_rows[i] and matrix[i][j] < column_min[j]:
                        column_min[j] = matrix[i][j]

        Salesman.write_message("Finding mins in columns:")
        output_sum = Salesman.print_matrix_with_left_column_and_bottom_row_with_sum_element(
            matrix, row_min, column_min, active_rows, active_columns)

        for j in range(len(matrix[0])):
            if active_columns[j]:
                for i in range(len(matrix)):
                    if active_rows[i]:
                        if matrix[i][j] != Salesman.INF:
                            matrix[i][j] -= column_min[j]
                        if matrix[i][j] == Salesman.INF and column_min[j] >= Salesman.INF:
                            matrix[i][j] -= Salesman.INF

        Salesman.write_message("Reduction by columns:")
        output_sum2 = Salesman.print_matrix_with_left_column_and_bottom_row_with_sum_element(
            matrix, row_min, column_min, active_rows, active_columns)

        local_lower_bound = output_sum
        return matrix, local_lower_bound

    @staticmethod
    def perform_full_reduction(matrix, active_rows, active_columns):
        matrix, out_row_min = Salesman.perform_row_reduction(matrix, active_rows, active_columns)
        matrix, local_lower_bound = Salesman.perform_column_reduction(matrix, out_row_min, active_rows, active_columns)
        return matrix, local_lower_bound

    @staticmethod
    def find_grades_for_all_zero_cells(matrix, active_rows, active_columns):
        grades = [[-1 for _ in range(len(matrix[i]))] for i in range(len(matrix))]

        for i in range(len(matrix)):
            if active_rows[i]:
                for j in range(len(matrix[i])):
                    if active_columns[j] and matrix[i][j] == 0:
                        min_in_row = Salesman.INF
                        for k in range(len(matrix[i])):
                            if active_columns[k] and k != j and matrix[i][k] < min_in_row:
                                min_in_row = matrix[i][k]

                        min_in_column = Salesman.INF
                        for m in range(len(matrix)):
                            if active_rows[m] and m != i and matrix[m][j] < min_in_column:
                                min_in_column = matrix[m][j]

                        grades[i][j] = min_in_row + min_in_column

        max_grade = -1
        max_grade_x = 0
        max_grade_y = 0

        for i in range(len(grades)):
            for j in range(len(grades[i])):
                if grades[i][j] > max_grade:
                    max_grade = grades[i][j]
                    max_grade_x = i
                    max_grade_y = j

        return grades, max_grade_x, max_grade_y

    @staticmethod
    def print_matrix_with_zero_cells_grades(matrix, grades, active_rows, active_columns, max_grade_x, max_grade_y):
        Salesman.write_message("Grades for zero cells:")
        print(" " * 5, end="")
        print("\033[31m", end="")

        for j in range(len(matrix[0])):
            if active_columns[j]:
                print(f"{j + 1}".ljust(5), end="")

        print("\033[0m")

        for i in range(len(matrix)):
            if active_rows[i]:
                print("\033[31m", end="")
                print(f"{i + 1}".ljust(4) + " ", end="")
                print("\033[0m", end="")

                for j in range(len(matrix[i])):
                    if active_columns[j]:
                        if matrix[i][j] == Salesman.INF:
                            print(f"{Salesman.inf}".ljust(5), end="")
                        elif matrix[i][j] == 0:
                            print(f"{matrix[i][j]}", end="")
                            print("\033[35m", end="")
                            if grades[i][j] < Salesman.INF:
                                print(f"({grades[i][j]})".ljust(4), end="")
                            else:
                                print(f"({Salesman.inf})".ljust(4), end="")
                            print("\033[0m", end="")
                        else:
                            print(str(matrix[i][j]).ljust(4) + " ", end="")

                print()

        print("\033[32m", end="")
        print(f"Max grade is in cell ({max_grade_x + 1};{max_grade_y + 1}) ")
        print("\033[0m", end="")

    @staticmethod
    def try_exclude_edge(start_vertex, end_vertex, matrix, active_rows, active_columns, current_global_lower_bound):
        print("\033[33m", end="")
        print(f"Possible result in case of excluding edge ({start_vertex + 1}; {end_vertex + 1}):")
        Salesman.write_message(f"Replacing cell ({start_vertex + 1}; {end_vertex + 1}) with {Salesman.inf}")

        test_matrix = [[0 for _ in range(len(matrix[0]))] for _ in range(len(matrix))]

        for i in range(len(test_matrix)):
            if active_rows[i]:
                for j in range(len(test_matrix[i])):
                    if active_columns[j]:
                        test_matrix[i][j] = matrix[i][j]

        test_matrix[start_vertex][end_vertex] = Salesman.INF
        test_matrix, local_lower_bound = Salesman.perform_full_reduction(test_matrix, active_rows, active_columns)
        new_global_lower_bound = current_global_lower_bound + local_lower_bound

        print("\033[32m", end="")
        if local_lower_bound < Salesman.INF:
            print(
                f"Lower bound of result with edge excluding:  {current_global_lower_bound} + {local_lower_bound} =  {new_global_lower_bound}")
        else:
            print(
                f"Lower bound of result with edge excluding:  {current_global_lower_bound} + {Salesman.inf} =  {Salesman.inf}")
        print("\033[0m", end="")

        return test_matrix, new_global_lower_bound

    @staticmethod
    def try_include_edge(start_vertex, end_vertex, matrix, active_rows, active_columns, current_global_lower_bound):
        print("\033[33m", end="")
        print(f"Possible result in case of including edge ({start_vertex + 1}; {end_vertex + 1}):")
        Salesman.write_message(f"Deleteing row # {start_vertex + 1}")
        Salesman.write_message(f"Deleting column # {end_vertex + 1}")
        Salesman.write_message(f"Replacing cell ({end_vertex + 1}; {start_vertex + 1}) with {Salesman.inf}")

        test_matrix = [[0 for _ in range(len(matrix[0]))] for _ in range(len(matrix))]

        for i in range(len(test_matrix)):
            if active_rows[i]:
                for j in range(len(test_matrix[i])):
                    if active_columns[j]:
                        test_matrix[i][j] = matrix[i][j]

        test_active_rows = active_rows.copy()
        test_active_rows[start_vertex] = False

        test_active_columns = active_columns.copy()
        test_active_columns[end_vertex] = False

        test_matrix[end_vertex][start_vertex] = Salesman.INF
        test_matrix, local_lower_bound = Salesman.perform_full_reduction(test_matrix, test_active_rows,
                                                                         test_active_columns)
        new_global_lower_bound = current_global_lower_bound + local_lower_bound

        print("\033[32m", end="")
        if local_lower_bound < Salesman.INF:
            print(
                f"Lower bound of result with edge including:  {current_global_lower_bound} + {local_lower_bound} =  {new_global_lower_bound}")
        else:
            print(
                f"Lower bound of result with edge including:  {current_global_lower_bound} + {Salesman.inf} =  {Salesman.inf}")
        print("\033[0m", end="")

        return test_matrix, new_global_lower_bound, test_active_rows, test_active_columns

    @staticmethod
    def try_two_branches(start_vertex, end_vertex, matrix, active_rows, active_columns, current_global_lower_bound,
                         edges_in_path):
        matrix_with_excluding_edge, new_global_lower_bound_with_edge_excluding = Salesman.try_exclude_edge(
            start_vertex, end_vertex, matrix, active_rows, active_columns, current_global_lower_bound)

        matrix_with_including_edge, new_global_lower_bound_with_edge_including, new_active_rows_with_edge_including, new_active_columns_with_edge_including = Salesman.try_include_edge(
            start_vertex, end_vertex, matrix, active_rows, active_columns, current_global_lower_bound)

        edges_in_path_with_edge_excluding = [[edges_in_path[i][j] for j in range(len(edges_in_path[i]))] for i in
                                             range(len(edges_in_path))]
        edges_in_path_with_edge_including = [[edges_in_path[i][j] for j in range(len(edges_in_path[i]))] for i in
                                             range(len(edges_in_path))]

        edges_in_path_with_edge_including[start_vertex][end_vertex] = True

        option_string = []
        if Salesman.options_list:
            last_option = Salesman.options_list[-1]
            if last_option:
                option_string = last_option.option_string.copy()

        new_option_string_for_edge_excluding = option_string + [0]
        new_option_string_for_edge_including = option_string + [1]

        if new_global_lower_bound_with_edge_excluding < new_global_lower_bound_with_edge_including:
            possible_better_option = Option.check_better_option(
                new_global_lower_bound_with_edge_excluding, edges_in_path, Salesman.options_list,
                new_option_string_for_edge_excluding)

            if possible_better_option is None:
                matrix = matrix_with_excluding_edge
                edges_in_path_with_edge_excluding = edges_in_path
                new_global_lower_bound = new_global_lower_bound_with_edge_excluding
                print("\033[36m", end="")
                print(f"Excluding edge ({start_vertex + 1}; {end_vertex + 1}) from route")
                print("\033[0m", end="")
            else:
                print("\033[41m", end="")
                print(f"Found inefficient deadlock. Returning to {possible_better_option.global_result}")
                print("\033[0m", end="")
                matrix = possible_better_option.matrix
                new_global_lower_bound = possible_better_option.global_result
                active_rows = possible_better_option.active_rows
                active_columns = possible_better_option.active_columns
                edges_in_path = possible_better_option.edges_in_path
                Salesman.options_list.append(possible_better_option)
                Salesman.path_replacement = True
        else:
            possible_better_option = Option.check_better_option(
                new_global_lower_bound_with_edge_including, edges_in_path, Salesman.options_list,
                new_option_string_for_edge_including)

            if possible_better_option is None:
                matrix = matrix_with_including_edge
                new_global_lower_bound = new_global_lower_bound_with_edge_including
                active_rows = new_active_rows_with_edge_including
                active_columns = new_active_columns_with_edge_including
                print("\033[36m", end="")
                print(f"Including edge ({start_vertex + 1}; {end_vertex + 1})")
                print("\033[0m", end="")
                edges_in_path[start_vertex][end_vertex] = True
                edges_in_path_with_edge_including = edges_in_path
            else:
                print("\033[41m", end="")
                print(f"Found inefficient deadlock. Returning to {possible_better_option.global_result}")
                print("\033[0m", end="")
                matrix = possible_better_option.matrix
                new_global_lower_bound = possible_better_option.global_result
                active_rows = possible_better_option.active_rows
                active_columns = possible_better_option.active_columns
                edges_in_path = possible_better_option.edges_in_path
                Salesman.options_list.append(possible_better_option)
                Salesman.path_replacement = True

        if new_global_lower_bound_with_edge_including < new_global_lower_bound_with_edge_excluding:
            Salesman.options_list.append(Option(
                matrix_with_excluding_edge, active_rows, active_columns,
                edges_in_path_with_edge_excluding, new_global_lower_bound_with_edge_excluding,
                new_option_string_for_edge_excluding))
            Salesman.options_list.append(Option(
                matrix_with_including_edge, new_active_rows_with_edge_including,
                new_active_columns_with_edge_including, edges_in_path_with_edge_including,
                new_global_lower_bound_with_edge_including, new_option_string_for_edge_including))
        else:
            Salesman.options_list.append(Option(
                matrix_with_including_edge, new_active_rows_with_edge_including,
                new_active_columns_with_edge_including, edges_in_path_with_edge_including,
                new_global_lower_bound_with_edge_including, new_option_string_for_edge_including))
            Salesman.options_list.append(Option(
                matrix_with_excluding_edge, active_rows, active_columns,
                edges_in_path_with_edge_excluding, new_global_lower_bound_with_edge_excluding,
                new_option_string_for_edge_excluding))

        print("\033[32m", end="")
        print(f"Current new lower bound: {new_global_lower_bound}")
        print("\033[0m", end="")

        return matrix, active_rows, active_columns, new_global_lower_bound, edges_in_path

    @staticmethod
    def solve_problem(matrix):
        Salesman.options_list.clear()
        Salesman.path_replacement = False

        active_rows = [True] * len(matrix)
        active_columns = [True] * len(matrix[0])

        result = 0
        grades = [[-1 for _ in range(len(matrix[0]))] for _ in range(len(matrix))]
        max_grade_x = 0
        max_grade_y = 0

        matrix, result = Salesman.perform_full_reduction(matrix, active_rows, active_columns)

        edges_in_path = [[False for _ in range(len(matrix[0]))] for _ in range(len(matrix))]

        while not Salesman.no_active_cells(active_rows):
            grades, max_grade_x, max_grade_y = Salesman.find_grades_for_all_zero_cells(matrix, active_rows,
                                                                                       active_columns)
            Salesman.print_matrix_with_zero_cells_grades(matrix, grades, active_rows, active_columns, max_grade_x,
                                                         max_grade_y)
            matrix, active_rows, active_columns, result, edges_in_path = Salesman.try_two_branches(
                max_grade_x, max_grade_y, matrix, active_rows, active_columns, result, edges_in_path)

        if not Salesman.path_replacement:
            print("\033[32m", end="")
            print("Selected edges: ")
            print("\033[0m", end="")

            for i in range(len(edges_in_path)):
                for j in range(len(edges_in_path[i])):
                    if edges_in_path[i][j]:
                        print(f"({i + 1}; {j + 1})")

            print("\033[32m", end="")
            print("Path: ")
            print("\033[36m", end="")

            current_vertex = 0
            print(1, end="")

            while True:
                print(" -> ", end="")
                found_next = False
                for i in range(len(edges_in_path[0])):
                    if edges_in_path[current_vertex][i]:
                        print(f"{i + 1}", end="")
                        current_vertex = i
                        found_next = True
                        break
                if current_vertex == 0:
                    break

            print()
            print("\033[0m", end="")

        print("\033[31m", end="")
        print(f"Result: {result}")
        print("\033[0m", end="")


def main():
    matrix180 = [
        [Salesman.INF, 4, 20, 19, 11],
        [7, Salesman.INF, 10, 15, 20],
        [18, 6, Salesman.INF, 10, 19],
        [2, 12, 3, Salesman.INF, 8],
        [6, 7, 2, 13, Salesman.INF]
    ]

    matrix1 = [
        [Salesman.INF, 20, 5, 5, 8],
        [8, Salesman.INF, 9, 12, 18],
        [14, 5, Salesman.INF, 4, 13],
        [13, 13, 18, Salesman.INF, 4],
        [12, 3, 16, 13, Salesman.INF]
    ]

    matrix2 = [
        [Salesman.INF, 7, 10, 18, 1],
        [11, Salesman.INF, 20, 18, 13],
        [13, 7, Salesman.INF, 7, 10],
        [4, 12, 19, Salesman.INF, 4],
        [8, 14, 20, 18, Salesman.INF]
    ]

    matrix3 = [
        [Salesman.INF, 11, 2, 19, 16],
        [11, Salesman.INF, 9, 9, 5],
        [20, 15, Salesman.INF, 5, 8],
        [17, 11, 3, Salesman.INF, 10],
        [11, 9, 11, 5, Salesman.INF]
    ]

    matrix4 = [
        [Salesman.INF, 20, 18, 12, 8],
        [5, Salesman.INF, 14, 7, 11],
        [12, 18, Salesman.INF, 6, 11],
        [11, 17, 11, Salesman.INF, 12],
        [5, 5, 5, 5, Salesman.INF]
    ]

    matrix_var_7 = [
        [Salesman.INF, 5, 12, 13, 5],
        [11, Salesman.INF, 5, 11, 17],
        [11, 10, Salesman.INF, 15, 11],
        [6, 17, 7, Salesman.INF, 13],
        [15, 16, 16, 13, Salesman.INF],
    ]

    matrix20 = [
        [Salesman.INF, 20, 4, 20, 15],
        [3, Salesman.INF, 11, 14, 3],
        [4, 8, Salesman.INF, 14, 2],
        [13, 12, 4, Salesman.INF, 15],
        [12, 16, 5, 20, Salesman.INF],
    ]

    #Мій варіант 7
    # Salesman.solve_problem(matrix_var_7)

    #З чату варіант
    Salesman.solve_problem(matrix3)


if __name__ == "__main__":
    main()