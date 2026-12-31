n = int(input())
for i in range(n):
    N = int(input())
    Test = list(int(input()))
    if all(Test) == True:
        print("0")
    elif not all(Test) == True:
        print("0")
    elif any(Test) == True:
        