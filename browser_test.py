from playwright.sync_api import sync_playwright
from pathlib import Path
from base64 import b64decode
from io import BytesIO
from PIL import Image
def capture():
 p.wait_for_function('!queue.length && !delay')
 p.wait_for_timeout(120)
 img=Image.open(BytesIO(b64decode(p.locator('canvas').evaluate('c=>c.toDataURL().split(",")[1]'))))
 return img.convert('RGB')
tiles=Path("tiles.bin").read_bytes()
def read(img,y):
 row=""
 for x in range(2,30):
  pattern=bytes(sum((img.getpixel((x*8+i,y*8-1+j))[1]>100)<<(7-i) for i in range(8)) for j in range(8))
  row+=next((chr(c) for c in [*range(32,97),123,124,125,126] if tiles[c*16:c*16+16:2]==pattern),"#")
 return row
def check(want):
 row=read(capture(),16)
 assert row.startswith(want),(row,want)
 print("input",row)
def reply():
 img=capture()
 result=" ".join(" ".join(read(img,y) for y in range(8,14)).split())
 print("reply",result)
 return result
with sync_playwright() as pw:
 browser=pw.firefox.launch(headless=True,executable_path=__import__('os').getenv('TEST_FIREFOX'))
 p=browser.new_page(offline=True)
 p.on('pageerror',lambda e: print(str(e)[:150]))
 p.goto(Path('Beacon.html').resolve().as_uri())
 p.wait_for_function('!!cart')
 capture()
 if __import__('sys').argv[1:]==['aliases']:
  for text,expected in [('dc','I CAN HEAR YOU'),('nw','I HAD A DREAM'),
                        ('fc','OPEN CHANNEL'),('nw','ASK ABOUT THE SIGNAL')]:
   p.keyboard.type(text)
   p.keyboard.press('Enter')
   assert expected in reply()
  browser.close()
  raise SystemExit
 if __import__('sys').argv[1:]==['post']:
  def send(text):
   p.keyboard.type(text)
   p.keyboard.press('Enter')
   return reply()
  clues=send("see and hear")
  boat=['finch','tern','gull','swan'][int('BLUE' in clues)+2*int('HORN' in clues)]
  assert 'ALL SAFE' in send("rescue "+boat)
  assert 'ALL THREE' in send("is everyone safe?")
  assert 'KEEPER' in send("how is the crew?")
  assert 'KEEPER' in send("who are you?")
  assert 'OPEN CHANNEL' in send("free chat")
  assert 'ROWAN' in send("my name is rowan")
  assert 'ROWAN' in send("what is my name?")
  assert 'RADIO OPEN' in send("night watch")
  assert 'NEW WATCH' in send("again")
  browser.close()
  raise SystemExit
 p.keyboard.type("POEM ABOUT RAIN")
 check("POEM ABOUT RAIN")
 p.keyboard.press("Enter")
 assert "I HAVE NO HANDS" in reply()
 canvas=p.locator("canvas")
 box=canvas.bounding_box()
 for c in "HI":p.get_by_role("button",name=c,exact=True).click()
 check("HI")
 p.locator("#send").click()
 assert "HELLO" in reply()
 p.keyboard.type("ABCDEFGHIJKLMNOPQRSTUVWXYZ")
 check("ABCDEFGHIJKLMNOPQRSTUVWXYZ")
 p.keyboard.press("Escape")
 p.keyboard.type(" '?-.,A")
 p.keyboard.press("Backspace")
 check(" '?-.,_")
 p.locator("button",has_text="Show fleet").click()
 check("SHOW FLEET")
 p.keyboard.press("Enter")
 assert "HARBOR LOG" in reply()
 p.locator("#reset").click()
 assert "CAN YOU READ" in reply()
 p.keyboard.press("PageDown")
 check("WHAT HAPPENED")
 for chars in ["0123456789+-*/=()[]!",'@#$%&:;<>"_{}|~^'+chr(92)+chr(96)]:
  p.keyboard.press("Escape")
  p.keyboard.type(chars)
  check(chars)
 for q,a in [("17*23","391"),("100/3","REMAINDER 1"),("What is gravity","MOON"),("more","RELATIVITY")]:
  p.keyboard.press("Escape")
  p.keyboard.type(q)
  p.keyboard.press("Enter")
  assert a in reply()
 for prompt,expected in [("who is the keeper","RETIRED IN MAY"),
                         ("tell me about the keeper","EVERY SUNDAY")]:
  p.keyboard.type(prompt)
  p.keyboard.press("Enter")
  assert expected in reply()
 p.get_by_role("button",name="123",exact=True).click()
 p.get_by_role("button",name="0",exact=True).click()
 p.get_by_role("button",name="ABC",exact=True).click()
 check("0")
 p.keyboard.press("Escape")
 p.get_by_role("button",name="Deep chat",exact=True).click()
 check("DEEP CHAT")
 p.locator("#send").click()
 assert "I CAN HEAR YOU" in reply()
 p.keyboard.type("are you lonely")
 p.keyboard.press("Enter")
 deep_line=reply()
 assert deep_line and "I CAN HEAR YOU" not in deep_line
 p.keyboard.type("who is the keeper")
 p.keyboard.press("Enter")
 assert "LEFT IN MAY" in reply()
 p.keyboard.type("night watch")
 p.keyboard.press("Enter")
 assert reply()=="BACK ON WATCH. I HAD A DREAM THAT I HAD HANDS."
 p.keyboard.type("do you have hands")
 p.keyboard.press("Enter")
 hands=reply()
 assert hands and hands.count("HAVE HANDS.")<=1 and hands.count("FOR A BODY.")<=1
 p.keyboard.type("free chat")
 p.keyboard.press("Enter")
 assert "OPEN CHANNEL" in reply()
 p.keyboard.type("do you like music")
 p.keyboard.press("Enter")
 resp=reply()
 assert any(w in resp for w in ["SANG","MUSIC","SONG","TUNE"])
 for prompt,expected in [("keeper","LEFT IN MAY"),("did he die","NEVER CHANGES"),
                         ("do you miss him",""),("is he dead","NEVER CHANGES")]:
  p.keyboard.type(prompt)
  p.keyboard.press("Enter")
  response=reply()
  assert response and expected in response
 p.keyboard.type("night watch")
 p.keyboard.press("Enter")
 assert reply()=="BACK ON WATCH. ASK ABOUT THE SIGNAL."
 p.keyboard.press("ArrowUp")
 check("NIGHT WATCH")
 p.keyboard.press("Escape")
 p.keyboard.type("heLo")
 p.keyboard.press("ArrowLeft")
 p.keyboard.type("l")
 check("HELLO")
 p.keyboard.press("Control+a")
 p.keyboard.type("12345678901234567890123456789")
 check("1234567890123456789012345678")
 p.keyboard.press("Control+a")
 p.keyboard.press("Control+c")
 p.keyboard.press("Escape")
 p.keyboard.press("Control+v")
 check("1234567890123456789012345678")
 p.locator("#sound").click()
 assert p.locator("#sound").get_attribute("aria-pressed")=="false"
 p.locator("#sound").click()
 assert p.locator("#sound").get_attribute("aria-pressed")=="true"
 p.keyboard.press("Escape")
 p.keyboard.type("talk about space")
 p.keyboard.press("Enter")
 p.keyboard.type("HELLO")
 p.keyboard.press("Home")
 p.keyboard.type("IRIS ")
 check("IRIS HELLO")
 # All four accepted sends must reach the ROM. A fifth stays editable.
 p.locator("#reset").click()
 p.wait_for_function('!delay')
 p.evaluate("""() => {
   for (const message of ['CALL ME AL', 'CALL ME JO', 'CALL ME ED', 'CALL ME SAM']) {
    edit(message); transmit();
   }
   edit('CALL ME BEA'); transmit();
 }""")
 assert p.locator('#send').is_disabled()
 assert p.locator('#message').input_value()=='CALL ME BEA'
 assert 'Queue full' in p.locator('#send-feedback').inner_text()
 assert 'COPY THAT, SAM' in reply()
 assert p.locator('#send').is_enabled()
 p.keyboard.press('Enter')
 assert 'COPY THAT, BEA' in reply()
 p.keyboard.type('1+2=BOGUS')
 p.keyboard.press('Enter')
 assert '= 3' not in reply()
 p.keyboard.type('1 + 2 =')
 p.keyboard.press('Enter')
 assert reply()=='= 3'
 p.keyboard.type('I LIKE A/B')
 p.keyboard.press('Enter')
 assert 'A/B' in reply()
 p.keyboard.type('HISTORY')
 p.keyboard.press('Enter')
 assert 'I LIKE A/B' in reply()
 # Withhold a reply acknowledgement past the old fixed delay and verify
 # that controller input for the next transmission stays in the queue.
 p.evaluate("""() => {
  window.realInputHasCleared=inputHasCleared;
  inputHasCleared=()=>false;
  edit('CALL ME RAE');transmit();edit('CALL ME KIT');transmit();
 }""")
 p.wait_for_function('replyWait>300')
 assert p.locator('#status').inner_text()=='WAITING FOR RADIO'
 assert p.evaluate('outstanding===2 && queue.includes(8)')
 p.evaluate('inputHasCleared=window.realInputHasCleared')
 assert 'COPY THAT, KIT' in reply()
 browser.close()
