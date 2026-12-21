from playwright.sync_api import sync_playwright
with sync_playwright() as w:
 b=w.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
 for name,aff in [('labcoat',0),('blouse',160),('cardigan',480),('bolero',480),('jacket',0)]:
  p=b.new_page(viewport={'width':390,'height':800},device_scale_factor=1.5,is_mobile=True,has_touch=True,locale='ko-KR')
  p.on('pageerror',lambda e:print('ERROR',e))
  p.add_init_script("""let date=new Date().toLocaleDateString('sv-SE');localStorage.setItem('rehearsal-lab/v1',JSON.stringify({lastGreetDate:date,settings:{voiceOn:false},habit:{affinity:"""+str(aff)+"""},sessions:"""+("[{date,findings:[],qa:[],axes:[],summary:{durationSec:240}}]" if name=="bolero" else "[]")+"""}));""")
  p.goto('http://127.0.0.1:4173/')
  if name=='jacket':
   p.get_by_text('연습',exact=True).first.tap();p.get_by_text('학회 리뷰어',exact=True).first.tap()
  m=p.locator('.mascot[data-wardrobe="'+name+'"]')
  m.evaluate('(el)=>el.scrollIntoView({block:"center"})')
  m.locator('.mascot-rig canvas').wait_for()
  p.wait_for_timeout(800)
  m.screenshot(path=name+'.png')
  print(name,'PASS')
  p.close()
 b.close()
