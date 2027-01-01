# bash pv.sh 名前 倍率 サンプル コマ 列
cd /root/hidokei; rm -rf pv/$1; python3 run.py pv/$1 $2 $3 $4 2>&1 | grep -E "^T |Error|error|Trace|line" | tail -${6:-8}; python3 sheet.py pv/$1 pv/$1.jpg $5
