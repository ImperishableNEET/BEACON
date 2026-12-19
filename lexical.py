"""Build a compact content-word index and a soft literary style prior."""
import re,math,struct
from collections import Counter
def build(data,vocab,voice,books,short,local):
    B=32768
    omit=set('REAL BEAUTIFUL THING EVERY DOES LOOK LOST FEEL THINK HEAR EVER AFRAID WAITING COME LOOKING WHAT WHY SLEEP FEEL HOW STILL LOVE HAPPY COLD REMEMBER ABOUT THE YOU AND FOR ARE WHY HOW CAN NOT WHO HAS HAD WAS SHE HIS HIM HER OUR DID GET ITS BUT NOW OUT TOO ANY LET ALL SAY MAY ABOUT WHAT WHEN WHICH WHERE COULD WOULD SHOULD THINK FEEL HAVE THAT THIS KNOW TELL YOUR DOES THERE MORE SOMETHING SOMEONE BEEN EVER AGAIN LIKE VERY MUCH WITH FROM WILL REALLY WANT JUST THEM THEY SOME INTO TODAY PLEASE TALK THING WERE DOING DONT ONLY ALSO THAN MYSELF YOURSELF'.split())
    def counts(rows):return Counter(t for _,s in rows for t in s)
    a=counts(voice+books+local)
    b=counts(short)
    sum_a=sum(a.values())/sum(b.values())
    idx={}
    for i,w in enumerate(vocab):
        if i>=6:
            score=round(19*math.log((a[i]+3)/(b[i]*sum_a+3)))
            data[83*B+16384+i]=max(-105,min(score,45))&255
        if i<6 or i>=3072 or len(w)<3 or not w.isalpha() or w in omit:continue
        h=0
        for c in w:h=(31*h+ord(c))&8191
        while h in idx:h=(h+1)&8191
        idx[h]=i
        struct.pack_into('<H',data,83*B+2*h,i)
    for w in 'BROTHER SISTER MOTHER FATHER DOG CAT BOOK JOB SCHOOL FRIEND'.split():
        if w in vocab:data[83*B+16384+vocab.index(w)]=(-110)&255
    for w in 'DOG CAT GAME STAR SHIP DREAM SONG BOOK BIRD'.split():
        if w not in vocab:continue
        h=0
        for c in w+'S':h=(31*h+ord(c))&8191
        while h in idx and vocab[idx[h]]!=w+'S':h=(h+1)&8191
        idx[h]=vocab.index(w)
        struct.pack_into('<H',data,83*B+2*h,idx[h])
