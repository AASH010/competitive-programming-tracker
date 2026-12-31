n, a = map(int, input().split())
cities = list(map(int, input().split()))
distances = {}
total = 0

for i, city in enumerate(cities, start=1):
    if city == 1:
        dis = abs(i - a)
        distances[dis] = distances.get(dis, 0) + 1


for dis,count in distances.items():
    if dis == 0:
        total += count
    elif a - dis >= 1 and a + dis <= n:
        if count == 2:
            total += 2
    else:
        total += 1

print(total)
