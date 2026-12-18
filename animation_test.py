"""Validate the rendered panorama while idle and while decoding on SA-1."""
exec(open('test.py').read().split('run(30)')[0])
run(30)
def region():
 w,h,pitch,b=img
 return b[15*pitch:47*pitch]
frames=set();captures=[]
for i in range(128):
 run(1)
 if region() not in frames:
  w,h,pitch,b=img
  captures.append(Image.frombytes("RGB",(w,h),b,"raw","BGRX",pitch).resize((768,672),Image.Resampling.NEAREST))
 frames.add(region())
print('distinct frames',len(frames))
assert len(frames)==16
captures[0].save("Night-Watch.gif",save_all=True,append_images=captures[1:],duration=130,loop=0)
ask("FREE CHAT","OPEN CHANNEL")
original=run
during=set()
def run(n):
 for _ in range(n):
  original(1);during.add(region())
ask("DO YOU LIKE MUSIC","TUNE")
assert during<=frames and len(during)>4
print('animation continued during generation')
finish()
