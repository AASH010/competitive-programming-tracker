n = int(input())
negX = []
posX = []
count = 0
for _ in range(n):
    a, b = map(int, input().split())
    if int(a) < 0:
        negX.append((a, b))
    else:
        posX.append((a, b))
'''
v = max(len(negX), len(posX))
l = len(negX) + len(posX)
'''
negX.sort(key=lambda x: x[0], reverse=True)


posX.sort(key=lambda x: x[0])


neg_apples = [item[1] for item in negX]
pos_apples = [item[1] for item in posX]

if len(neg_apples) == 0:
    print(pos_apples[0])
    exit()
if len(pos_apples) == len(neg_apples):
    print(sum(pos_apples) + sum(neg_apples))
if len(pos_apples) > len(neg_apples):
    count = sum(neg_apples) + sum(pos_apples[:len(neg_apples) + 1])
    print(count)
if len(pos_apples) < len(neg_apples):
    count = sum(pos_apples) + sum(neg_apples[:len(pos_apples) + 1])
    print(count)


 