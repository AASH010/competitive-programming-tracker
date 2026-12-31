test_cases = int(input())

def T(x):
    y = (x * (x +1 )) // 2
    return y

for _ in range(test_cases):
    n, k = map(int, input().split())
    s = input()
    z = s.count("0")
    o = s.count("1")
    if z < o:
        x = min(k,z)
        z -= x
        o += x
    else:
        x = min(k,o)
        z += x
        o -= x
    print(1 + T(z) + T(o))