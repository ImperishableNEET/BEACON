"""Validate the rendered panorama while idle and while decoding on SA-1."""
exec(open('test.py').read().split('run(30)')[0])
run(30)
def region():
 w,h,pitch,b=img
 return b[15*pitch:47*pitch]
frames=set();captures=[]
for i in range(256):
 run(1)
 if i % 4 == 0:
  w,h,pitch,b=img
  captures.append(Image.frombytes("RGB",(w,h),b,"raw","BGRX",pitch).resize((768,672),Image.Resampling.NEAREST))
 frames.add(region())
print('distinct frames',len(frames))
assert len(frames)>=60 and len(captures)==64
captures[0].save("Night-Watch.gif",save_all=True,append_images=captures[1:],duration=[70,70,60]*21+[70],loop=0)
ask("FREE CHAT","OPEN CHANNEL")
original=run
during=set()
def run(n):
 for _ in range(n):
  original(1);during.add(region())
ask("DO YOU LIKE MUSIC","TUNE")
# Clouds and meteors have their own clocks. Compare the beacon region.
def beacon(data):
 w,h,pitch,_=img
 return b''.join(data[row*pitch:row*pitch+96*w//256*4] for row in range(16))
assert len({beacon(f) for f in during})>4
print('animation continued during generation')
# Observe a complete meteor pass and restoration of the background.
sky=set()
bright=[]
for i in range(540):
 original(4)
 w,h,pitch,b=img
 image=Image.frombytes('RGB',(w,h),b,'raw','BGRX',pitch)
 sky.add(image.crop((176*w//256,23,240*w//256,31)).tobytes())
 trail=image.crop((96*w//256,15,160*w//256,23)).tobytes()
 bright.append(max(trail[1::3]))
print(len(sky), max(bright), min(bright))
assert len(sky)>32 and max(bright)>160 and bright[-1]<160
print('Cloud cycle and meteor restoration passed')
finish()
