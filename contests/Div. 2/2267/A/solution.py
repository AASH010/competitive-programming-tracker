n = int(input())
for _ in range(n) :
    s,c = input().split()
    s = int(s)
    ss = list(input())
    ss1 = ss[:s // 2]
    ss2 = ss[s - (s // 2):][::-1]
    coin = 0
    for i in range(len(ss1)):
        if ss1[i] == ss2[i]:
            continue
        else:
            if ss1[i] == c or ss2[i] == c:
                coin += 1
            else:
                coin += 2
    print(coin)