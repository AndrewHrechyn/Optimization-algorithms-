import sys


def check_balance(supply, demand):
    sumB = sum(demand)
    sumA = sum(supply)

    if sumA > sumB:
        print("Task is closed")
        demand.append(sumA - sumB)
        return False, True
    elif sumA < sumB:
        print("Task is closed")
        supply.append(sumB - sumA)
        return True, False
    else:
        print("Task is open")
        return False, False


def initial_solution_minimum_cost(costs, supply, demand, oldA, oldB):

    matrix = [[True for _ in range(len(demand))] for _ in range(len(supply))]
    used = [[-1 for _ in range(len(demand))] for _ in range(len(supply))]
    supply_copy = supply.copy()
    demand_copy = demand.copy()

    while True:
        i_index = -1
        j_index = -1
        minim = sys.maxsize

        for i in range(oldA):
            for j in range(oldB):
                if matrix[i][j] and costs[i][j] < minim:
                    minim = costs[i][j]
                    i_index = i
                    j_index = j

        if minim == sys.maxsize:
            break

        putIn = min(supply_copy[i_index], demand_copy[j_index])
        supply_copy[i_index] -= putIn
        demand_copy[j_index] -= putIn

        used[i_index][j_index] = putIn

        if supply_copy[i_index] == 0:
            for j in range(oldB):
                matrix[i_index][j] = False

        if demand_copy[j_index] == 0:
            for i in range(oldA):
                matrix[i][j_index] = False

    return used, matrix, supply_copy, demand_copy


def handle_dummy_allocations(costs, used, matrix, supply, demand, oldA, oldB):
    next_round = any(val > 0 for val in supply) or any(val > 0 for val in demand)

    if next_round:
        while True:
            i_index = -1
            j_index = -1
            minim = sys.maxsize

            if oldA < len(supply):
                for i in range(len(demand)):
                    if matrix[oldA][i] and costs[oldA][i] < minim:
                        minim = costs[oldA][i]
                        i_index = oldA
                        j_index = i
            else:
                for i in range(len(supply)):
                    if matrix[i][oldB] and costs[i][oldB] < minim:
                        minim = costs[i][oldB]
                        i_index = i
                        j_index = oldB

            if minim == sys.maxsize:
                break

            putIn = min(supply[i_index], demand[j_index])
            supply[i_index] -= putIn
            demand[j_index] -= putIn

            if putIn > 0:
                used[i_index][j_index] = putIn

            if supply[i_index] == 0:
                for j in range(len(demand)):
                    matrix[i_index][j] = False

            if demand[j_index] == 0:
                for i in range(len(supply)):
                    matrix[i][j_index] = False

    return used


def add_zero_allocations(costs, used, supply, demand):
    count = sum(1 for i in range(len(supply)) for j in range(len(demand)) if used[i][j] != -1)

    while len(supply) + len(demand) - 1 > count:
        minim = 10000000
        i_index = -1
        j_index = -1

        for i in range(len(supply)):
            for j in range(len(demand)):
                if used[i][j] == -1 and costs[i][j] < minim:
                    minim = costs[i][j]
                    i_index = i
                    j_index = j

        used[i_index][j_index] = 0
        count += 1

    return used


def print_allocation_matrix(used, supply, demand):
    print("Matrix (putIn):")
    for i in range(len(supply)):
        row = []
        for j in range(len(demand)):
            if used[i][j] == -1:
                row.append("-")
            else:
                row.append(str(used[i][j]))
        print(' '.join(f"{x:>4}" for x in row))


def calculate_potentials(costs, used, supply, demand):
    u = [sys.maxsize] * len(supply)
    v = [sys.maxsize] * len(demand)
    u[0] = 0

    not_good = True
    while not_good:
        not_good = False
        updated = True

        while updated:
            updated = False
            for i in range(len(supply)):
                for j in range(len(demand)):
                    if used[i][j] != -1:
                        if u[i] == sys.maxsize and v[j] == sys.maxsize:
                            continue

                        if u[i] != sys.maxsize:
                            new_v = costs[i][j] - u[i]
                            if v[j] == sys.maxsize:
                                v[j] = new_v
                                updated = True
                        else:
                            new_u = costs[i][j] - v[j]
                            if u[i] == sys.maxsize:
                                u[i] = new_u
                                updated = True

        for i in range(len(supply)):
            if u[i] == sys.maxsize:
                not_good = True

        for i in range(len(demand)):
            if v[i] == sys.maxsize:
                not_good = True

        if not_good:
            put_x = [i for i in range(len(supply)) if u[i] < 1e6]
            put_y = [i for i in range(len(demand)) if v[i] < 1e6]

            i_index = -1
            j_index = -1
            minim = sys.maxsize

            for x in put_x:
                for j in range(len(demand)):
                    if used[x][j] == -1 and costs[x][j] < minim:
                        minim = costs[x][j]
                        i_index = x
                        j_index = j

            for i in range(len(supply)):
                for y in put_y:
                    if used[i][y] == -1 and costs[i][y] < minim:
                        minim = costs[i][y]
                        i_index = i
                        j_index = y

            for i in range(len(supply)):
                for j in range(len(demand)):
                    if used[i][j] == 0:
                        used[i][j] = -1
                        i = len(supply)
                        break

            used[i_index][j_index] = 0

    return u, v


def check_optimality(costs, u, v, supply, demand):
    correct = True
    delta = 0
    i_index = -1
    j_index = -1

    for i in range(len(supply)):
        for j in range(len(demand)):
            if costs[i][j] < u[i] + v[j]:
                correct = False
                delta_ij = v[j] + u[i] - costs[i][j]
                if delta_ij > delta:
                    delta = delta_ij
                    i_index = i
                    j_index = j

    print("\nu:", end=" ")
    for ui in u:
        print(ui, end=" ")
    print()

    print("v:", end=" ")
    for vi in v:
        print(vi, end=" ")
    print()

    if correct:
        print("Coefficients u and v are correct!")
        return True, -1, -1
    else:
        print("Coefficients u and v are incorrect. Finding a new optimal plan...")
        return False, i_index, j_index


def dfs(x, y, used, visited, path, start_x, start_y, skip, BestPath, supply, demand):
    if x == start_x and y == start_y and len(path) >= 10:
        if len(BestPath) == 0 or len(BestPath) > len(path):
            BestPath.clear()
            BestPath.extend(path)

    if len(path) >= len(BestPath) and len(BestPath) != 0:
        return

    visited[x][y] = True

    for i in range(max(len(demand), len(supply))):
        # Left
        if i > 0:
            valid_left = (x >= 0 and y - i >= 0 and y - i < len(demand))
            if valid_left and ((not visited[x][y - i] and used[x][y - i] != -1) or
                               (x == start_x and y - i == start_y and len(path) >= 8)) and skip != 0:
                path.append(str(x))
                path.append(str(y - i))
                dfs(x, y - i, used, visited, path, start_x, start_y, 1, BestPath, supply, demand)
                path.pop()
                path.pop()

        # Right
        if i > 0:
            valid_right = (x >= 0 and y + i >= 0 and y + i < len(demand))
            if valid_right and ((not visited[x][y + i] and used[x][y + i] != -1) or
                                (x == start_x and y + i == start_y and len(path) >= 8)) and skip != 1:
                path.append(str(x))
                path.append(str(y + i))
                dfs(x, y + i, used, visited, path, start_x, start_y, 0, BestPath, supply, demand)
                path.pop()
                path.pop()

        # Up
        if i > 0:
            valid_up = (x - i >= 0 and x - i < len(supply) and y >= 0 and y < len(demand))
            if valid_up and ((not visited[x - i][y] and used[x - i][y] != -1) or
                             (x - i == start_x and y == start_y and len(path) >= 8)) and skip != 2:
                path.append(str(x - i))
                path.append(str(y))
                dfs(x - i, y, used, visited, path, start_x, start_y, 3, BestPath, supply, demand)
                path.pop()
                path.pop()

        # Down
        if i > 0:
            valid_down = (x + i >= 0 and x + i < len(supply) and y >= 0 and y < len(demand))
            if valid_down and ((not visited[x + i][y] and used[x + i][y] != -1) or
                               (x + i == start_x and y == start_y and len(path) >= 8)) and skip != 3:
                path.append(str(x + i))
                path.append(str(y))
                dfs(x + i, y, used, visited, path, start_x, start_y, 2, BestPath, supply, demand)
                path.pop()
                path.pop()

    visited[x][y] = False


def find_cycle(used, start_x, start_y, supply, demand):
    if used[start_x][start_y] == -1:
        return ""

    visited = [[False for _ in range(len(demand))] for _ in range(len(supply))]
    path = [str(start_x), str(start_y)]
    BestPath = []

    dfs(start_x, start_y, used, visited, path, start_x, start_y, -1, BestPath, supply, demand)

    return ''.join(BestPath)


def find_alternative_cycle(used, start_x, start_y, supply, demand):
    for i in range(len(supply)):
        for j in range(len(demand)):
            if (i != start_x and j != start_y and
                    used[i][j] != -1 and
                    used[start_x][j] != -1 and
                    used[i][start_y] == -1):
                used[i][start_y] = 0
                cycle = f"{start_x}{start_y}{start_x}{j}{i}{j}{i}{start_y}"
                return cycle
    return ""


def relocate_flow_in_cycle(used, cycle, supply, demand):
    if not cycle:
        return False

    minimal = sys.maxsize
    for i in range(2, len(cycle) - 2, 4):
        idx1 = int(cycle[i])
        idx2 = int(cycle[i + 1])
        if idx1 < len(supply) and idx2 < len(demand) and used[idx1][idx2] != -1:
            minimal = min(minimal, used[idx1][idx2])

    already = False
    for i in range(0, len(cycle) - 2, 2):
        idx1 = int(cycle[i])
        idx2 = int(cycle[i + 1])
        if idx1 >= len(supply) or idx2 >= len(demand):
            continue

        if (i // 2) % 2:
            used[idx1][idx2] -= minimal
            if used[idx1][idx2] == 0 and not already:
                used[idx1][idx2] = -1
                already = True
        else:
            used[idx1][idx2] += minimal

    return True


def calculate_total_cost(costs, used, supply, demand):
    total_cost = sum(used[i][j] * costs[i][j] for i in range(len(supply))
                     for j in range(len(demand))
                     if used[i][j] != -1)
    return total_cost


def solve_transportation_problem(costs, supply, demand):
    supply_copy = supply.copy()
    demand_copy = demand.copy()
    costs_copy = [row[:] for row in costs]

    dummy_row, dummy_col = check_balance(supply_copy, demand_copy)

    if dummy_row:
        costs_copy.append([0] * len(demand_copy))
    if dummy_col:
        for i in range(len(supply_copy)):
            costs_copy[i].append(0)

    oldA = len(supply)
    oldB = len(demand)

    used, matrix, supply_copy, demand_copy = initial_solution_minimum_cost(
        costs_copy, supply_copy, demand_copy, oldA, oldB)

    used = handle_dummy_allocations(costs_copy, used, matrix, supply_copy, demand_copy, oldA, oldB)

    used = add_zero_allocations(costs_copy, used, supply_copy, demand_copy)

    print_allocation_matrix(used, supply_copy, demand_copy)

    while True:
        u, v = calculate_potentials(costs_copy, used, supply_copy, demand_copy)

        optimal, start_x, start_y = check_optimality(costs_copy, u, v, supply_copy, demand_copy)

        if optimal:
            break

        used[start_x][start_y] = 0

        print(f"X:{start_x} Y:{start_y} res:{used[start_x][start_y]}")
        print_allocation_matrix(used, supply_copy, demand_copy)

        cycle = find_cycle(used, start_x, start_y, supply_copy, demand_copy)

        if not cycle:
            print("No cycle found, trying alternative approach...")
            cycle = find_alternative_cycle(used, start_x, start_y, supply_copy, demand_copy)

        print("Cycle")
        print(cycle)

        if not cycle:
            print("Failed to find a cycle. Adjusting approach...")
            continue

        if not relocate_flow_in_cycle(used, cycle, supply_copy, demand_copy):
            continue

    total_cost = calculate_total_cost(costs_copy, used, supply_copy, demand_copy)
    print(f"F: {total_cost}")

    return used, total_cost
        #[
        #     [1, 2, 6, 4],   #2.8
        #     [3, 1, 3, 2],
        #     [5, 7, 5, 1]
        # ],
        # [
        #     [3, 7, 1, 5, 4],  #2.17
        #     [7, 5, 8, 6, 3],
        #     [6, 4, 8, 3, 2],
        #     [3, 1, 7, 4, 2]
        # ],
        
        # [40, 30, 20],     # 2.8
        # [30, 5, 45, 70],  #2.17

        # [30, 25, 18, 20],     # 2.8
        # [10, 35, 15, 25, 35],   #2.17

def main():
    #
    # costs = [
    #     #[
    #         [2, 4, 5, 1],   #2.7
    #         [2, 3, 9, 4],
    #         [3, 4, 2, 5]
    #     #],
    # ]
    #
    # supply = [      #vector a
    #     60, 70, 20     #2.7
    # ]
    # demand = [      #vector b
    #     40, 30, 30, 50   #2.7
    # ]

    supply = [85, 75, 125, 65, 170]
    demand = [105, 105, 95, 130, 85]

    costs = [
        [12, 16, 21, 19, 32],
        [4, 4, 9, 5, 24],
        [3, 8, 14, 10, 26],
        [24, 33, 36, 34, 49],
        [9, 25, 30, 20, 31]
    ]

    # supply = [100, 150, 200, 100]
    # demand = [120, 200, 100, 30, 100]
    # costs = [
    #     [7, 5, 6, 9, 5],
    #     [4, 5, 8, 8, 10],
    #     [3, 2, 5, 4, 4],
    #     [9, 11, 10, 8, 11]
    # ]

    # for task in range(len(costs)):
    #
    #     print()
    #     print("-" * 12 + f" Задача номер: {task + 1} " + "-" * 12)
    #     print()

    allocation, total_cost = solve_transportation_problem(costs, supply, demand)

    print("\nFinal solution:")
    for i in range(len(allocation)):
        row = []
        for j in range(len(allocation[0])):
            if allocation[i][j] == -1:
                row.append("-")
            else:
                row.append(str(allocation[i][j]))
        print(' '.join(f"{x:>4}" for x in row))
    print(f"Total cost: {total_cost}")



if __name__ == "__main__":
    main()