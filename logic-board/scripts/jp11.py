import json
O='/mnt/project-files/BBSHD-Logic-V10/'
b=json.load(open('/mnt/project-files/BBSHD-Logic-V9/Logic board interface V9.json'));b['jumpers']={'SJ1':'CAN H or UART TX','SJ2':'CAN L or UART RX','SJ3':'KEY: HELD or BUTTON','SJ4':'KEY: HELD, closed','SJ5':'KEY: BUTTON, closed'};json.dump(b,open(O+'Logic board interface V10.json','w'),indent=1)
from PIL import Image,ImageDraw,ImageFont
from matplotlib import font_manager as fm
im=Image.open('/root/w/rn11_bottom.png').convert('RGB');A=im.crop((1230,310,1580,640)).resize((1050,990));K=im.crop((800,400,1080,664)).resize((1050,990))
f=lambda s,b=0:ImageFont.truetype(fm.findfont(fm.FontProperties(family='DejaVu Sans',weight='bold' if b else 'normal')),s)
c=Image.new('RGB',(2200,1840),'white');d=ImageDraw.Draw(c);d.text((40,25),'Logic board V10: display jumpers (motor side)',font=f(48,1),fill='#111')
d.text((40,110),'DATA jumpers',font=f(34,1),fill='#111');d.text((1110,110),'KEY jumpers',font=f(34,1),fill='#111');c.paste(A,(40,165));c.paste(K,(1110,165))
R=[('Display','DATA jumpers','KEY jumpers'),('Waveshare 1.75','Join both to UART','HELD: join the upper gap of both'),('Bafang CAN, KEY at battery voltage','Join both to CAN','HELD: join the upper gap of both'),('Bafang CAN, KEY pulled to ground','Join both to CAN','BTN: join the lower gap of both')]
for i,r in enumerate(R):
    y=1200+i*78
    if i==0:d.rectangle((40,y-12,2160,y+58),fill='#dfe5ee')
    for x,t in zip((60,830,1360),r):d.text((x,y),t,font=f(32,i==0),fill='#111')
N=["KEY, HELD: solder the upper-left jumper, and the upper gap of the long one. Leave the lower-left one open.","KEY, BTN: solder the lower-left jumper, and the lower gap of the long one. Leave the upper-left one open.","Every jumper is open as made. Measure the Bafang display's KEY wire before choosing."]
for i,t in enumerate(N):d.text((60,1530+i*50),t,font=f(30),fill='#333')
d.rectangle((40,1700,2160,1800),fill='#fde8e6');d.text((60,1728),"WARNING: never set DATA to CAN with the Waveshare connected. It can damage its receive pin.",font=f(32,1),fill='#a01810')
c.save(O+'Jumper settings.png');c.resize((1100,920)).save('/root/w/js.png')
