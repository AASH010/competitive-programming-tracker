from collections import Counter

test_cases = int(input())

for _ in range(test_cases):
    n = int(input())
    a = list(map(int, input().split()))
    count = sum(a)
    prefix_sum = list()
    suffix_sum = list()
    cnt_ = 0
    cnt = 0
    for i in range(n):
        j = n - i - 1
        cnt_ += a[j]
        cnt += a[i]
        prefix_sum.append(cnt)
        suffix_sum.append(cnt_)
    
    freq = Counter(suffix_sum[:n - 2])

    ans = 0
    for k in range(n - 2):

        left = prefix_sum[k]
        if left + 1 != 0:

            if ((count - left) % (left + 1)) == 0:
                right = ((count - left) // (left + 1))
                ans += freq[right]

        else:

            if count == -1:
                ans += n - k - 2
    

        freq[suffix_sum[n -k -3]] -= 1        

        
    print(ans)