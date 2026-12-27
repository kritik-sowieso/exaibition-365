"""Compute the published summary using only non-identifying grouped counts."""
import csv
from pathlib import Path

DATA = Path(__file__).resolve().parent / "results"
DOMAINS = ("기획 의도", "연계 활동", "시기 비교")
def read(file):
    with (DATA/file).open(encoding="utf-8-sig",newline="") as stream:
        return list(csv.DictReader(stream))

def check(cond,msg):
    if not cond:
        raise ValueError(msg)

def usable(score, supported, major):
    if type(score) is not int or score not in range(5):
        raise ValueError("score must be an integer from 0 through 4")
    if type(supported) is not bool or type(major) is not bool:
        raise ValueError("support and major error must both be judged")
    return score >= 3 and supported and not major

def report():
    rows = read("exp08-curator.csv")
    check(tuple(r["task"] for r in rows)==DOMAINS,"EXP-08 domains")
    print("EXP-08 / 기획자 1명 / 조건별 실무 활용 답안")
    for r in rows:
        n,a,b,both = (int(r[c]) for c in ("n","C5","B0FS","both"))
        check(n==4 and max(0,a+b-n)<=both<=min(a,b)<=max(a,b)<=n,r["task"])
        print(f'{r["task"]}   C5 {a}/{n}   예시 B0 {b}/{n}')
    c,e,j = (sum(int(r[c]) for r in rows) for c in ("C5","B0FS","both"))
    print(f"전체    C5 {c}/12    예시 B0 {e}/12    공통 {j}    단독 {c-j}, {e-j}    둘 다 미충족 {12-c-e+j}")
    machine = read("exp08-format.csv")
    arms = ["B0","B0FS","B128","C5168"]
    check(len(machine)==12 and {(r["task"],r["arm"]) for r in machine}=={(d,a) for d in DOMAINS for a in arms},"EXP-08 matrix")
    for r in machine:
        n,eos,raw,post,valid,total=(int(r[k]) for k in ("n","eos","raw","post","valid","total"))
        check(0<=raw<=post<=eos<=n==4 and 0<=valid<=total,"invalid counts")
    print("EXP-08 / 원출력 형식, 규칙 보완 후, 입력에 존재하는 인용 번호")
    for arm in arms:
        raw,post,valid,total=(sum(int(r[k]) for r in machine if r["arm"]==arm) for k in ("raw","post","valid","total"))
        print(f"{arm:8} {raw}/12   {post}/12   {valid}/{total}")
    print("EXP-09 / 같은 문항 재사용 / AI 평가 / 적합성, 인용 지지, 중대 오류, 실무 활용")
    grouped=read("exp09-counts.csv")
    check(len(grouped)==15 and {(r["task"],r["model"]) for r in grouped}=={(d,a) for d in DOMAINS for a in [*arms,"C5+16"]},"EXP-09 matrix")
    for r in grouped:
        n,score,support,major,ok,raw,stop=(int(r[k]) for k in ("n","points","support","major","usable","raw","complete"))
        check(n==4 and 0<=ok<=support<=n and 0<=major<=n-ok and 3*ok<=score<=4*n and 0<=raw<=stop<=n,"invalid counts")
    for arm in [*arms,"C5+16"]:
        score,support,major,ok=(sum(int(r[k]) for r in grouped if r["model"]==arm) for k in ("points","support","major","usable"))
        print(f"{arm:8} {score}/48   {support}/12   {major}/12   {ok}/12")
if __name__ == "__main__":
    report()
