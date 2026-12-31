'''
time limit versoin

n = int(input())
data_base = []
for _ in range(n):
    a = input()
    if a not in data_base:
        data_base.append(a)
        print("OK")
    else:
        results= sorted([x for x in data_base if x.startswith(a)], reverse= True)
        b = results[0]
        if b[-1].isdigit():
            c =int(b[-1]) + 1
            b = b.replace(b[-1],str(c))

        else:
            b = b + "1"
        data_base.append(b)
        print(b)

not important:

      c =int(b[-1]) + 1
        if type(b[-1]) == int:
'''

# accepted versoin


n = int(input())
data_base = {}
for _ in range(n):
    a = input()
    if a not in data_base:
        data_base[a] = 0
        print("OK")
    else:
        data_base[a] += 1
        b = a + str(data_base[a])
        data_base[b] = 0
        print(b)
