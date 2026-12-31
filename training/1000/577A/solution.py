n , m = map(int, input().split())
count = 0
for i in range(1,n+1):
    if m / i <= n and m % i == 0:
        count += 1
print(count)