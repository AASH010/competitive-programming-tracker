a = input()
b = input()
c = str(int(a) + int(b))

for i in range(len(c)):
    if "0" in c:
        c = c.replace("0", "")
    if "0" in a:
        a = a.replace("0", "")
    if "0" in b:
        b = b.replace("0", "")

second = int(a) + int(b)

if int(c) == second:
    print("YES")
else:
    print("NO")
    