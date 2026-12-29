N=160
ORDER=[f for off,st in ((0,8),(4,8),(2,4),(1,2)) for f in range(off,N,st)]
ORDER=[f for f in ORDER if f!=159]+[159]
