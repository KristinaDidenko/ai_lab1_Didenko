import random
import math

# Обчислення кількості конфліктів (функція вартості)
def calculate_cost(queens):
    n = len(queens)
    cost = 0
    for i in range(n):
        for j in range(i + 1, n):
            if queens[i] == queens[j] or abs(queens[i] - queens[j]) == j - i:
                cost += 1
    return cost

# Генерація сусіднього стану
def generate_neighbor(solution):
    neighbor = solution[:]
    i, j = random.sample(range(len(solution)), 2)
    neighbor[i], neighbor[j] = neighbor[j], neighbor[i]
    return neighbor

# Вивід шахівниці
def print_board(solution):
    n = len(solution)
    for i in range(n):
        row = ["Q" if solution[j] == i else "." for j in range(n)]
        print(" ".join(row))
    print()

# Головна функція алгоритму відпалу
def simulated_annealing(n, initial_temp, cooling_rate, max_iter):
    queens = list(range(n))
    random.shuffle(queens)

    temperature = initial_temp
    current_solution = queens
    current_cost = calculate_cost(current_solution)

    best_cost = current_cost
    best_solution = current_solution[:]

    for _ in range(max_iter):
        neighbor = generate_neighbor(current_solution)
        neighbor_cost = calculate_cost(neighbor)

        cost_diff = neighbor_cost - current_cost

        if cost_diff < 0 or math.exp(-cost_diff / temperature) > random.random():
            current_solution = neighbor
            current_cost = neighbor_cost

        if current_cost < best_cost:
            best_solution = current_solution[:]
            best_cost = current_cost

        temperature *= cooling_rate

        if temperature <= 1e-8:
            break

    return best_solution

if __name__ == "__main__":
    n = 12  # Розмір дошки
    initial_temp = 100  # Початкова температура
    cooling_rate = 0.99  # Коефіцієнт охолодження
    max_iter = 500  # Кількість ітерацій

    solution = simulated_annealing(n, initial_temp, cooling_rate, max_iter)

    print("Solution found with cost", calculate_cost(solution), ":")
    print_board(solution)
