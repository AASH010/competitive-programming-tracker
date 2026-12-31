test_cases = int(input())
for _ in range(test_cases):
    a, d, l, r, k = map(int, input().split())
    if a < l or a > r:
        for _ in range(k-1):
#            print("test = ", a)
            a += d
            if a >= l and a <= r:
                a = r + 1
#        print("test2 = ", a)
    else:
        a = r + 1
        for _ in range(k-1):
            a += d
    print(a)