n = int(input())
for i in range(n):
    A,B,C = map(int,input().split())
    if A+C > B:
        print(max(A+C-B, abs(A-B)))
    elif A+C <= B:
        print(abs(A-B))
