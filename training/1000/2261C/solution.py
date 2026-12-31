test_cases = int(input())

for _ in range(test_cases):
    n = int(input())
    s = list(map(int, input().split()))
    even = 0
    odd = 0
    for i in s:
        if i % 2 == 0:
            even += 1
        else:
            odd += 1
    if even == 1 and odd == 1:
        print("Larpity")
    elif odd == 3 and even == 0:
        print("Larpity")
    else:
        print("Moggity")