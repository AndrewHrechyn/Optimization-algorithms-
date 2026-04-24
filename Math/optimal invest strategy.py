def find_max_in_row(row):
    max_val = 0
    in_column = 0
    for i, val in enumerate(row):
        if val > max_val:
            max_val = val
            in_column = i
    return max_val, in_column

def find_number_in_array(arr, number):
    for i in reversed(range(len(arr))):
        if abs(arr[i] - number) < 1e-2:
            return i
    return -1

def find_project_by_cost(projects, cost):
    target_project = None
    project_number = 0
    target_profit = 0
    for idx, (project_cost, project_profit) in enumerate(projects):
        if project_cost == cost and project_profit >= target_profit:
            target_project = (project_cost, project_profit)
            project_number = idx
    return target_project, project_number

def print_cost_matrix(dp_matrix, sum_profit_on_step, choice_on_step):
    print("    ", end="")
    for k in range(len(dp_matrix)):
        print(f"{k:5}", end="")
    print("f    k")
    for i, row in enumerate(dp_matrix):
        print(f"{i:3}", end="")
        for val in row:
            if val == -1:
                print(f"{'#':5}", end="")
            else:
                print(f"{val:5.2f}", end="")
        print(f"{sum_profit_on_step[i]:5.2f} {choice_on_step[i]}")

def evaluate_max_profit(companies, investments):
    sum_profit_on_step = [[0.0] * (investments + 1) for _ in range(len(companies) + 1)]
    choice_on_step = [[0.0] * (investments + 1) for _ in range(len(companies) + 1)]
    dp_matrix_list = [[[0.0 for _ in range(investments + 1)] for _ in range(investments + 1)] for _ in range(len(companies) + 1)]

    for company_number in reversed(range(len(companies))):
        options_for_company_to_invest = [0.0] * (investments + 1)
        for project_cost, project_profit in companies[company_number]:
            if project_cost <= investments:
                options_for_company_to_invest[project_cost] = max(options_for_company_to_invest[project_cost], project_profit)

        dp_matrix = dp_matrix_list[company_number]
        for cost_left in range(investments + 1):
            for cost_invested in range(investments + 1):
                if cost_invested > cost_left:
                    dp_matrix[cost_left][cost_invested] = -1
                else:
                    dp_matrix[cost_left][cost_invested] = options_for_company_to_invest[cost_invested] + sum_profit_on_step[company_number + 1][cost_left - cost_invested]

        for i in range(investments + 1):
            max_val, in_row = find_max_in_row(dp_matrix[i])
            sum_profit_on_step[company_number][i] = max_val
            choice_on_step[company_number][i] = in_row

    current_sum = sum_profit_on_step[0][investments]

    print("|  Компанія   | Обраний проект  | Ціна | Профіт |")
    print("|-------------|-----------------|------|--------|")

    for company_number in range(len(companies)):
        row_number = find_number_in_array(sum_profit_on_step[company_number], current_sum)
        invested_costs = choice_on_step[company_number][row_number]
        project, project_number = find_project_by_cost(companies[company_number], invested_costs)
        if project:
            print(f"| Компанія #{company_number + 1} | Проект #{project_number + 1}       | {project[0]:<4} | {project[1]:<6} |")
            current_sum -= project[1]
        else:
            print(f"| Компанія #{company_number + 1} | Нема проекту    | -    | -      |")

    print("=" * 60)
    print(f"\033[1;32mМаксимальний можливий профіт: {sum_profit_on_step[0][investments]:.2f}\033[0m")
    print("=" * 60)


def main():

    print("\033 Початок алгоритму \033")

    #7
    # investments = 10
    # companies = [
    #     [(1, 0.3), (4, 0.8), (1, 0.4), (3, 0.9), (5, 1.3)],
    #     [(1, 0.3), (2, 0.4), (3, 1.1), (3, 0.9), (5, 1.3)],
    #     [(3, 0.8), (4, 0.8), (1, 0.4), (4, 1.2), (5, 1.3)],
    # ]

    #test
    investments = 20
    companies = [
        [(4, 15), (8, 27), (12, 39), (16, 60), (20, 71)],
        [(4, 21), (8, 40), (12, 42), (16, 54), (20, 69)],
        [(4, 25), (8, 45), (12, 47), (16, 60), (20, 80)],
        [(4, 19), (8, 39), (12, 52), (16, 82), (20, 90)],
    ]

    evaluate_max_profit(companies, investments)

if __name__ == "__main__":
    main()
