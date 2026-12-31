n, m = map(int, input().split())
matches =[]
total_lift = 0
count = 0
for _ in range(m):
    a, b = map(int, input().split())
    matches.append((a , b))
matches.sort(key=lambda x: x[1], reverse=True)
for x , y in matches:
    if n - x > 0:
        count += (x * y)
        n -= x
    else:
        count += (n * y)
        break
print(count)