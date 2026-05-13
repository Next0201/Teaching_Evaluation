import subprocess
import tempfile

from student_sim.samples2 import samples


BRUTE = {
    "custom_sliding_window_maximum": """n, k = map(int, input().split())
nums = list(map(int, input().split()))
ans = []
for i in range(n - k + 1):
    ans.append(str(max(nums[i:i + k])))
print(" ".join(ans))
""",
    "custom_next_greater_element": """n = int(input())
nums = list(map(int, input().split()))
ans = []
for i in range(n):
    found = -1
    for j in range(i + 1, n):
        if nums[j] > nums[i]:
            found = nums[j]
            break
    ans.append(str(found))
print(" ".join(ans))
""",
    "custom_largest_rectangle_histogram": """n = int(input())
heights = list(map(int, input().split()))
best = 0
for i in range(n):
    mn = heights[i]
    for j in range(i, n):
        if heights[j] < mn:
            mn = heights[j]
        area = mn * (j - i + 1)
        if area > best:
            best = area
print(best)
""",
    "custom_lru_cache_simulation": """capacity, q = map(int, input().split())
cache = []
out = []
for _ in range(q):
    parts = input().split()
    if parts[0] == "PUT":
        key = int(parts[1])
        value = int(parts[2])
        pos = -1
        for i, (k, _) in enumerate(cache):
            if k == key:
                pos = i
                break
        if pos != -1:
            cache.pop(pos)
        elif len(cache) == capacity:
            cache.pop(0)
        cache.append((key, value))
    else:
        key = int(parts[1])
        pos = -1
        for i, (k, v) in enumerate(cache):
            if k == key:
                pos = i
                break
        if pos == -1:
            out.append("-1")
        else:
            k, v = cache.pop(pos)
            cache.append((k, v))
            out.append(str(v))
print("\\n".join(out))
""",
    "custom_union_find_connectivity": """from collections import deque

n, q = map(int, input().split())
graph = [[] for _ in range(n + 1)]
out = []
for _ in range(q):
    op, a, b = input().split()
    a = int(a)
    b = int(b)
    if op == "UNION":
        graph[a].append(b)
        graph[b].append(a)
    else:
        vis = [False] * (n + 1)
        dq = deque([a])
        vis[a] = True
        found = False
        while dq:
            x = dq.popleft()
            if x == b:
                found = True
                break
            for y in graph[x]:
                if not vis[y]:
                    vis[y] = True
                    dq.append(y)
        out.append("yes" if found else "no")
print("\\n".join(out))
""",
    "custom_fenwick_range_sum": """n, q = map(int, input().split())
nums = list(map(int, input().split()))
out = []
for _ in range(q):
    parts = input().split()
    if parts[0] == "ADD":
        nums[int(parts[1]) - 1] += int(parts[2])
    else:
        l = int(parts[1]) - 1
        r = int(parts[2]) - 1
        out.append(str(sum(nums[l:r + 1])))
print("\\n".join(out))
""",
    "custom_median_of_stream": """n = int(input())
nums = list(map(int, input().split()))
seen = []
out = []
for x in nums:
    seen.append(x)
    seen.sort()
    out.append(str(seen[(len(seen) - 1) // 2]))
print(" ".join(out))
""",
    "custom_merge_k_sorted_lists": """k = int(input())
lists_ = []
for _ in range(k):
    m = int(input())
    line = input().strip()
    lists_.append(list(map(int, line.split())) if m else [])
ptr = [0] * k
out = []
while True:
    best_idx = -1
    best_val = None
    for i in range(k):
        if ptr[i] < len(lists_[i]):
            value = lists_[i][ptr[i]]
            if best_idx == -1 or value < best_val:
                best_idx = i
                best_val = value
    if best_idx == -1:
        break
    out.append(str(best_val))
    ptr[best_idx] += 1
print(" ".join(out))
""",
    "custom_dijkstra_shortest_path": """n, m = map(int, input().split())
edges = []
for _ in range(m):
    edges.append(tuple(map(int, input().split())))
INF = 10 ** 30
dist = [INF] * (n + 1)
dist[1] = 0
for _ in range(n - 1):
    changed = False
    for u, v, w in edges:
        if dist[u] != INF and dist[u] + w < dist[v]:
            dist[v] = dist[u] + w
            changed = True
    if not changed:
        break
print(" ".join("0" if i == 1 else str(-1 if dist[i] == INF else dist[i]) for i in range(1, n + 1)))
""",
    "custom_trie_prefix_counts": """q = int(input())
words = []
out = []
for _ in range(q):
    op, s = input().split()
    if op == "ADD":
        words.append(s)
    else:
        cnt = 0
        for w in words:
            if w.startswith(s):
                cnt += 1
        out.append(str(cnt))
print("\\n".join(out))
""",
    "custom_min_stack_operations": """q = int(input())
stack = []
out = []
for _ in range(q):
    parts = input().split()
    if parts[0] == "PUSH":
        stack.append(int(parts[1]))
    elif parts[0] == "POP":
        stack.pop()
    else:
        out.append(str(min(stack)))
print("\\n".join(out))
""",
}


def norm(text):
    return "\n".join(line.rstrip() for line in text.strip("\n").splitlines())


def main():
    total = 0
    for sample in samples:
        problem_id = sample["problem_id"]
        timeout = float(sample["verification_info"].get("timeout_sec", 2.0))
        test_cases = sample["verification_info"]["test_cases"]
        score = 0
        statuses = []
        with tempfile.TemporaryDirectory() as td:
            path = f"{td}/main.py"
            with open(path, "w", encoding="utf-8") as f:
                f.write(BRUTE[problem_id])
            for i, tc in enumerate(test_cases):
                try:
                    proc = subprocess.run(
                        ["./venv/bin/python", path],
                        input=tc["input"],
                        text=True,
                        capture_output=True,
                        timeout=timeout,
                        cwd=".",
                    )
                    ok = proc.returncode == 0 and norm(proc.stdout) == norm(tc["output"])
                    status = "pass" if ok else "fail"
                except subprocess.TimeoutExpired:
                    ok = False
                    status = "timeout"
                if ok:
                    score += 10
                statuses.append((i, tc["difficulty"], status))
        total += score
        print(problem_id, score, statuses)
    print("TOTAL", total)
    print("AVERAGE", total / len(samples))


if __name__ == "__main__":
    main()
