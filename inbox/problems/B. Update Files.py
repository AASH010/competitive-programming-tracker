
test_cases = int(input())

for _ in range(test_cases):
    n, k = map(int, input().split())

    device = 1
    hours = 0

    if n == 1:
        print(0)
        continue
    while device < n and device < k:
        device += device
        hours += 1
    if device < n:
        hours += (n - device + k - 1) // k

    print(hours)