from playwright.sync_api import sync_playwright
import json,sys
tag=sys.argv[1]
with sync_playwright() as w:
 b=w.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--use-fake-device-for-media-stream','--use-fake-ui-for-media-stream'])
 p=b.new_page(viewport={'width':390,'height':800},is_mobile=True,has_touch=True,locale='ko-KR',reduced_motion='reduce')
 p.set_default_timeout(35000)
 p.on('pageerror',lambda e:print("ERROR",str(e)[:140]))
 p.add_init_script("""localStorage.setItem('rehearsal-lab/v1',JSON.stringify({settings:{voiceOn:false,useStt:false,saveVideo:false}}))""")
 p.goto('http://127.0.0.1:4173/')
 p.add_script_tag(path='node_modules/axe-core/axe.min.js')
 def tap(t):p.get_by_text(t,exact=True).first.tap()
 results={}
 client=p.context.new_cdp_session(p)
 client.send("Accessibility.enable")
 def check(k):
  p.wait_for_timeout(850)
  nodes=client.send("Accessibility.getFullAXTree")['nodes']
  byid={n["nodeId"]:n for n in nodes}
  tree=[]
  def visit(n):
   role=n.get("role",{}).get("value")
   if role in ["main","heading","button","region","searchbox","textbox","navigation","switch","DisclosureTriangle","checkbox","status","slider"]:
    tree.append([role,n.get("name",{}).get("value","")])
   for child in n.get("childIds",[]):
    if child in byid:visit(byid[child])
  visit(nodes[0])
  results[k]=dict(tree=tree,focus=p.evaluate("document.activeElement.tagName+' '+document.activeElement.className"))
  print(k,results[k]['focus'],tree[:4])
  json.dump(results,open(tag+'ax.json','w'),ensure_ascii=False)
 check('home')
 for k,label in [('history','기록'),('tips','팁북'),('settings','설정'),('prep','연습')]:
  tap(label);check(k)
 tap('학회 리뷰어');tap('측정 방식 선택')
 p.locator('dialog').wait_for();check('measurement-choice');tap('마이크만으로 시작')
 p.locator('.live').wait_for()
 check('live');tap('끝내기');p.locator('.screen-report').wait_for();check('report')
 b.close()
