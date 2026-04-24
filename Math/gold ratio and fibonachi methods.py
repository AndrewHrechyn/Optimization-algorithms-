import numpy as np

#Варіант 7
def f(x):
    return ((2 * x) / np.log(2)) - 2 * pow(x, 2)

def scan_data(a=3.5, b=4.5, eps=0.02):
    input_data = input("Введіть a та b через пробіл (Enter щоб пропустити): ")
    if input_data.strip():
        a, b = map(float, input_data.split())

    eps_input = input("Введіть точність eps (Enter щоб пропустити): ")
    if eps_input.strip():
        eps = float(eps_input)

    return a, b, eps

def gold_ratio_method(a, b, eps):
    t = (3 - np.sqrt(5)) / 2
    c = a + t * (b - a)
    d = b - t * (b - a)

    count_iter = 0

    while abs(b - a) > eps:
        print(f"Ітерація {count_iter + 1}: a = {a}, b = {b}, c = {c}, d = {d}, f(c) = {f(c)}, f(d) = {f(d)}")
        if f(c) >= f(d):
            a = c
            c = d
            d = b - t * (b - a)
        else:
            b = d
            d = c
            c = a + t * (b - a)

        count_iter += 1

    return (a + b) / 2, count_iter

def fibonachi_method(a, b, eps):
    count_iter = 0
    n = get_iteration(a, b, eps) + 1
    x1 = a + (fibonachi(n - 2) / fibonachi(n) * (b - a))
    x2 = a + (fibonachi(n - 1) / fibonachi(n) * (b - a))
    k = 0

    while k < n - 2:
        print(f"Ітерація {count_iter + 1}: a = {a}, b = {b}, x1 = {x1}, x2 = {x2}, f(x1) = {f(x1)}, f(x2) = {f(x2)}")
        if f(x1) <= f(x2):
            b = x2
            x2 = x1
            x1 = a + (fibonachi(n - k - 3) / fibonachi(n - k - 1) * (b - a))
        else:
            a = x1
            x1 = x2
            x2 = a + (fibonachi(n - k - 2) / fibonachi(n - k - 1) * (b - a))

        k += 1
        count_iter += 1

    return (a + b) / 2, count_iter

def fibonachi(n):
    if n == 0:
        return 0
    elif n == 1:
        return 1

    a, b = 0, 1
    for _ in range(2, n + 1):
        a, b = b, a + b
    return b

def get_iteration(a, b, eps):
    n = 1
    while fibonachi(n) < (b - a) / eps:
        n += 1
    return n

def main():
    a, b, eps = scan_data()

    print("\n" + 10 * "-" + "Метод Фібоначчі" + 10 * "-")
    x_min, iter = fibonachi_method(a, b, eps)
    print(f"Мінімум функції знаходиться в точці x = {x_min}")
    print(f"Значення функції: f(x) = {f(x_min)}")
    print(f"Кількість ітерацій: {iter}")

    print("\n" + 10 * "-" + "Метод Золотого перетину" + 10 * "-")
    x_min, iter = gold_ratio_method(a, b, eps)
    print(f"Мінімум функції знаходиться в точці x = {x_min}")
    print(f"Значення функції: f(x) = {f(x_min)}")
    print(f"Кількість ітерацій: {iter}")

if __name__ == "__main__":
    main()
