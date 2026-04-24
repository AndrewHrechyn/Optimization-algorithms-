import sympy as sp
import numpy as np

# З методички
# def f(x1, x2):
#     return x1 * x1 + 5 * x2 * x2 + 8 * x1 - 10 * x2 + 3

# Мій варіант
def f(x1, x2):
    return 10 * pow(x1, 2) + 3 * x1 * x2 + pow(x2, 2) + 10 * x2

def first_derivative_x(x, y):
    h = 1e-8
    return (f(x + h, y) - f(x - h, y)) / (2 * h)

def first_derivative_y(x, y):
    h = 1e-8
    return (f(x, y + h) - f(x, y - h)) / (2 * h)

def gold_ratio_method(x, grad, a, b, eps):
    t = (3 - np.sqrt(5)) / 2
    def phi(beta):
        x_new = x - beta * grad
        return f(x_new[0], x_new[1])

    c = a + t * (b - a)
    d = b - t * (b - a)

    count_iter = 0
    while abs(b - a) > eps:
        if phi(c) >= phi(d):
            a = c
            c = d
            d = b - t * (b - a)
        else:
            b = d
            d = c
            c = a + t * (b - a)
        count_iter += 1

    return (a + b) / 2

def is_converged(x_new, x_old, eps):
    return np.linalg.norm(np.array(x_new) - np.array(x_old)) < eps

def fastest_descend(eps=1e-8):
    #(матриця Гессе)
    x1, x2 = sp.symbols('x1 x2')
    f_sym = x1 * x1 + 5 * x2 * x2 + 8 * x1 - 10 * x2 + 3
    # f_sym = (x1 - 2) ** 4 + (x1 - 2 * x2) ** 2

    f_xx = sp.diff(f_sym, x1, 2)
    f_yy = sp.diff(f_sym, x2, 2)
    f_xy = sp.diff(f_sym, x1, x2)

    A = [
        [f_xx, f_xy],
        [f_xy, f_yy],
    ]

    print("Матриця других похідних")
    for i in range(len(A)):
        for j in range(len(A[0])):
            print(f"[{A[i][j]}]", end=" ")
        print("")

    det_2 = A[0][0]
    det_A = A[0][0] * A[1][1] - A[0][1] * A[1][0]
    print(f"Мінор першого порядку: {det_2}")
    print(f"Мінор матриці А: {det_A}")

    if det_2 <= 0 or det_A <= 0:
        print("Матриця других похідних не додатно визначена. Функція не опукла!")
        return
    else:
        print("Функція опукла, розпочинаю метод!")

    x_old = np.array([0.0, 0.0])
    iteration = 0

    while True:
        grad = np.array([
            first_derivative_x(x_old[0], x_old[1]),
            first_derivative_y(x_old[0], x_old[1])
        ])
        print(f"Градієнт у точці {x_old} має координати: ∇F(x) = ({grad[0]}, {grad[1]}) і -∇F(x) = ({-1 * grad[0]}, {-1 * grad[1]})")

        beta = gold_ratio_method(x_old, grad, 0, 1, eps)
        x_new = x_old - beta * grad

        print(f"Ітерація {iteration}: x = {x_new}, f(x) = {f(x_new[0], x_new[1])}, ||Δx|| = {np.linalg.norm(x_new - x_old)}")

        if is_converged(x_new, x_old, eps):
            break

        x_old = x_new
        iteration += 1

        print()

    print(f"\nРезультат: x = {x_new}, f(x) = {f(x_new[0], x_new[1])}")

def main():
    eps = 1e-6
    fastest_descend(eps)

if __name__ == '__main__':
    main()


