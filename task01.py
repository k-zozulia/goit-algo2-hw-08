import random
import time
from collections import OrderedDict


class LRUCache:
    def __init__(self, capacity: int):
        self.cache = OrderedDict()
        self.capacity = capacity

    def get(self, key):
        if key not in self.cache:
            return -1
        # переміщуємо ключ у кінець (щоб позначити його як "свіжий")
        self.cache.move_to_end(key)
        return self.cache[key]

    def put(self, key, value):
        if key in self.cache:
            # оновлення існуючого ключа
            self.cache.move_to_end(key)
        self.cache[key] = value
        if len(self.cache) > self.capacity:
            # видаляємо найстаріший елемент
            self.cache.popitem(last=False)


# Функції без кешу
def range_sum_no_cache(array, left, right):
    return sum(array[left:right + 1])

def update_no_cache(array, index, value):
    array[index] = value


# Ініціалізація кешу
cache = LRUCache(capacity=1000)


# Функції з кешем
def range_sum_with_cache(array, left, right):
    key = (left, right)
    result = cache.get(key)
    if result == -1:
        # cache miss — обчислюємо суму і додаємо в кеш
        result = sum(array[left:right + 1])
        cache.put(key, result)
    return result


def update_with_cache(array, index, value):
    array[index] = value
    # інвалідація кешу (видалення діапазонів, що містять index)
    keys_to_delete = []
    for (l, r) in cache.cache.keys():
        if l <= index <= r:
            keys_to_delete.append((l, r))
    for key in keys_to_delete:
        del cache.cache[key]


# Функція генерації запитів
def make_queries(n, q, hot_pool=30, p_hot=0.95, p_update=0.03):
    hot = [(random.randint(0, n // 2), random.randint(n // 2, n - 1))
           for _ in range(hot_pool)]
    queries = []
    for _ in range(q):
        if random.random() < p_update:  # ~3% запитів — Update
            idx = random.randint(0, n - 1)
            val = random.randint(1, 100)
            queries.append(("Update", idx, val))
        else:  # ~97% — Range
            if random.random() < p_hot:  # 95% «гарячих»
                left, right = random.choice(hot)
            else:  # 5% випадкових
                left = random.randint(0, n - 1)
                right = random.randint(left, n - 1)
            queries.append(("Range", left, right))
    return queries


# Тестування
def process_queries_no_cache(array, queries):
    for q in queries:
        if q[0] == "Range":
            range_sum_no_cache(array, q[1], q[2])
        else:
            update_no_cache(array, q[1], q[2])


def process_queries_with_cache(array, queries):
    for q in queries:
        if q[0] == "Range":
            range_sum_with_cache(array, q[1], q[2])
        else:
            update_with_cache(array, q[1], q[2])


# Основна програма
if __name__ == "__main__":
    n = 100_000
    q = 50_000

    array = [random.randint(1, 100) for _ in range(n)]
    queries = make_queries(n, q)

    # Тест без кешу
    array_copy = array.copy()
    t1 = time.time()
    process_queries_no_cache(array_copy, queries)
    t2 = time.time()

    time_no_cache = t2 - t1

    # Тест з кешем
    array_copy = array.copy()
    cache = LRUCache(capacity=1000)  # очистити кеш перед другим запуском
    t3 = time.time()
    process_queries_with_cache(array_copy, queries)
    t4 = time.time()

    time_with_cache = t4 - t3

    # Виведення результатів
    speedup = time_no_cache / time_with_cache if time_with_cache > 0 else float('inf')
    print(f"Без кешу : {time_no_cache:.2f} c")
    print(f"LRU-кеш  : {time_with_cache:.2f} c  (прискорення ×{speedup:.1f})")
