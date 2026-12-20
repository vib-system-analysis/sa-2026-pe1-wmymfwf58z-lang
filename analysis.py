"""Лабораторная № 4. Запуск из терминала: python analysis.py"""

import csv
from collections import deque
from pathlib import Path

INPUTS = (1, 2, 3)  # вопрос, ответ, жалоба
CARD = 8            # видимость сообщения в карточке товара


def read_matrix(path):
    with path.open(encoding="utf-8-sig", newline="") as file:
        rows = csv.reader(file)
        ids = list(map(int, next(rows)[1:]))
        matrix = {}
        for row in rows:
            if not row:
                continue
            u, *values = map(int, row)
            if len(values) != len(ids) or set(values) - {0, 1} or u in matrix:
                raise ValueError(f"Проверьте строку {u} в CSV")
            matrix[u] = dict(zip(ids, values))
    if len(set(ids)) != len(ids) or set(matrix) != set(ids):
        raise ValueError("Номера строк и столбцов должны совпадать и не повторяться")
    if not set(INPUTS + (CARD,)).issubset(matrix):
        raise ValueError("Для этой задачи нужны входы 1, 2, 3 и карточка 8")
    return matrix


def remove_vertex(matrix, vertex):
    # Убираем и строку, и столбец. Исходная матрица остаётся целой.
    keep = [u for u in matrix if u != vertex]
    return {u: {v: matrix[u][v] for v in keep} for u in keep}


def distances(matrix, start, weak=False):
    # Поиск в ширину. Для слабой связности разрешаем идти против стрелок.
    dist = {start: 0}
    queue = deque([start])
    while queue:
        u = queue.popleft()
        for v in matrix:
            if v in dist:
                continue
            if matrix[u][v] or (weak and matrix[v][u]):
                dist[v] = dist[u] + 1
                queue.append(v)
    return dist


def components(matrix):
    left = set(matrix)
    groups = []
    while left:
        group = distances(matrix, min(left), weak=True)
        groups.append(sorted(group))
        left.difference_update(group)
    return groups


def check(matrix, removed):
    lengths = []
    for source in INPUTS:
        if source not in matrix or CARD not in matrix:
            lengths.append("н/п")
        else:
            lengths.append(distances(matrix, source).get(CARD, "нет"))
    count = sum(isinstance(d, int) for d in lengths)
    edges = sum(sum(row.values()) for row in matrix.values())
    groups = components(matrix)
    print(removed, edges, *lengths, count, len(groups), sep="\t")
    return count, groups


def main():
    matrix = read_matrix(Path(__file__).with_name("matrix.csv"))
    print("Узел\tВход\tВыход\tСтепень")
    for u in sorted(matrix):
        incoming = sum(matrix[v][u] for v in matrix)
        outgoing = sum(matrix[u].values())
        print(u, incoming, outgoing, incoming + outgoing, sep="\t")

    print("\nДлины кратчайших путей в рёбрах. н/п означает, что удалён один из концов.")
    print("Убран\tДуги\t1→8\t2→8\t3→8\tДошло\tГруппы")
    initial, _ = check(matrix, "—")
    failures = {}
    for u in sorted(matrix):
        count, groups = check(remove_vertex(matrix, u), u)
        if initial > 0 and count == 0 and u not in INPUTS and u != CARD:
            failures[u] = groups

    if initial == 0:
        print("Уже в исходной матрице ни один вход не связан с карточкой.")
    elif not failures:
        print("Нет внутренней вершины, отказ которой прерывает все пути к карточке.")
    for u, groups in failures.items():
        print(f"Точка отказа: {u}. Компоненты после удаления: {groups}")


if __name__ == "__main__":
    main()
