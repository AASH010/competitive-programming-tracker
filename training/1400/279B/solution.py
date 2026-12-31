'''
time limit versoin
n, t = map(int, input().split())
books = list(map(int, input().split()))

max_count = []

for index in range(n):
    count = 0
    time_left = t

    for i in books[index:]:
        if time_left >= i:
            time_left -= i
            count += 1
        else:
            break

    max_count.append(count)

print(max(max_count))
'''

n, t = map(int, input().split())
books = list(map(int, input().split()))
start_indx = 0
totalTIME = 0
max_count = 0
for end_indx in range(n):
    totalTIME += books[end_indx]
    while totalTIME > t:
        totalTIME -= books[start_indx]
        start_indx += 1
    max_count = max(max_count, end_indx - start_indx + 1)
print(max_count)