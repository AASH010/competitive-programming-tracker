import math

n, m, x = map(int, input().split())
keyboard = {}
shifts = []
counts = 0

for r in range(1, n + 1):
    row = input().strip()
    for c in range(m):
        char = row[c]
        if char == "S":
            shifts.append((r, c))
        else:
            if char not in keyboard:
                keyboard[char] = []
            keyboard[char].append((r, c))

need_other = {}
for ch in keyboard:
    dist = []
    for r1, c1 in keyboard[ch]:
        for r2, c2 in shifts:
            distance = math.sqrt((r2 - r1)**2 + (c2 - c1)**2)
            dist.append(distance)
    if dist:
        need_other[ch] = min(dist) > x

q = int(input())
text = input().strip()

for t in text:
    if t.islower():
        if t not in keyboard:
            print("-1")
            exit()
    elif t.isupper():
        tl = t.lower()
        if tl not in keyboard or len(shifts) == 0:
            print("-1")
            exit()
        else:
            if need_other[tl]:
                counts += 1

print(counts)

"""
شرح الكود بعد التعديلات:

1) قراءة الكيبورد:
   - keyboard هو dictionary: كل حرف مربوط بـ list فيها كل الأماكن (r, c) اللي ظاهر فيها.
     كده لو الحرف اتكرر مبنفقدش أي مكان منهم (الكود القديم كان بيحتفظ بآخر مكان بس).
   - shifts هي list بأماكن كل زراير Shift.

2) حساب need_other (بيتعمل مرة واحدة قبل قراءة النص):
   - لكل حرف موجود على الكيبورد، بنجرب كل زوج (مكان للحرف، Shift)
     ونحسب المسافة الإقليدية بينهم.
   - بناخد أصغر مسافة (يعني أقرب زرار للحرف من أقرب Shift).
   - لو أصغر مسافة أكبر من x، يبقى الحرف الكبير ده محتاج الإيد التانية (True)، غير كده False.
   - لو مفيش Shift أصلا، dist بتبقى فاضية فمش بنسجل الحرف، وده مش مشكلة لأن
     أي حرف كبير في النص ساعتها بيطلع -1 قبل ما نوصل لـ need_other.

3) قراءة النص:
   - حرف صغير: لو مش موجود على الكيبورد نطبع -1 ونخرج.
   - حرف كبير: لو الحرف الصغير بتاعه مش موجود أو مفيش Shift نطبع -1 ونخرج،
     غير كده بنبص على need_other[tl] ولو True نزود counts بواحد.
   - كل حرف في النص بياخد عملية واحدة بس بدل ما نلف على كل الـ Shifts،
     وده اللي بيحل مشكلة الـ Time Limit.

4) الطباعة:
   - counts هو أقل عدد مرات هيحتاج فيها Vasya يستخدم الإيد التانية.
"""