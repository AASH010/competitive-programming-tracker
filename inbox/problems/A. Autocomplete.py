s = input()
n = int(input())
words = []
for i in range(n):
    word = input()
    if word.startswith(s):
        words.append(word)
if len(words) == 0:
    print(s)
else:
    print(sorted(words)[0])