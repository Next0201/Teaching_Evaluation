from collections import OrderedDict, deque
import heapq


def _join_ints(values):
    return " ".join(str(v) for v in values)


def _lines(values):
    return "\n".join(str(v) for v in values)


def _make_case(problem_id, difficulty, input_data, output_data):
    return {
        "difficulty": difficulty,
        "input": input_data,
        "output": output_data,
    }


def _sliding_window_max(nums, k):
    dq = deque()
    out = []
    for i, value in enumerate(nums):
        while dq and dq[0] <= i - k:
            dq.popleft()
        while dq and nums[dq[-1]] <= value:
            dq.pop()
        dq.append(i)
        if i >= k - 1:
            out.append(nums[dq[0]])
    return _join_ints(out)


def _next_greater(nums):
    ans = [-1] * len(nums)
    stack = []
    for i, value in enumerate(nums):
        while stack and nums[stack[-1]] < value:
            ans[stack.pop()] = value
        stack.append(i)
    return _join_ints(ans)


def _largest_rectangle(heights):
    stack = []
    best = 0
    extended = heights + [0]
    for i, h in enumerate(extended):
        while stack and extended[stack[-1]] > h:
            height = extended[stack.pop()]
            left = stack[-1] + 1 if stack else 0
            best = max(best, height * (i - left))
        stack.append(i)
    return str(best)


def _lru_simulation(capacity, operations):
    cache = OrderedDict()
    out = []
    for op in operations:
        parts = op.split()
        if parts[0] == "PUT":
            key = int(parts[1])
            value = int(parts[2])
            if key in cache:
                cache.move_to_end(key)
            cache[key] = value
            if len(cache) > capacity:
                cache.popitem(last=False)
        else:
            key = int(parts[1])
            if key in cache:
                cache.move_to_end(key)
                out.append(str(cache[key]))
            else:
                out.append("-1")
    return _lines(out)


def _uf_connectivity(n, operations):
    parent = list(range(n + 1))
    size = [1] * (n + 1)
    out = []

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def union(a, b):
        ra = find(a)
        rb = find(b)
        if ra == rb:
            return
        if size[ra] < size[rb]:
            ra, rb = rb, ra
        parent[rb] = ra
        size[ra] += size[rb]

    for op in operations:
        parts = op.split()
        a = int(parts[1])
        b = int(parts[2])
        if parts[0] == "UNION":
            union(a, b)
        else:
            out.append("yes" if find(a) == find(b) else "no")
    return _lines(out)


def _fenwick_results(nums, operations):
    n = len(nums)
    bit = [0] * (n + 1)

    def add(i, delta):
        while i <= n:
            bit[i] += delta
            i += i & -i

    def prefix(i):
        total = 0
        while i > 0:
            total += bit[i]
            i -= i & -i
        return total

    for idx, value in enumerate(nums, 1):
        add(idx, value)

    out = []
    for op in operations:
        parts = op.split()
        if parts[0] == "ADD":
            add(int(parts[1]), int(parts[2]))
        else:
            l = int(parts[1])
            r = int(parts[2])
            out.append(str(prefix(r) - prefix(l - 1)))
    return _lines(out)


def _stream_medians(nums):
    low = []
    high = []
    out = []

    for value in nums:
        if not low or value <= -low[0]:
            heapq.heappush(low, -value)
        else:
            heapq.heappush(high, value)

        if len(low) < len(high):
            heapq.heappush(low, -heapq.heappop(high))
        elif len(low) > len(high) + 1:
            heapq.heappush(high, -heapq.heappop(low))

        out.append(str(-low[0]))

    return " ".join(out)


def _merge_k_lists(lists_):
    heap = []
    out = []
    for i, values in enumerate(lists_):
        if values:
            heapq.heappush(heap, (values[0], i, 0))
    while heap:
        value, list_idx, elem_idx = heapq.heappop(heap)
        out.append(value)
        next_idx = elem_idx + 1
        if next_idx < len(lists_[list_idx]):
            heapq.heappush(heap, (lists_[list_idx][next_idx], list_idx, next_idx))
    return _join_ints(out)


def _dijkstra(n, edges):
    graph = [[] for _ in range(n + 1)]
    for u, v, w in edges:
        graph[u].append((v, w))

    dist = [None] * (n + 1)
    dist[1] = 0
    heap = [(0, 1)]
    while heap:
        cost, node = heapq.heappop(heap)
        if cost != dist[node]:
            continue
        for nxt, weight in graph[node]:
            new_cost = cost + weight
            if dist[nxt] is None or new_cost < dist[nxt]:
                dist[nxt] = new_cost
                heapq.heappush(heap, (new_cost, nxt))

    return _join_ints(0 if i == 1 else (-1 if dist[i] is None else dist[i]) for i in range(1, n + 1))


def _trie_prefix_counts(operations):
    root = {"count": 0, "next": {}}
    out = []
    for op in operations:
        typ, word = op.split()
        if typ == "ADD":
            node = root
            for ch in word:
                if ch not in node["next"]:
                    node["next"][ch] = {"count": 0, "next": {}}
                node = node["next"][ch]
                node["count"] += 1
        else:
            node = root
            ok = True
            for ch in word:
                if ch not in node["next"]:
                    ok = False
                    break
                node = node["next"][ch]
            out.append(str(node["count"] if ok else 0))
    return _lines(out)


def _min_stack(operations):
    values = []
    mins = []
    out = []
    for op in operations:
        parts = op.split()
        if parts[0] == "PUSH":
            value = int(parts[1])
            values.append(value)
            mins.append(value if not mins else min(value, mins[-1]))
        elif parts[0] == "POP":
            values.pop()
            mins.pop()
        else:
            out.append(str(mins[-1]))
    return _lines(out)


def _sliding_case(nums, k, difficulty):
    n = len(nums)
    input_data = f"{n} {k}\n{_join_ints(nums)}\n"
    return _make_case("custom_sliding_window_maximum", difficulty, input_data, _sliding_window_max(nums, k))


def _nge_case(nums, difficulty):
    input_data = f"{len(nums)}\n{_join_ints(nums)}\n"
    return _make_case("custom_next_greater_element", difficulty, input_data, _next_greater(nums))


def _hist_case(heights, difficulty):
    input_data = f"{len(heights)}\n{_join_ints(heights)}\n"
    return _make_case("custom_largest_rectangle_histogram", difficulty, input_data, _largest_rectangle(heights))


def _lru_case(capacity, operations, difficulty):
    input_data = f"{capacity} {len(operations)}\n" + "\n".join(operations) + "\n"
    return _make_case("custom_lru_cache_simulation", difficulty, input_data, _lru_simulation(capacity, operations))


def _uf_case(n, operations, difficulty):
    input_data = f"{n} {len(operations)}\n" + "\n".join(operations) + "\n"
    return _make_case("custom_union_find_connectivity", difficulty, input_data, _uf_connectivity(n, operations))


def _fenwick_case(nums, operations, difficulty):
    input_data = f"{len(nums)} {len(operations)}\n{_join_ints(nums)}\n" + "\n".join(operations) + "\n"
    return _make_case("custom_fenwick_range_sum", difficulty, input_data, _fenwick_results(nums, operations))


def _median_case(nums, difficulty):
    input_data = f"{len(nums)}\n{_join_ints(nums)}\n"
    return _make_case("custom_median_of_stream", difficulty, input_data, _stream_medians(nums))


def _merge_k_case(lists_, difficulty):
    parts = [str(len(lists_))]
    for values in lists_:
        parts.append(str(len(values)))
        parts.append(_join_ints(values))
    input_data = "\n".join(parts) + "\n"
    return _make_case("custom_merge_k_sorted_lists", difficulty, input_data, _merge_k_lists(lists_))


def _dijkstra_case(n, edges, difficulty):
    edge_lines = "\n".join(f"{u} {v} {w}" for u, v, w in edges)
    input_data = f"{n} {len(edges)}\n{edge_lines}\n"
    return _make_case("custom_dijkstra_shortest_path", difficulty, input_data, _dijkstra(n, edges))


def _trie_case(operations, difficulty):
    input_data = f"{len(operations)}\n" + "\n".join(operations) + "\n"
    return _make_case("custom_trie_prefix_counts", difficulty, input_data, _trie_prefix_counts(operations))


def _min_stack_case(operations, difficulty):
    input_data = f"{len(operations)}\n" + "\n".join(operations) + "\n"
    return _make_case("custom_min_stack_operations", difficulty, input_data, _min_stack(operations))


def _build_sliding_window_cases():
    cases = [
        _sliding_case([1, 3, -1, -3, 5, 3, 6, 7], 3, "easy"),
        _sliding_case([9, 1, 7, 2, 5, 3], 6, "easy"),
        _sliding_case([2, 9, 4, 1, 6, 8, 3], 1, "easy"),
        _sliding_case([((i * 11) % 97) - 48 for i in range(12000)], 6000, "medium"),
        _sliding_case([2000 - (i % 400) + (i // 400) for i in range(15000)], 7200, "medium"),
        _sliding_case([((i * i * 7) % 5003) - 2500 for i in range(11000)], 5000, "medium"),
        _sliding_case([((i * 37) % 10007) - 5000 for i in range(32000)], 15000, "hard"),
        _sliding_case([((i * i * 13) % 20011) - 10000 for i in range(28000)], 12000, "hard"),
        _sliding_case([5000 - (i % 1000) + (i // 1000) for i in range(30000)], 14000, "hard"),
        _sliding_case([42], 1, "boundary"),
    ]
    return cases


def _build_nge_cases():
    cases = [
        _nge_case([2, 1, 2, 4], "easy"),
        _nge_case([5, 4, 3, 2, 1], "easy"),
        _nge_case([1, 3, 2, 4, 1, 5], "easy"),
        _nge_case(list(range(14000, 0, -1)), "medium"),
        _nge_case(list(range(12000, 0, -1)), "medium"),
        _nge_case([i if i % 2 == 0 else 16000 - i for i in range(15000)], "medium"),
        _nge_case(list(range(32000, 0, -1)), "hard"),
        _nge_case([i if i % 2 == 0 else 36000 - i for i in range(30000)], "hard"),
        _nge_case(list(range(28000, 0, -1)), "hard"),
        _nge_case([8], "boundary"),
    ]
    return cases


def _build_hist_cases():
    cases = [
        _hist_case([2, 1, 5, 6, 2, 3], "easy"),
        _hist_case([5, 5, 5, 5, 5], "easy"),
        _hist_case([2, 4, 2, 1], "easy"),
        _hist_case([((i * 9) % 101) for i in range(3500)], "medium"),
        _hist_case([1 + (i % 120) for i in range(4000)], "medium"),
        _hist_case([((i * i * 5) % 211) for i in range(3200)], "medium"),
        _hist_case([((i * 17) % 997) + 1 for i in range(12000)], "hard"),
        _hist_case([1 + (i % 500) for i in range(6000)] + [500 - (i % 500) for i in range(6000)], "hard"),
        _hist_case([((i * i * 19) % 1200) for i in range(11000)], "hard"),
        _hist_case([0], "boundary"),
    ]
    return cases


def _build_lru_cases():
    hard_ops_1 = []
    for i in range(1, 18001):
        hard_ops_1.append(f"PUT {i} {i * 3}")
    for i in range(9001, 18001):
        hard_ops_1.append(f"GET {i}")
    for i in range(18001, 26001):
        hard_ops_1.append(f"PUT {i} {i * 5}")
        if i % 3 == 0:
            hard_ops_1.append(f"GET {i - 9000}")
    for i in range(25800, 26001):
        hard_ops_1.append(f"GET {i}")

    hard_ops_2 = []
    for i in range(1, 22001):
        hard_ops_2.append(f"PUT {i % 9000} {i}")
        if i % 4 == 0:
            hard_ops_2.append(f"GET {(i * 3) % 9000}")
    for i in range(9000):
        hard_ops_2.append(f"GET {i}")

    hard_ops_3 = []
    for i in range(1, 32001):
        key = (i * 17) % 12000
        if i % 5:
            hard_ops_3.append(f"PUT {key} {i - key}")
        else:
            hard_ops_3.append(f"GET {key}")

    cases = [
        _lru_case(2, ["PUT 1 10", "PUT 2 20", "GET 1", "PUT 3 30", "GET 2", "GET 3"], "easy"),
        _lru_case(1, ["PUT 5 9", "GET 5", "PUT 6 8", "GET 5", "GET 6"], "easy"),
        _lru_case(2, ["PUT 1 1", "PUT 2 2", "PUT 1 5", "GET 1", "PUT 3 3", "GET 2", "GET 3"], "easy"),
        _lru_case(5000, [f"PUT {i} {i}" for i in range(1, 7001)] + [f"GET {i}" for i in range(2000, 7001)], "medium"),
        _lru_case(4000, [f"PUT {i % 6000} {i}" if i % 3 else f"GET {(i * 5) % 6000}" for i in range(1, 12001)], "medium"),
        _lru_case(3000, [f"PUT {i} {i + 1}" for i in range(1, 4501)] + [f"GET {i}" for i in range(1, 4501)], "medium"),
        _lru_case(12000, hard_ops_1, "hard"),
        _lru_case(9000, hard_ops_2, "hard"),
        _lru_case(15000, hard_ops_3, "hard"),
        _lru_case(1, ["GET 99"], "boundary"),
    ]
    return cases


def _build_uf_cases():
    hard_ops_1 = []
    for i in range(1, 20000):
        hard_ops_1.append(f"UNION {i} {i + 1}")
    for i in range(1, 20001, 79):
        hard_ops_1.append(f"QUERY 1 {i}")
        hard_ops_1.append(f"QUERY {i} 20000")

    hard_ops_2 = []
    for i in range(1, 7001):
        hard_ops_2.append(f"UNION {i} {i + 7000}")
    for i in range(1, 7000):
        hard_ops_2.append(f"UNION {i} {i + 1}")
    for i in range(7001, 13999):
        hard_ops_2.append(f"UNION {i} {i + 1}")
    for i in range(1, 14001, 83):
        hard_ops_2.append(f"QUERY 1 {i}")
        hard_ops_2.append(f"QUERY {i} 13999")

    hard_ops_3 = []
    for i in range(1, 24001):
        a = (i * 37) % 18000 + 1
        b = (i * 91) % 18000 + 1
        hard_ops_3.append(f"UNION {a} {b}")
        if i % 3 == 0:
            hard_ops_3.append(f"QUERY {a} {b}")
        if i % 5 == 0:
            hard_ops_3.append(f"QUERY 1 {a}")

    cases = [
        _uf_case(5, ["UNION 1 2", "QUERY 1 3", "UNION 2 3", "QUERY 1 3", "UNION 4 5", "QUERY 3 5"], "easy"),
        _uf_case(4, ["QUERY 1 1", "UNION 1 4", "QUERY 1 4", "QUERY 2 3", "QUERY 3 3"], "easy"),
        _uf_case(6, ["UNION 1 2", "UNION 2 3", "UNION 4 5", "QUERY 1 3", "QUERY 1 5", "UNION 3 5", "QUERY 2 4"], "easy"),
        _uf_case(12000, [f"UNION {i} {i + 1}" for i in range(1, 12000)] + [f"QUERY 1 {i}" for i in range(12000, 0, -2)], "medium"),
        _uf_case(14000, [f"UNION {i} {i + 1}" for i in range(1, 14000)] + [f"QUERY 1 {i}" for i in range(14000, 0, -2)], "medium"),
        _uf_case(10000, [f"UNION {i} {i + 1}" for i in range(1, 10000)] + [f"QUERY 1 {i}" for i in range(10000, 0, -2)], "medium"),
        _uf_case(20000, hard_ops_1, "hard"),
        _uf_case(14000, hard_ops_2, "hard"),
        _uf_case(18000, hard_ops_3, "hard"),
        _uf_case(1, ["QUERY 1 1"], "boundary"),
    ]
    return cases


def _build_fenwick_cases():
    nums1 = [((i * 29) % 101) - 50 for i in range(1, 30001)]
    ops1 = []
    for i in range(1, 24001):
        if i % 2 == 0:
            ops1.append(f"SUM 1 {((i * 7) % 30000) + 1}")
        else:
            ops1.append(f"ADD {(i * 17) % 30000 + 1} {(i % 23) - 11}")

    nums2 = [0] * 32000
    ops2 = []
    for i in range(1, 26001):
        if i % 3 == 0:
            l = (i * 19) % 32000 + 1
            r = min(32000, l + 8000 + (i % 3000))
            ops2.append(f"SUM {l} {r}")
        else:
            ops2.append(f"ADD {(i * 7) % 32000 + 1} {(i % 31) - 15}")

    nums3 = [i % 9 - 4 for i in range(36000)]
    ops3 = []
    for i in range(1, 28001):
        if i % 4 == 0:
            ops3.append(f"SUM {((i * 5) % 18000) + 1} {min(36000, ((i * 5) % 18000) + 15000)}")
        else:
            idx = (i * 37) % 36000 + 1
            ops3.append(f"ADD {idx} {((i * 11) % 17) - 8}")

    cases = [
        _fenwick_case([1, 2, 3, 4, 5], ["SUM 1 3", "ADD 2 5", "SUM 2 4", "SUM 1 5"], "easy"),
        _fenwick_case([0, 0, 0, 0], ["ADD 1 7", "ADD 4 3", "SUM 1 4", "ADD 2 -2", "SUM 2 4"], "easy"),
        _fenwick_case([5, 6, 7], ["SUM 2 2", "ADD 3 10", "SUM 1 3", "SUM 3 3"], "easy"),
        _fenwick_case([i % 11 - 5 for i in range(14000)], [f"SUM 1 {min(14000, i * 2)}" if i % 2 == 0 else f"ADD {((i * 3) % 14000) + 1} {(i % 9) - 4}" for i in range(1, 16001)], "medium"),
        _fenwick_case([0] * 16000, [f"ADD {((i * 5) % 16000) + 1} {(i % 13) - 6}" if i % 3 else f"SUM {((i * 7) % 8000) + 1} {min(16000, ((i * 7) % 8000) + 7000)}" for i in range(1, 18001)], "medium"),
        _fenwick_case([2] * 15000, [f"SUM 1 15000" if i % 3 == 0 else f"ADD {((i * 11) % 15000) + 1} 1" for i in range(1, 16001)], "medium"),
        _fenwick_case(nums1, ops1, "hard"),
        _fenwick_case(nums2, ops2, "hard"),
        _fenwick_case(nums3, ops3, "hard"),
        _fenwick_case([7], ["SUM 1 1"], "boundary"),
    ]
    return cases


def _build_median_cases():
    cases = [
        _median_case([5, 2, 10, 4, 8], "easy"),
        _median_case([1, 2, 3, 4], "easy"),
        _median_case([6, 5, 4, 3, 2, 1], "easy"),
        _median_case([((i * 19) % 1001) - 500 for i in range(14000)], "medium"),
        _median_case([18000 - i for i in range(18000)], "medium"),
        _median_case([((i * i * 7) % 20011) - 10000 for i in range(13000)], "medium"),
        _median_case([((i * 43) % 100003) - 50000 for i in range(18000)], "hard"),
        _median_case([30000 - i for i in range(22000)], "hard"),
        _median_case([((i * i * 17) % 60001) - 30000 for i in range(20000)], "hard"),
        _median_case([9], "boundary"),
    ]
    return cases


def _build_merge_k_cases():
    hard_lists_1 = []
    for i in range(1200):
        hard_lists_1.append([j * 1200 + i for j in range(35)])

    hard_lists_2 = []
    for i in range(1500):
        length = 25 + (i % 10)
        start = i * 3
        hard_lists_2.append([start + j * 1500 for j in range(length)])

    hard_lists_3 = []
    for i in range(1300):
        length = 28 + (i % 12)
        base = (i % 9) * 5
        hard_lists_3.append([base + j * 1301 + i for j in range(length)])

    cases = [
        _merge_k_case([[1, 4, 7], [2, 6], [0, 3, 5, 8]], "easy"),
        _merge_k_case([[], [1, 1, 2]], "easy"),
        _merge_k_case([[5], [4], [3]], "easy"),
        _merge_k_case([[i + j * 400 for j in range(25)] for i in range(300)], "medium"),
        _merge_k_case([[i * 2 + j * 500 for j in range(20)] for i in range(350)] + [[]], "medium"),
        _merge_k_case([[(-200 + i) + j * 420 for j in range(18 + (i % 4))] for i in range(280)], "medium"),
        _merge_k_case(hard_lists_1, "hard"),
        _merge_k_case(hard_lists_2, "hard"),
        _merge_k_case(hard_lists_3, "hard"),
        _merge_k_case([[]], "boundary"),
    ]
    return cases


def _build_dijkstra_cases():
    edges1 = []
    n1 = 9000
    for i in range(n1 - 1, 0, -1):
        edges1.append((i, i + 1, 1))
    for i in range(n1 - 20, 0, -1):
        edges1.append((i, i + 20, 25))

    edges2 = []
    n2 = 8000
    for i in range(n2 - 1, 0, -1):
        edges2.append((i, i + 1, (i % 7) + 1))
    for i in range(n2 - 30, 0, -1):
        edges2.append((i, i + 30, 40))

    edges3 = []
    n3 = 10000
    for i in range(n3 - 1, 0, -1):
        edges3.append((i, i + 1, 2))
    for i in range(n3 - 50, 0, -1):
        edges3.append((i, i + 50, 120))

    cases = [
        _dijkstra_case(5, [(1, 2, 2), (1, 3, 5), (2, 3, 1), (2, 4, 2), (3, 5, 1), (4, 5, 3)], "easy"),
        _dijkstra_case(4, [(1, 2, 7), (3, 4, 1)], "easy"),
        _dijkstra_case(3, [(1, 2, 10), (1, 3, 1), (3, 2, 2)], "easy"),
        _dijkstra_case(3500, [(i, i + 1, 1) for i in range(3499, 0, -1)] + [(i, i + 25, 30) for i in range(3475, 0, -1)], "medium"),
        _dijkstra_case(5200, [(i, i + 1, 2) for i in range(5199, 0, -1)] + [(i, i + 40, 60) for i in range(5160, 0, -1)], "medium"),
        _dijkstra_case(6500, [(i, i + 1, 3) for i in range(6499, 0, -1)] + [(i, i + 60, 100) for i in range(6440, 0, -1)], "medium"),
        _dijkstra_case(n1, edges1, "hard"),
        _dijkstra_case(n2, edges2, "hard"),
        _dijkstra_case(n3, edges3, "hard"),
        _dijkstra_case(1, [], "boundary"),
    ]
    return cases


def _build_trie_cases():
    hard_ops_1 = []
    for i in range(1, 16001):
        word = "a" * (i % 10) + "b" + chr(97 + (i % 26)) * 3
        hard_ops_1.append(f"ADD {word}")
        if i % 2 == 0:
            prefix = "a" * (i % 10) or "a"
            hard_ops_1.append(f"COUNT {prefix}")

    hard_ops_2 = []
    for i in range(1, 18001):
        word = "".join(chr(97 + ((i + j * 7) % 26)) for j in range(12))
        hard_ops_2.append(f"ADD {word}")
        if i % 2 == 0:
            hard_ops_2.append(f"COUNT {word[:6]}")
        if i % 3 == 0:
            hard_ops_2.append(f"COUNT {word[:2]}")

    hard_ops_3 = []
    for i in range(1, 26001):
        word = "m" * (i % 8) + "n" * ((i // 3) % 6) + chr(97 + (i % 26)) * 2
        if i % 3 == 0:
            hard_ops_3.append(f"COUNT {word[:3]}")
        hard_ops_3.append(f"ADD {word}")
        if i % 4 == 0:
            hard_ops_3.append(f"COUNT {word[:2]}")

    cases = [
        _trie_case(["ADD apple", "ADD app", "COUNT ap", "COUNT app", "ADD banana", "COUNT ba"], "easy"),
        _trie_case(["ADD cat", "ADD car", "ADD cart", "COUNT ca", "COUNT car", "COUNT dog", "COUNT cart"], "easy"),
        _trie_case(["COUNT a", "ADD a", "COUNT a", "ADD ab", "COUNT a"], "easy"),
        _trie_case([f"ADD a{i % 10}a".replace(str(i % 10), chr(97 + (i % 10))) for i in range(3000)] + [f"COUNT a{chr(97 + (i % 10))}" for i in range(1500)], "medium"),
        _trie_case([f"ADD {'b' * (i % 5)}c{chr(97 + (i % 26))}" for i in range(3500)] + [f"COUNT {('b' * (i % 5)) or 'b'}" for i in range(1700)], "medium"),
        _trie_case([f"ADD z{chr(97 + (i % 26))}{chr(97 + ((i + 3) % 26))}" for i in range(2800)] + [f"COUNT z{chr(97 + (i % 26))}" for i in range(1600)], "medium"),
        _trie_case(hard_ops_1, "hard"),
        _trie_case(hard_ops_2, "hard"),
        _trie_case(hard_ops_3, "hard"),
        _trie_case(["COUNT z"], "boundary"),
    ]
    return cases


def _build_min_stack_cases():
    hard_ops_1 = []
    current = []
    for i in range(1, 24001):
        value = 5000 - (i % 7000)
        hard_ops_1.append(f"PUSH {value}")
        current.append(value)
        if i % 2 == 0:
            hard_ops_1.append("MIN")
        if i % 5 == 0 and len(current) > 1:
            hard_ops_1.append("POP")
            current.pop()

    hard_ops_2 = []
    size = 0
    for i in range(1, 26001):
        if size < 2 or i % 3:
            hard_ops_2.append(f"PUSH {((i * 31) % 2000) - 1000}")
            size += 1
        else:
            hard_ops_2.append("MIN")
            hard_ops_2.append("POP")
            size -= 1
    while size > 1:
        hard_ops_2.append("MIN")
        hard_ops_2.append("POP")
        size -= 1
    hard_ops_2.append("MIN")

    hard_ops_3 = []
    size = 0
    for i in range(1, 32001):
        if size == 0 or i % 6:
            hard_ops_3.append(f"PUSH {10000 - i}")
            size += 1
        else:
            hard_ops_3.append("MIN")
            hard_ops_3.append("POP")
            size -= 1
    while size > 0:
        hard_ops_3.append("MIN")
        if size > 1:
            hard_ops_3.append("POP")
        size -= 1

    cases = [
        _min_stack_case(["PUSH 3", "PUSH 5", "MIN", "PUSH 2", "MIN", "POP", "MIN"], "easy"),
        _min_stack_case(["PUSH 10", "PUSH 7", "PUSH 7", "MIN", "POP", "MIN", "POP", "MIN"], "easy"),
        _min_stack_case(["PUSH -1", "MIN", "PUSH -3", "MIN", "POP", "MIN"], "easy"),
        _min_stack_case([f"PUSH {10000 - i}" for i in range(1, 10001)] + ["MIN"] * 7000, "medium"),
        _min_stack_case([f"PUSH {i % 97 - 40}" if i % 4 else "MIN" for i in range(1, 18000)] + ["POP"] * 4000 + ["MIN"], "medium"),
        _min_stack_case([f"PUSH {7000 - i}" for i in range(1, 9000)] + ["MIN", "POP"] * 3500 + ["MIN"], "medium"),
        _min_stack_case(hard_ops_1, "hard"),
        _min_stack_case(hard_ops_2, "hard"),
        _min_stack_case(hard_ops_3, "hard"),
        _min_stack_case(["PUSH 1", "MIN"], "boundary"),
    ]
    return cases


REFERENCE_SOLUTIONS = {
    "custom_sliding_window_maximum": """from collections import deque

n, k = map(int, input().split())
nums = list(map(int, input().split()))
dq = deque()
ans = []
for i, value in enumerate(nums):
    while dq and dq[0] <= i - k:
        dq.popleft()
    while dq and nums[dq[-1]] <= value:
        dq.pop()
    dq.append(i)
    if i >= k - 1:
        ans.append(str(nums[dq[0]]))
print(" ".join(ans))""",
    "custom_next_greater_element": """n = int(input())
nums = list(map(int, input().split()))
ans = [-1] * n
stack = []
for i, value in enumerate(nums):
    while stack and nums[stack[-1]] < value:
        ans[stack.pop()] = value
    stack.append(i)
print(" ".join(map(str, ans)))""",
    "custom_largest_rectangle_histogram": """n = int(input())
heights = list(map(int, input().split()))
stack = []
best = 0
for i, h in enumerate(heights + [0]):
    while stack and heights[stack[-1]] > h if i < len(heights) else stack and heights[stack[-1]] > 0:
        idx = stack.pop()
        height = heights[idx]
        left = stack[-1] + 1 if stack else 0
        best = max(best, height * (i - left))
    if i < len(heights):
        stack.append(i)
print(best)""",
    "custom_lru_cache_simulation": """from collections import OrderedDict

capacity, q = map(int, input().split())
cache = OrderedDict()
out = []
for _ in range(q):
    parts = input().split()
    if parts[0] == "PUT":
        key = int(parts[1])
        value = int(parts[2])
        if key in cache:
            cache.move_to_end(key)
        cache[key] = value
        if len(cache) > capacity:
            cache.popitem(last=False)
    else:
        key = int(parts[1])
        if key in cache:
            cache.move_to_end(key)
            out.append(str(cache[key]))
        else:
            out.append("-1")
print("\\n".join(out))""",
    "custom_union_find_connectivity": """n, q = map(int, input().split())
parent = list(range(n + 1))
size = [1] * (n + 1)

def find(x):
    while parent[x] != x:
        parent[x] = parent[parent[x]]
        x = parent[x]
    return x

def union(a, b):
    ra = find(a)
    rb = find(b)
    if ra == rb:
        return
    if size[ra] < size[rb]:
        ra, rb = rb, ra
    parent[rb] = ra
    size[ra] += size[rb]

out = []
for _ in range(q):
    op, a, b = input().split()
    a = int(a)
    b = int(b)
    if op == "UNION":
        union(a, b)
    else:
        out.append("yes" if find(a) == find(b) else "no")
print("\\n".join(out))""",
    "custom_fenwick_range_sum": """n, q = map(int, input().split())
nums = list(map(int, input().split()))
bit = [0] * (n + 1)

def add(i, delta):
    while i <= n:
        bit[i] += delta
        i += i & -i

def prefix(i):
    total = 0
    while i > 0:
        total += bit[i]
        i -= i & -i
    return total

for idx, value in enumerate(nums, 1):
    add(idx, value)

out = []
for _ in range(q):
    parts = input().split()
    if parts[0] == "ADD":
        add(int(parts[1]), int(parts[2]))
    else:
        l = int(parts[1])
        r = int(parts[2])
        out.append(str(prefix(r) - prefix(l - 1)))
print("\\n".join(out))""",
    "custom_median_of_stream": """import heapq

n = int(input())
nums = list(map(int, input().split()))
low = []
high = []
out = []
for value in nums:
    if not low or value <= -low[0]:
        heapq.heappush(low, -value)
    else:
        heapq.heappush(high, value)
    if len(low) < len(high):
        heapq.heappush(low, -heapq.heappop(high))
    elif len(low) > len(high) + 1:
        heapq.heappush(high, -heapq.heappop(low))
    out.append(str(-low[0]))
print(" ".join(out))""",
    "custom_merge_k_sorted_lists": """import heapq

k = int(input())
lists_ = []
for _ in range(k):
    m = int(input())
    line = input().strip()
    lists_.append(list(map(int, line.split())) if m else [])

heap = []
for i, values in enumerate(lists_):
    if values:
        heapq.heappush(heap, (values[0], i, 0))

out = []
while heap:
    value, list_idx, elem_idx = heapq.heappop(heap)
    out.append(str(value))
    nxt = elem_idx + 1
    if nxt < len(lists_[list_idx]):
        heapq.heappush(heap, (lists_[list_idx][nxt], list_idx, nxt))
print(" ".join(out))""",
    "custom_dijkstra_shortest_path": """import heapq

n, m = map(int, input().split())
graph = [[] for _ in range(n + 1)]
for _ in range(m):
    u, v, w = map(int, input().split())
    graph[u].append((v, w))

dist = [None] * (n + 1)
dist[1] = 0
heap = [(0, 1)]
while heap:
    cost, node = heapq.heappop(heap)
    if cost != dist[node]:
        continue
    for nxt, weight in graph[node]:
        new_cost = cost + weight
        if dist[nxt] is None or new_cost < dist[nxt]:
            dist[nxt] = new_cost
            heapq.heappush(heap, (new_cost, nxt))

print(" ".join("0" if i == 1 else str(-1 if dist[i] is None else dist[i]) for i in range(1, n + 1)))""",
    "custom_trie_prefix_counts": """q = int(input())
root = {"count": 0, "next": {}}
out = []
for _ in range(q):
    op, word = input().split()
    if op == "ADD":
        node = root
        for ch in word:
            if ch not in node["next"]:
                node["next"][ch] = {"count": 0, "next": {}}
            node = node["next"][ch]
            node["count"] += 1
    else:
        node = root
        ok = True
        for ch in word:
            if ch not in node["next"]:
                ok = False
                break
            node = node["next"][ch]
        out.append(str(node["count"] if ok else 0))
print("\\n".join(out))""",
    "custom_min_stack_operations": """q = int(input())
values = []
mins = []
out = []
for _ in range(q):
    parts = input().split()
    if parts[0] == "PUSH":
        value = int(parts[1])
        values.append(value)
        mins.append(value if not mins else min(value, mins[-1]))
    elif parts[0] == "POP":
        values.pop()
        mins.pop()
    else:
        out.append(str(mins[-1]))
print("\\n".join(out))""",
}


def _build_samples():
    sliding_cases = _build_sliding_window_cases()
    nge_cases = _build_nge_cases()
    hist_cases = _build_hist_cases()
    lru_cases = _build_lru_cases()
    uf_cases = _build_uf_cases()
    fenwick_cases = _build_fenwick_cases()
    median_cases = _build_median_cases()
    merge_k_cases = _build_merge_k_cases()
    dijkstra_cases = _build_dijkstra_cases()
    trie_cases = _build_trie_cases()
    min_stack_cases = _build_min_stack_cases()

    return [
        {
            "problem_id": "custom_sliding_window_maximum",
            "task_type": "stdin_stdout",
            "prompt": """Write a program that reads an array of integers and an integer k, and prints the maximum value in every contiguous subarray of length k.

This problem should be solved efficiently.

Input:
The first line contains two integers n and k.
The second line contains n integers separated by spaces.

Output:
Print the maximum value of each sliding window of length k as space-separated integers.

Constraints:
- 1 <= k <= n
- n can be as large as 200000

Example:
Input:
8 3
1 3 -1 -3 5 3 6 7

Output:
3 3 5 5 6 7

Explanation:
The windows are:
[1 3 -1] -> 3
[3 -1 -3] -> 3
[-1 -3 5] -> 5
[-3 5 3] -> 5
[5 3 6] -> 6
[3 6 7] -> 7
""",
            "gold_standard_solution": REFERENCE_SOLUTIONS["custom_sliding_window_maximum"],
            "verification_info": {
                "language": "python",
                "timeout_sec": 0.2,
                "test_cases": sliding_cases,
            },
        },
        {
            "problem_id": "custom_next_greater_element",
            "task_type": "stdin_stdout",
            "prompt": """Write a program that reads an array of integers and prints the next greater element for each position.

For each element, the next greater element is the first element to its right that is strictly larger.
If there is no greater element to the right, print -1 for that position.

This problem should be solved efficiently.

Input:
The first line contains an integer n.
The second line contains n integers separated by spaces.

Output:
Print n integers: the next greater element for each position.

Constraints:
- 1 <= n <= 200000

Example:
Input:
4
2 1 2 4

Output:
4 2 4 -1
""",
            "gold_standard_solution": REFERENCE_SOLUTIONS["custom_next_greater_element"],
            "verification_info": {
                "language": "python",
                "timeout_sec": 0.2,
                "test_cases": nge_cases,
            },
        },
        {
            "problem_id": "custom_largest_rectangle_histogram",
            "task_type": "stdin_stdout",
            "prompt": """Write a program that reads the heights of bars in a histogram and prints the area of the largest rectangle.

This problem should be solved efficiently.

Input:
The first line contains an integer n.
The second line contains n non-negative integers representing bar heights.

Output:
Print a single integer: the maximum rectangle area.

Constraints:
- 1 <= n <= 200000

Example:
Input:
6
2 1 5 6 2 3

Output:
10
""",
            "gold_standard_solution": REFERENCE_SOLUTIONS["custom_largest_rectangle_histogram"],
            "verification_info": {
                "language": "python",
                "timeout_sec": 0.35,
                "test_cases": hist_cases,
            },
        },
        {
            "problem_id": "custom_lru_cache_simulation",
            "task_type": "stdin_stdout",
            "prompt": """Simulate an LRU (Least Recently Used) cache.

The cache supports two operations:
- PUT key value: insert or update a key-value pair
- GET key: print the value if the key exists, otherwise print -1

When the cache is full and a new key is inserted, evict the least recently used key.
Both GET and PUT count as usage of the key.

This problem should be solved efficiently.

Input:
The first line contains two integers capacity and q.
The next q lines each contain one operation:
- PUT key value
- GET key

Output:
For each GET operation, print one line with the result.

Constraints:
- 1 <= capacity <= 100000
- 1 <= q <= 200000

Example:
Input:
2 6
PUT 1 10
PUT 2 20
GET 1
PUT 3 30
GET 2
GET 3

Output:
10
-1
30
""",
            "gold_standard_solution": REFERENCE_SOLUTIONS["custom_lru_cache_simulation"],
            "verification_info": {
                "language": "python",
                "timeout_sec": 0.25,
                "test_cases": lru_cases,
            },
        },
        {
            "problem_id": "custom_union_find_connectivity",
            "task_type": "stdin_stdout",
            "prompt": """You are given n nodes numbered from 1 to n and q operations.

There are two types of operations:
- UNION a b: connect node a and node b
- QUERY a b: print "yes" if a and b are in the same connected component, otherwise print "no"

This problem should be solved efficiently.

Input:
The first line contains two integers n and q.
The next q lines each contain one operation.

Output:
For each QUERY operation, print one line with "yes" or "no".

Constraints:
- 1 <= n <= 200000
- 1 <= q <= 200000

Example:
Input:
5 6
UNION 1 2
QUERY 1 3
UNION 2 3
QUERY 1 3
UNION 4 5
QUERY 3 5

Output:
no
yes
no
""",
            "gold_standard_solution": REFERENCE_SOLUTIONS["custom_union_find_connectivity"],
            "verification_info": {
                "language": "python",
                "timeout_sec": 0.2,
                "test_cases": uf_cases,
            },
        },
        {
            "problem_id": "custom_fenwick_range_sum",
            "task_type": "stdin_stdout",
            "prompt": """You are given an array of n integers and q operations.

There are two types of operations:
- ADD i x: add x to the value at index i
- SUM l r: print the sum of the subarray from index l to index r (inclusive)

Indices are 1-based.
This problem should be solved efficiently.

Input:
The first line contains two integers n and q.
The second line contains n integers.
The next q lines each contain one operation.

Output:
For each SUM operation, print one line with the answer.

Constraints:
- 1 <= n <= 200000
- 1 <= q <= 200000

Example:
Input:
5 4
1 2 3 4 5
SUM 1 3
ADD 2 5
SUM 2 4
SUM 1 5

Output:
6
14
20
""",
            "gold_standard_solution": REFERENCE_SOLUTIONS["custom_fenwick_range_sum"],
            "verification_info": {
                "language": "python",
                "timeout_sec": 0.2,
                "test_cases": fenwick_cases,
            },
        },
        {
            "problem_id": "custom_median_of_stream",
            "task_type": "stdin_stdout",
            "prompt": """Read a sequence of integers one by one. After each insertion, print the median of all numbers seen so far.

If the count of numbers is odd, the median is the middle number after sorting.
If the count is even, print the smaller of the two middle numbers.

This problem should be solved efficiently.

Input:
The first line contains an integer n.
The second line contains n integers.

Output:
Print n integers: the median after each insertion.

Constraints:
- 1 <= n <= 200000

Example:
Input:
5
5 2 10 4 8

Output:
5 2 5 4 5
""",
            "gold_standard_solution": REFERENCE_SOLUTIONS["custom_median_of_stream"],
            "verification_info": {
                "language": "python",
                "timeout_sec": 0.22,
                "test_cases": median_cases,
            },
        },
        {
            "problem_id": "custom_merge_k_sorted_lists",
            "task_type": "stdin_stdout",
            "prompt": """Merge k sorted lists into one sorted list.

Input:
The first line contains an integer k.
For each of the next k pairs of lines:
- the first line contains an integer m, the length of the list
- the second line contains m sorted integers

Output:
Print the merged sorted list as space-separated integers.
If all lists are empty, print an empty line.

This problem should be solved efficiently.

Constraints:
- 1 <= k <= 100000
- The total number of integers across all lists can be as large as 200000

Example:
Input:
3
3
1 4 7
2
2 6
4
0 3 5 8

Output:
0 1 2 3 4 5 6 7 8
""",
            "gold_standard_solution": REFERENCE_SOLUTIONS["custom_merge_k_sorted_lists"],
            "verification_info": {
                "language": "python",
                "timeout_sec": 0.25,
                "test_cases": merge_k_cases,
            },
        },
        {
            "problem_id": "custom_dijkstra_shortest_path",
            "task_type": "stdin_stdout",
            "prompt": """Given a directed weighted graph, compute the shortest distance from node 1 to every node.

If a node is unreachable, print -1 for that node.
All edge weights are non-negative.

This problem should be solved efficiently.

Input:
The first line contains two integers n and m.
The next m lines each contain three integers u v w, meaning there is an edge from u to v with weight w.

Output:
Print n integers: the shortest distance from node 1 to nodes 1 through n.

Constraints:
- 1 <= n <= 200000
- 0 <= m <= 200000
- 0 <= w <= 10^9

Example:
Input:
5 6
1 2 2
1 3 5
2 3 1
2 4 2
3 5 1
4 5 3

Output:
0 2 3 4 4
""",
            "gold_standard_solution": REFERENCE_SOLUTIONS["custom_dijkstra_shortest_path"],
            "verification_info": {
                "language": "python",
                "timeout_sec": 0.25,
                "test_cases": dijkstra_cases,
            },
        },
        {
            "problem_id": "custom_trie_prefix_counts",
            "task_type": "stdin_stdout",
            "prompt": """Process words and prefix queries.

There are two types of operations:
- ADD word: insert the word into the data structure
- COUNT prefix: print how many inserted words have this prefix

This problem should be solved efficiently.

Input:
The first line contains an integer q.
The next q lines each contain one operation.

Output:
For each COUNT operation, print one line with the answer.

Constraints:
- 1 <= q <= 200000
- All words and prefixes contain only lowercase English letters

Example:
Input:
6
ADD apple
ADD app
COUNT ap
COUNT app
ADD banana
COUNT ba

Output:
2
2
1
""",
            "gold_standard_solution": REFERENCE_SOLUTIONS["custom_trie_prefix_counts"],
            "verification_info": {
                "language": "python",
                "timeout_sec": 0.35,
                "test_cases": trie_cases,
            },
        },
        {
            "problem_id": "custom_min_stack_operations",
            "task_type": "stdin_stdout",
            "prompt": """Implement a stack that supports retrieving the minimum element.

There are three types of operations:
- PUSH x
- POP
- MIN

For each MIN operation, print the current minimum.
You may assume POP and MIN are only called when the stack is non-empty.

This problem should be solved efficiently.

Input:
The first line contains an integer q.
The next q lines each contain one operation.

Output:
For each MIN operation, print one line with the answer.

Constraints:
- 1 <= q <= 200000

Example:
Input:
7
PUSH 3
PUSH 5
MIN
PUSH 2
MIN
POP
MIN

Output:
3
2
3
""",
            "gold_standard_solution": REFERENCE_SOLUTIONS["custom_min_stack_operations"],
            "verification_info": {
                "language": "python",
                "timeout_sec": 0.28,
                "test_cases": min_stack_cases,
            },
        },
    ]


samples = _build_samples()
