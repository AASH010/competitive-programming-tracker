n = int(input())
flag = False
for _ in range(n):
    price, quality = map(int, input().split())
    if price < quality:
        flag = True
if flag:
    print("Happy Alex")
else:
    print("Poor Alex")