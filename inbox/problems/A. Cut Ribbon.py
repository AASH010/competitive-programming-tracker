n, a, b, c = map(int, input().split())

lengths = [a, b, c]

dp = [-1] * (n + 1)
dp[0] = 0

for i in range(1, n + 1):
    for j in lengths:
        if j <= i and dp[i - j] != -1:
            dp[i] = max(dp[i], dp[i - j] + 1)

print(dp[n])
