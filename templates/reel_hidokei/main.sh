cd /root/hidokei
THR=.04 python3 run.py fr 80 7 0:160:8,4:160:8,2:160:4,1:160:2 >> log1 2>&1
THR=.03 python3 run.py frh 100 10 156:229:4 >> log2 2>&1
