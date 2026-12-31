n = int(input())
for _ in range(n) :
    s,c = input().split()
    s = int(s)
    ss = input()
    coin = 0
    for i in range(s//2):
        L = ss[i]
        R = ss[s-1-i]
        if L == R:
            continue
        else:
            if L == c or R == c:
                coin += 1
            else:
                coin += 2
    print(coin)