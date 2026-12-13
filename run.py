import sys,json,csv
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(ROOT/'src'))
from syntax_checker import check_program, SyntaxErrorCheck
cases=json.loads((ROOT/'tests'/'cases.json').read_text())
rows=[]
for case in cases:
    try:check_program(case['source']); actual='ACCEPT';msg='accepted'
    except (SyntaxErrorCheck,ValueError,TypeError) as error: actual='REJECT';msg=str(error)
    passed=actual==case['expected']
    rows.append([case['id'],case['label'],case['expected'],actual,'PASS' if passed else 'FAIL',msg.replace('\n',' ')])
with (ROOT/'results'/'test_results.csv').open('w',newline='') as f:
    w=csv.writer(f);w.writerow(['id','case','expected','actual','pass','diagnostic']);w.writerows(rows)
for r in rows:print(f'{r[0]:>2} {r[4]:<4} {r[2]:<6} {r[3]:<6} {r[1]}: {r[5][:70]}')
print('PASS',sum(r[4]=='PASS' for r in rows),'/',len(rows))
if any(r[4]!='PASS' for r in rows):sys.exit(1)
