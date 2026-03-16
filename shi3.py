import random
from scipy.spatial.distance import euclidean
from scipy.cluster.hierarchy import linkage, fcluster
from scipy.spatial.distance import pdist
import matplotlib.pyplot as plt


# ==========================================================
# Функція генерації тестових даних
# Створює N випадкових точок (x, y) в межах [0,1] × [0,1]
# ==========================================================
def generate_data(N):
    return [(random.uniform(0, 1), random.uniform(0, 1)) for _ in range(N)]


# ==========================================================
# Функція обчислення евклідової відстані між двома точками
# ==========================================================
def distance(a, b):
    return euclidean(a, b)


# ==========================================================
# Реалізація алгоритму K-means
# data — список точок
# k — кількість кластерів
# max_iterations — максимальна кількість ітерацій
# ==========================================================
def kmeans(data, k, max_iterations=100):

    # Випадковий вибір початкових центрів
    centers = random.sample(data, k)

    # Основний ітераційний процес
    for i in range(max_iterations):

        # Створення порожніх списків для кластерів
        clusters = [[] for _ in range(k)]

        # Розподіл кожної точки до найближчого центру
        for point in data:
            distances = [distance(point, center) for center in centers]
            cluster_index = distances.index(min(distances))
            clusters[cluster_index].append(point)

        new_centers = []

        # Перерахунок центрів як середнього значення точок кластера
        for j in range(k):
            if clusters[j]:  # Якщо кластер не порожній
                new_center = (
                    sum(point[0] for point in clusters[j]) / len(clusters[j]),
                    sum(point[1] for point in clusters[j]) / len(clusters[j])
                )
                new_centers.append(new_center)
            else:
                # Якщо кластер порожній — залишаємо старий центр
                new_centers.append(centers[j])

        # Якщо центри не змінилися — алгоритм зупиняється
        if new_centers == centers:
            break

        centers = new_centers

    return clusters, centers


# ==========================================================
# Ієрархічна кластеризація (метод Варда)
# ==========================================================
def hierarchical_clustering(data, k):

    # Обчислення всіх попарних відстаней між точками
    distances = pdist(data)

    # Побудова ієрархічного дерева методом Ward
    K = linkage(distances, method='ward')

    # Формування k кластерів з побудованого дерева
    clusters = fcluster(K, k, criterion='maxclust')

    return clusters


# ==========================================================
# Функція порівняння результатів кластеризації
# ==========================================================
def compare_clusters(true_labels, pred_labels):

    # Кількість різних кластерів
    n_clusters_true = len(set(true_labels))
    n_clusters_pred = len(set(pred_labels))

    print("Кількість кластерів у вихідних даних:", n_clusters_true)
    print("Кількість кластерів у кластеризованих даних:", n_clusters_pred)

    # Обчислення розміру кожного кластера
    cluster_sizes_true = {label: true_labels.count(label) for label in set(true_labels)}
    cluster_sizes_pred = {label: pred_labels.count(label) for label in set(pred_labels)}

    # Середньо-зважений розмір кластерів
    weighted_mean_true = sum(size * size for size in cluster_sizes_true.values()) / len(true_labels)
    weighted_mean_pred = sum(size * size for size in cluster_sizes_pred.values()) / len(pred_labels)

    print("Середньо-зважений розмір кластерів у вихідних даних:", weighted_mean_true)
    print("Середньо-зважений розмір кластерів у кластеризованих даних:", weighted_mean_pred)


# ==========================================================
# ОСНОВНА ЧАСТИНА ПРОГРАМИ
# ==========================================================

# Кількість точок
N = 5000

# Генерація випадкових даних
data = generate_data(N)

# Кількість кластерів
k = 6

# Кластеризація методом K-means
kmeans_clusters, kmeans_centers = kmeans(data, k)

# Кластеризація ієрархічним методом
hierarchical_clusters = hierarchical_clustering(data, k)


# ==========================================================
# Виведення результатів K-means
# ==========================================================
print("K-means")
for i, cluster in enumerate(kmeans_clusters):
    print("Cluster {}: {} points, center at {}".format(
        i + 1,
        len(cluster),
        kmeans_centers[i]
    ))


# ==========================================================
# Виведення результатів ієрархічного методу
# ==========================================================
print("\nHierarchical")
for i in range(1, k + 1):

    # Формування списку точок, що належать кластеру i
    cluster = [data[j] for j in range(len(hierarchical_clusters))
               if hierarchical_clusters[j] == i]

    # Обчислення центру кластера
    center = (
        sum(point[0] for point in cluster) / len(cluster),
        sum(point[1] for point in cluster) / len(cluster)
    )

    print("Cluster {}: {} points, center at {}".format(
        i,
        len(cluster),
        center
    ))


# ==========================================================
# Формування міток кластерів для K-means
# ==========================================================
kmeans_cluster_labels = []
for i, cluster in enumerate(kmeans_clusters):
    for point in cluster:
        kmeans_cluster_labels.append(i)


print("\nПорівняння результатів кластеризації:")

# Порівняння (в якості true_labels використовуються індекси точок)
compare_clusters([data.index(point) for point in data],
                 kmeans_cluster_labels)


# ==========================================================
# Візуалізація результатів
# ==========================================================

# Ліва частина — K-means
plt.subplot(1, 2, 1)

for i, cluster in enumerate(kmeans_clusters):
    x = [point[0] for point in cluster]
    y = [point[1] for point in cluster]
    plt.scatter(x, y, label="Cluster {}".format(i + 1))

# Відображення центрів кластерів
for center in kmeans_centers:
    plt.scatter(center[0], center[1],
                s=100, marker='x',
                color='black', linewidths=2)

plt.title("K-means")


# Права частина — ієрархічний метод
plt.subplot(1, 2, 2)

for i in range(1, k + 1):
    cluster = [data[j] for j in range(len(hierarchical_clusters))
               if hierarchical_clusters[j] == i]
    x = [point[0] for point in cluster]
    y = [point[1] for point in cluster]
    plt.scatter(x, y, label="Cluster {}".format(i))

plt.title("Hierarchical")

# Відображення графіків
plt.show()