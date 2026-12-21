"""Check home in throwaway profiles. Run with python3 tests/qa/home_stage.py against local 4173."""
import os
from playwright.sync_api import sync_playwright

PORT = os.getenv("QA_PORT", "4173")
assert PORT in ("4173", "8852")
URL = f"http://127.0.0.1:{PORT}/"
LEVELS = [(0, "낯가림"), (40, "익숙해짐"), (120, "신뢰"), (260, "깊은 신뢰"), (450, "애정")]
CLOTHES = {
    False: ["labcoat", "labcoat", "blouse", "blouse", "cardigan"],
    True: ["labcoat", "cardigan", "cardigan", "cardigan", "bolero"],
}
# Days ago, seconds. Two logs on one day still count as a single day.
LOGS = [
    ([], 0, False),
    ([(0,119)], 0, False),
    ([(0,120)], 1, True),
    ([(1,140), (2,165), (2,150)], 2, False),
    ([(2,130)], 0, False),
    ([(0,180),(1,120),(2,119),(3,135)], 2, True),
]
SEED = """([points,logs])=>{
  const date=n=>new Date(Date.now()-n*86400000).toLocaleDateString("sv-SE");
  const manualLog=logs.map(([n,seconds])=>({date:date(n),seconds,questions:1}));
  localStorage.setItem('rehearsal-lab/v1',JSON.stringify({manualLog,
    flags:{'welcome:v2':true},lastGreetDate:date(0),
    habit:{affinity:points,bestStreak:logs.length?7:0,lastPracticeDate:manualLog[0]?.date??null}}));
}"""


def check(page, score, log_case):
    logs, streak, done = log_case
    page.evaluate(SEED, [score,logs])
    page.reload(wait_until="domcontentloaded")
    row = page.locator(".home-habit")
    row.wait_for()
    i = max(i for i,(lo,_) in enumerate(LEVELS) if score >= lo)
    lo, name = LEVELS[i]
    next_stage = LEVELS[i+1] if i+1 < len(LEVELS) else None
    hint = f"‘{next_stage[1]}’까지 {next_stage[0]-score}점" if next_stage else "가장 가까운 사이예요"
    progress = int(100*(score-lo)/(next_stage[0]-lo)+0.5) if next_stage else 100
    assert row.locator("dt").all_text_contents()==["친밀도","연속 연습","오늘"]
    values = row.locator("dd").all_inner_texts()
    assert values[0]==name and values[1].startswith(f"{streak}일"), (score,logs,values)
    assert ("연습 완료"==values[2]) if done else values[2].endswith("분")
    if logs:
        assert row.locator("small").inner_text()=="최고 7일"
    bar = page.get_by_role("progressbar",name="친밀도 단계 진행률")
    assert bar.get_attribute("aria-valuenow")==str(progress)
    assert bar.get_attribute("aria-valuetext")==hint==page.locator(".home-bond").inner_text()
    assert page.locator(".stage .mascot").get_attribute("data-wardrobe")==CLOTHES[done][i]
    assert page.locator(".stage-talk .bubble").count()>0
    assert page.locator("main button.primary").all_inner_texts()==["한 번 더 연습하기" if done else "오늘 연습 시작"]
    assert page.evaluate("JSON.parse(localStorage.getItem('rehearsal-lab/v1')).habit.affinity")==score


def main():
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path=os.getenv("CHROMIUM", "/usr/bin/chromium"),args=["--disable-webgl"])
        page=browser.new_page(viewport={"width":390,"height":844}, reduced_motion="reduce",
                              timezone_id="Asia/Seoul", locale="ko-KR",is_mobile=True,has_touch=True)
        page.set_default_timeout(7500)
        errors=[]
        page.on("pageerror",lambda error:errors.append(str(error)))
        def guard(route):
            if route.request.method=="GET" and route.request.url.startswith(URL):
                route.continue_()
            else:
                errors.append("Unexpected network request")
                route.abort()
        page.route("**/*",guard)
        assert page.goto(URL).status==200
        page.locator(".home-habit").wait_for()
        scores=[0,1,39,40,70,119,120,259,260,449,450,501]
        for score in scores:
            for case in LOGS:
                check(page,score,case)
            print(score,"PASS",flush=True)
        assert not errors,errors
        browser.close()
        print("PASS",len(scores)*len(LOGS),"affinity, streak, outfit and CTA combinations")


if __name__=="__main__":
    main()
