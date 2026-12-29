import json
O='/mnt/project-files/BBSHD-Logic-V11/'
b=json.load(open('/mnt/project-files/BBSHD-Logic-V10/Logic board interface V10.json'));b['jumpers'].update({'SJ6':'KEY bypass, closed = always on','SJ7':'Display power on H19: battery voltage or limited 5 V'});json.dump(b,open(O+'Logic board interface V11.json','w'),indent=1)
from PIL import Image,ImageDraw,ImageFont
from matplotlib import font_manager as fm
im=Image.open('/root/w/rn12_bottom.png').convert('RGB')
f=lambda s,b=0:ImageFont.truetype(fm.findfont(fm.FontProperties(family='DejaVu Sans',weight='bold' if b else 'normal')),s)
c=Image.new('RGB',(2200,2140),'white');d=ImageDraw.Draw(c);d.text((40,25),'Logic board V11: display and KEY jumpers (motor side)',font=f(48,1),fill='#111')
for (t,bx),x,y in zip((('POWER: battery or 5 V',(1130,425,1390,535)),('DATA: CAN or UART',(1260,460,1520,635)),('KEY: held or button',(870,425,1190,640)),('KEY BYPASS',(660,700,920,840))),(40,1110,40,1110),(100,100,740,740)):
    w=1050;h=min(560,int(w*(bx[3]-bx[1])/(bx[2]-bx[0])));r=w/(bx[2]-bx[0]);cy=(bx[1]+bx[3])/2;hh=560/r/2
    d.text((x,y),t,font=f(34,1),fill='#111');c.paste(im.crop((bx[0],int(cy-hh),bx[2],int(cy+hh))).resize((w,560),3),(x,y+48))
R=[('Display','POWER','DATA','KEY','KEY BYPASS'),('Waveshare on battery voltage','BAT','UART','HELD','open'),('Waveshare on 5 V, always on','5V','UART','leave open','closed'),('Waveshare on 5 V, switch on KEY wire','5V','UART','HELD','open'),('Bafang CAN, KEY at battery voltage','BAT','CAN','HELD','open'),('Bafang CAN, KEY pulled to ground','BAT','CAN','BTN','open')]
for i,r in enumerate(R):
    y=1385+i*62
    if i==0:d.rectangle((40,y-8,2160,y+48),fill='#dfe5ee')
    for x,t in zip((60,900,1170,1450,1800),r):d.text((x,y),t,font=f(30,i==0),fill='#111')
N=["Every jumper is open as made. HELD: upper-left jumper plus the upper gap of the long one. BTN: lower-left plus the lower gap.","The KEY switch must connect battery voltage to KEY. BYPASS closed: on whenever the battery is connected, so it always draws power."]
for i,t in enumerate(N):d.text((60,1775+i*46),t,font=f(28),fill='#333')
d.rectangle((40,1885,2160,2110),fill='#fde8e6')
for i,t in enumerate(("WARNING: set POWER before you connect a display. BAT sends full battery voltage and destroys a 5 V display.","Never join all three POWER pads: the 5 V supply is protected, but the display gets battery voltage.","Never set DATA to CAN with the Waveshare connected. It can damage its receive pin.")):d.text((60,1905+i*66),t,font=f(29,1),fill='#a01810')
c.save(O+'Jumper settings.png');c.resize((1100,1070)).save('/root/w/js.png')
