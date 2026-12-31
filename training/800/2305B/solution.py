t = int(input())

for _ in range(t):
    n, m = map(int, input().split())
    s = [input() for _ in range(n)]

    s.sort(key=lambda row: row.count('#'))

    flag = True

    for i in range(n - 1):
        for j in range(m):
            if s[i][j] == "#" and s[i + 1][j] == ".":
                flag = False
                break
        if not flag:
            break
    print("YES" if flag else "NO")