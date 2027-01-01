

test_cases = int(input())

for _ in range(test_cases):

    n = int(input())
    a = list(map(int, input().split()))

    clapped = 0

    i = 0
    f = True
    while i <= n - 1:
        l = i - 1
        r = i + 1
        if l < 0 and r < n - 1:
            if abs(a[r] - a[i]) > 1:
                f = False
                break
            else:
                if a[r] - a[i] == 1:
                    clapped += 1
                    i += 1
                elif a[r] == a[i]:
                    clapped += 1
                    i += 1
                else:
                    i += 1
                    continue
        elif r > n - 1:
            if abs(a[l] - a[i]) > 1:
                f = False
                break
            else:
                if a[i] == a[l] or a[l] - a[i] == 1:
                    clapped += 1
                    i += 1
                else:
                    i += 1
                    continue
        else:
            if abs(a[r] - a[i]) > 1 or abs(a[l] - a[i]) > 1:
                f = False
                break
            else:
                if a[r] - a[i] == 1 and ((a[l] - a[i] == 1) or a[l] == a[i]):
                    clapped += 1
                    i += 1
                elif a[l] - a[i] == 1 and ((a[r] - a[i] == 1) or a[r] == a[i]):
                    clapped += 1
                    i += 1
                elif a[l] == a[i] == a[r]:
                    clapped += 1
                    i += 1
                else:
                    i += 1
                    continue
    if not f:
        print(-1)
    else:
        print(clapped)