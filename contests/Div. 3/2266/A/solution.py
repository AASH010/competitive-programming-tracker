n = int(input())
for i in range(n):
    p = int(input())
    a = sorted(list(map(int,input().split())))

    if a[0] - p == 0:
        print("0")
    else:
        print(abs(a[0] - p))