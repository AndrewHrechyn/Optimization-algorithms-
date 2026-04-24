import numpy as np
import scipy.optimize

def f(x1, x2):
    # return (x1 ** 2) / 2 + 2 / 3 * (x2 ** 2) - 4 * x1 + 7  # Лекційна
    return x1 ** 2 + x2 ** 2 - x1 - 8 * x2               # Мій варіант

def scan_data():
    var = int(input("Обери варіант (1 - мій варіант, 2 - лекційний): "))
    if var == 1:
        A = [
            [1, 1],
            [0, 1]
        ]
        b = [7, 2]
        x = np.array([1.0, 2.0])
        bounds = [(0, None), (0, None)]
        eps = 1e-6
        return A, b, bounds, x, eps
    elif var == 2:
        A = [
            [1, 1],
            [1, -1],
            [-2, -1],
            [-1 / 2, 1],
            [-1, 0]
        ]
        b = [6, 1, -6, 4, -1]
        x = np.array([2.0, 3.0])
        bounds = [(0, None), (0, None)]
        eps = 1e-6
        return A, b, bounds, x, eps
    else:
        raise ValueError("Введіть правильний варіант")

def find_norm(x, y):
    return np.linalg.norm(np.array(x) - np.array(y))

def numerical_diff(x, h=1e-6):
    grad_x1 = (f(x[0] + h, x[1]) - f(x[0] - h, x[1])) / (2 * h)
    grad_x2 = (f(x[0], x[1] + h) - f(x[0], x[1] - h)) / (2 * h)
    return np.array([grad_x1, grad_x2])

def gold_ratio_method(phi, a=0, b=1, eps=1e-6):
    t = (3 - np.sqrt(5)) / 2
    c = a + t * (b - a)
    d = b - t * (b - a)

    while abs(b - a) > eps:
        if phi(c) >= phi(d):
            a = c
            c = d
            d = b - t * (b - a)
        else:
            b = d
            d = c
            c = a + t * (b - a)
    return (a + b) / 2

def conditional_gradient_method(A, b, bounds, x, eps):
    x_list = [x.copy()]
    iteration = 1

    print("\nПочаток методу умовного градієнту")

    while True:
        grad = numerical_diff(x)
        print("\n")
        print("=" * 10 + f"Ітерація № {iteration}" + "=" * 10)
        print(f"Градієнт у точці ({x[0]},{x[1]}) має координати: ∇F(x) = ({grad[0]}, {grad[1]})")

        print("\nПочаток обчислення значення при якому функція набуває мінімального значення\n")
        result = scipy.optimize.linprog(c=grad, A_ub=A, b_ub=b, bounds=bounds, method='highs')
        if not result.success:
            print("Не вдалося знайти напрямок мінімізації")
            break

        y = result.x
        print(f"Отримана точка, яка мінімізує лінійну задачу з поточним градієнтом ({y})")

        d = y - x
        print(f"Напрям руху для зменшення значення ф-ї: ({d})")

        phi = lambda beta: f(*(x + beta * d))
        beta = gold_ratio_method(phi)

        x_new = x + beta * d
        x_list.append(x_new)
        print(f"Коефіцієнт бета = {beta}, x_new = {x_new}")
        print(f"Нова точка: ({x_new})")

        if find_norm(x_new, x) < eps:
            break
        x = x_new
        iteration += 1

    print(f"\nРезультат: x = {x}, f(x) = {f(x[0], x[1])}")

def main():
    A, b, bounds, x, eps = scan_data()

    conditional_gradient_method(A, b, bounds, x, eps)

if __name__ == '__main__':
    main()
