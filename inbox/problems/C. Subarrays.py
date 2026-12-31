test_cases = int(input())

for _ in range(test_cases):
    n, k = map(int, input().split())
    s = list(map(int, input().split()))
    sum = 0
    prefix_reminder = [0]
    count = 0
    for i in s:
        sum += i
        prefix_reminder.append(sum % k)
    left = 0
    right = k + 1
    counter = [0] * k
    while right <= n:
        counter[prefix_reminder[left]] += 1
        count += counter[prefix_reminder[right]]
        left += 1
        right += 1
    print(count)