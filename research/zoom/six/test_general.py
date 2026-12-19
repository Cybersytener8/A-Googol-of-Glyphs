from general import query,encode,decode
if not __debug__:raise RuntimeError('enable assertions')
for d in (6,50):
    n=10**d
    for x,y in [(9,10),(n//2-1,n//2),(n//10-1,n//3),(n//7,n//5),(n-2,n-1)]:
        z=encode(d,x,y)
        assert decode(d,z)==(x,y)
        cost=(z^encode(d,x+1,y)).bit_count()
        assert 1<=cost<=8 and cost!=7
        if (x+1)%10 or (x+1)%(n//10)==0:assert cost<=6
        print(d,x,y,cost)
