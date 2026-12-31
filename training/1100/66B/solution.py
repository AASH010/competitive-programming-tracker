n = int(input())
parts = list(map(int, input().split()))
best = 1
if len(parts) == 1:
    print('1')
    exit()
for i in range(n):
    current = 1
    left = 1
    right = 1
    ni = i
    while left <= i:
        
        if parts[i - left] <= parts[ni]:
            current += 1
            left += 1
            ni -= 1
        else:
            break
    ni = i
    while right + i <= n-1:
        
        if parts[i + right] <= parts[ni]:
            current += 1
            right += 1
            ni += 1
        else:
            break
    best = max(best, current)
print(best)