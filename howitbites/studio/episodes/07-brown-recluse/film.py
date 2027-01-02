# 7편 시간표: 0-79 바깥(장화)·물림, 80-735 몸속, 736-895 흉터·신발 털기. 896프레임 = 56박
from cam import shoot
NF=896
def frame(i):
    i=i%NF
    if 80<=i<736:
        from inner import inner
        a,g,c,h=inner(i); fl={96:.55,97:.25}.get(i,0); return shoot(a,g,c,h,fl,i if i in(360,361,362,363,366) else 0)
    from outer import outer
    return outer(i)
