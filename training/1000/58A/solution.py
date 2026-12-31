
s = list(input())
count = 0
word = ["h","e","l","l","o"]
for i in s:
    if i == word[count]:
        count += 1
        if count == 5:
           break
if count == 5:
    print('YES')
else:
    print('NO')
