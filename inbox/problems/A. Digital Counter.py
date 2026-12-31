segments = {
    0: 0b1111110,
    1: 0b0110000,
    2: 0b1101101,
    3: 0b1111001,
    4: 0b0110011,
    5: 0b1011011,
    6: 0b1011111,
    7: 0b1110000,
    8: 0b1111111,
    9: 0b1111011
}
n = input().strip().zfill(2)
a, b = int(n[0]), int(n[1])
count = 0
for x in range(10):

    if (segments[x] & segments[a]) == segments[a] :
        count += 1
count1 = 0
for x in range(10):

    if (segments[x] & segments[b]) == segments[b] :
        count1 += 1
print(count * count1)