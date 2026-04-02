import random
import numpy as np
import matplotlib.pyplot as plt

# -------------------------------
# Генерація карти
# -------------------------------
def generate_map():
    n = random.randint(25, 35)
    distances = [[random.randint(10, 100) for _ in range(n)] for _ in range(n)]

    # робимо симетричну матрицю і нулі на діагоналі
    for i in range(n):
        for j in range(n):
            if i == j:
                distances[i][j] = 0
            else:
                distances[j][i] = distances[i][j]

    with open("map.txt", "w") as f:
        f.write(str(n) + "\n")
        for row in distances:
            f.write(" ".join(map(str, row)) + "\n")


def read_map():
    with open("map.txt", "r") as f:
        n = int(f.readline())
        distances = [list(map(int, f.readline().split())) for _ in range(n)]
    return n, distances


# -------------------------------
# Мурашиний алгоритм
# -------------------------------
def ant_colony(distance_matrix, num_ants, alpha, beta, evaporation, Q, iterations):
    n = len(distance_matrix)

    pheromone = np.ones((n, n))
    best_distance = float('inf')
    best_path = None

    for iteration in range(iterations):
        all_paths = []
        all_distances = []

        for ant in range(num_ants):
            start = random.randint(0, n - 1)
            visited = [start]

            while len(visited) < n:
                current = visited[-1]
                probabilities = []

                for j in range(n):
                    if j not in visited:
                        tau = pheromone[current][j] ** alpha
                        eta = (1 / distance_matrix[current][j]) ** beta
                        probabilities.append(tau * eta)
                    else:
                        probabilities.append(0)

                probabilities = np.array(probabilities)
                probabilities /= probabilities.sum()

                next_city = np.random.choice(range(n), p=probabilities)
                visited.append(next_city)

            # повернення в початкове місто
            visited.append(start)

            # обчислення довжини
            distance = 0
            for i in range(len(visited) - 1):
                distance += distance_matrix[visited[i]][visited[i+1]]

            all_paths.append(visited)
            all_distances.append(distance)

            if distance < best_distance:
                best_distance = distance
                best_path = visited

        # випаровування
        pheromone *= (1 - evaporation)

        # оновлення феромонів
        for path, dist in zip(all_paths, all_distances):
            for i in range(len(path) - 1):
                a, b = path[i], path[i+1]
                pheromone[a][b] += Q / dist
                pheromone[b][a] += Q / dist

        print(f"Iteration {iteration+1}: shortest = {best_distance}")

    return best_path, best_distance


# -------------------------------
# Візуалізація
# -------------------------------
def plot_map(best_path, cities_amount):
    fig, ax = plt.subplots(figsize=(8, 8))
    cx, cy = 0.5, 0.5
    r = 0.4

    # координати міст по колу
    angles = np.linspace(0, 2 * np.pi, cities_amount, endpoint=False)
    x = r * np.cos(angles) + cx
    y = r * np.sin(angles) + cy

    # всі можливі дороги (фон)
    for i in range(cities_amount):
        for j in range(i + 1, cities_amount):
            ax.plot([x[i], x[j]], [y[i], y[j]], 
                    'k-', linewidth=0.3, alpha=0.3)

    # малюємо міста
    for i in range(cities_amount):
        color = "#747CF0" if i == best_path[0] else '#EE71AF'
        circle = plt.Circle((x[i], y[i]), 0.018, color=color, zorder=10)
        ax.add_artist(circle)
        ax.text(x[i], y[i], str(i),
                fontsize=10, color='white', ha='center', va='center', zorder=11)

    # координати маршруту
    best_x = [x[i] for i in best_path]
    best_y = [y[i] for i in best_path]

    # стрілки напрямку
    ax.quiver(best_x[:-1], best_y[:-1],
              np.diff(best_x), np.diff(best_y),
              angles='xy', scale_units='xy', scale=1,
              color='#6A0D3E', alpha=0.8, width=0.005,
              headlength=6, headwidth=4)

    # лінія маршруту
    ax.plot(best_x, best_y, '-', color='#6A0D3E',
            linewidth=1.5, alpha=0.8, label='Best Path')

    ax.set_title('Traveling Salesman Problem (ACO)', fontsize=14)
    ax.set_xticks([])
    ax.set_yticks([])
    ax.legend()

    plt.tight_layout()
    plt.show()

# -------------------------------
# Запуск
# -------------------------------
generate_map()
n, distances = read_map()

best_path, best_distance = ant_colony(
    distance_matrix=distances,
    num_ants=n,
    alpha=1,
    beta=3,
    evaporation=0.5,
    Q=100,
    iterations=50
)

print("\nBest distance:", best_distance)
print("Best path:", best_path)

plot_map(best_path, n)