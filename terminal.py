"""Edit the milestones below, then run python terminal.py (pip install pillow)."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from calendar_data import matrix, draw_calendar
from functools import lru_cache

# Example values. Set each one to the percentage of your own plan completed.
TRACKS = [
    ("TypeScript", 50),
    ("JavaScript", 35),
    ("HTML / CSS", 20),
    ("C++ / Codeforces", 65),
    ("ESP32", 40),
]
USER = "baigei0710"
NEXT = "node.js  ->  react  ->  next.js"
OUT = Path(__file__).resolve().parent
BG, FG, MUTED = '#040b07', '#c1f9cf', '#80b893'
GREEN, CYAN, BLUE, GOLD = '#42ff77', '#57ff8a', '#34ec72', '#8effa0'
W, H = 840, 1599 + 30*len(TRACKS)
@lru_cache(None)
def font(bold):
    for name in (('consolab.ttf','DejaVuSansMono-Bold.ttf','Menlo.ttc') if bold else
                 ('consola.ttf','DejaVuSansMono.ttf','Menlo.ttc')):
        try: return ImageFont.truetype(name, 33 if 'DejaVu' in name else 36)
        except OSError: pass
    raise RuntimeError('Install Consolas or DejaVu Sans Mono')
def line(d,y,*items,x=26):
    x*=2
    for item in items:
        s,c,*args=item
        f=font(bool(args))
        d.text((round(x),y*2),s,fill=c,font=f,anchor='lm')
        x+=d.textlength(s,font=f)
    return x

base=Image.new('RGB',(2*W,2*H),BG)
d=ImageDraw.Draw(base)
commands=[]
def command(y,cmd='',flags=''):
    commands.append((y,cmd,flags))
    return line(d,y,(USER+'@arch',GREEN,1),(':',FG),('~',BLUE,1),('$ ',FG),(cmd,FG,1),(flags,CYAN))
from activity import read, DEMO, HANDLE
info=read()
command(33,'fastfetch')
# Pixel-grid mountain emblem, drawn from terminal cells.
for row in range(41):
    t=row/40
    for col in range(-26,27):
        u=abs(col)/26
        if u>t or (t>.6 and (col/6.2)**2+((t-.85)/.245)**2 < 1): continue
        if t>.85 and u<.22+(t-.85)*4.8:continue
        if .31<t<.43 and col/26 < -.31+(t-.31)*2.6: continue
        if .69<t<.78 and col/26 > .49+(t-.69)*2.7: continue
        c=('#91ffac' if t<.29 else '#43ff72') if col<row*.16 else '#1ecb54'
        matrix(d,156+col*4,72+row*4,1,1,c)
line(d,78,(USER,CYAN,1),('@',FG),('arch',CYAN,1),x=308)
line(d,100,('---------------',MUTED),x=308)
for j,(k,v) in enumerate([('Role','Software engineering student'),('OS','Arch Linux x86_64  /  bash'),('Focus','C++ / Web / Embedded'),('Building','ESP32 alarm clock')]):
    line(d,125+j*26,(k.ljust(9),CYAN,1),(': ',MUTED),(v,FG),x=308)
for j,c in enumerate(['#143d23','#176337','#168846','#1faa50','#1fda5e','#42ff77','#83ffa2','#c1f9cf']):
    matrix(d,308+j*32,224,7,3,c)
command(282,'./learn.sh',' --progress')
line(d,282,('plan estimates',MUTED),x=665)
Y=321
for i,(title,p) in enumerate(TRACKS):
    assert 0 <= p <= 100 and len(title)<=20
    y=Y+i*30
    line(d,y,(title,FG),x=58)
    line(d,y,('[',MUTED),x=294)
    for j in range(100):
        matrix(d,310+4*j,y-5,1,3,GREEN if j<p else '#183b26')
    line(d,y,('] ',MUTED),(f'{p:3d}%',FG,1),x=717)
end=Y+30*len(TRACKS)+8
line(d,end,('next  ',MUTED),(NEXT,GOLD),x=58)
command(end+46,'ps',' aux')
for x,title in [(28,'PID'),(110,'STATE'),(255,'PROCESS'),(555,'WORKSPACE')]:
    line(d,end+79,(title,MUTED),x=x)
for j,(status,name,folder) in enumerate([('running','ESP32 alarm clock','~/lab/clock'),('planning','Pocket cyberdeck','~/lab/cyberdeck'),('learning','Full-stack web','~/web'),('running','Codeforces practice','~/cpp')]):
    y=end+108+26*j
    line(d,y,(str(1001+j),FG),x=28)
    line(d,y,(status,GREEN if status=='running' else MUTED),x=110)
    line(d,y,(name,FG),x=255)
    line(d,y,(folder,MUTED),x=555)
command(end+230,'tree',' -L 1 ~/projects')
line(d,end+265,('~/projects',BLUE,1))
for j,(name,desc) in enumerate([('dsh-remote-frp','Access a Mac session from my phone'),('mtk-mt6771-ufs-notes','Tablet experiments and a bug report'),('WordBookApp','A vocabulary notebook')]):
    line(d,end+293+27*j,('└── ' if j==2 else '├── ',MUTED),(name.ljust(23),BLUE,1),('# '+desc,MUTED))
command(end+392,'cf',' status')
cf=info.get('cf')
if cf:
    hist=cf['history']
    handle=cf['handle']
    line(d,end+392,(('[DEMO]' if handle=='DEMO' else '@'+handle[:24]),GOLD),x=550)
    for j,(title,v) in enumerate([('RATING',hist[-1] if hist else '--'),('PEAK',max(hist) if hist else '--'),('SOLVED',cf['solved']),('RATED CONTESTS',len(hist))]):
        x=28+j*200
        line(d,end+429,(title,MUTED),x=x)
        line(d,end+455,(str(v),GREEN,1),x=x)
    points=hist[-40:]
    if points:
        low,high=min(points),max(points)
        coords=[(round(i*170/max(1,len(points)-1)),round(14*(high-a)/max(1,high-low))) for i,a in enumerate(points)]
        for x in range(171):
            for y in (0,7,14): matrix(d,111+4*x,end+490+4*y,1,1,'#1e462c')
        for (x0,y0),(x1,y1) in zip(coords,coords[1:]):
            n=max(x1-x0,abs(y1-y0))
            for k in range(n+1):
                x=round(x0+(x1-x0)*k/n)
                y=round(y0+(y1-y0)*k/n)
                matrix(d,111+4*x,end+490+4*y,1,1,GREEN)
        for x,y in coords:matrix(d,107+4*x,end+486+4*y,3,3,FG)
        line(d,end+490,(str(high),MUTED))
        line(d,end+547,(str(low),MUTED))
    else:line(d,end+513,('No rated rounds yet.',MUTED))
else:
    line(d,end+430,('Codeforces',GREEN),('  /  @'+HANDLE+'  /  awaiting sync',MUTED))
    line(d,end+464,('Practicing algorithms in C++',FG))
    line(d,end+499,('Focus   ',MUTED),('greedy  /  math  /  binary search',GREEN))
    line(d,end+534,('Goal    ',MUTED),('work through the problems I missed in contests',FG))
command(end+599,'git log',' --oneline -5')
line(d,end+599,('public repos',MUTED),x=684)
for i,(date,sha,repo) in enumerate(info['logs']):
    line(d,end+636+27*i,(sha,GREEN,1),('   '+date+'   ',MUTED),(repo[:50],FG))
draw_calendar(d,line,command,end+790,OUT)
command(end+1038,'cat',' ~/.contact')
line(d,end+1074,('github  ',MUTED),('https://github.com/'+USER,GREEN,1))
command(end+1120,'./launch.sh',' --interactive')
site='https://baigei0710.github.io/'
line(d,end+1156,('  >>  ',MUTED),(site,GREEN,1),('  [ OPEN WEB ]',FG,1))
d.line((172,(end+1169)*2,172+round(d.textlength(site,font(True))),(end+1169)*2),fill=GREEN,width=2)
cursor=command(end+1208)
import sys
from PIL import GifImagePlugin
# Encode only the changed regions to avoid retaining hundreds of full frames.
indexed=base.quantize(192)
palette=indexed.getpalette()
black=indexed.getpixel((0,0))
spark=indexed.getpixel((620,2*Y))
name='Arch-preview.gif' if DEMO else 'terminal.gif'
def convert(im):return im.quantize(palette=indexed,dither=Image.Dither.NONE)
def encode(fp,patch,x,y,ms):
    for block in GifImagePlugin.getdata(patch,offset=(x,y),duration=ms,disposal=1):
        fp.write(block)
with (OUT/name).open('wb') as fp:
    for block in GifImagePlugin.getheader(indexed.copy(),info={'optimize':False})[0]:fp.write(block)
    # Boot and profile are separate screens. Keep the GIF non-looping.
    from boot import show_boot
    show_boot(fp,base,indexed,encode,convert,line,matrix,USER,BG,FG,MUTED,GREEN,CYAN,BLUE)
    for stage,(y,cmd,flags) in enumerate(commands[:-1]):
        text=cmd+flags
        for n in range(len(text)+1):
            row=Image.new('RGB',(2*W,60),BG)
            brush=ImageDraw.Draw(row)
            x=line(brush,15,(USER+'@arch',GREEN,1),(':',FG),('~',BLUE,1),('$ ',FG),(cmd[:n],FG,1),(flags[:max(0,n-len(cmd))],CYAN))
            matrix(brush,round(x/2)+1,8,2,4,GREEN)
            encode(fp,convert(row),0,2*y-30,160 if n==len(text) else (120 if n==0 else 40))
        stop=commands[stage+1][0]-15
        result=base.crop((0,2*y-30,W*2,stop*2))
        if stage==1:
            for j in range(len(TRACKS)):line(ImageDraw.Draw(result),Y-y+15+30*j,('>',GREEN),x=28)
        encode(fp,convert(result),0,2*y-30,200)
        if stage==1:
            for tick in range(6):
                patch=Image.new('RGB',(42,60*len(TRACKS)),BG)
                for j in range(len(TRACKS)):line(ImageDraw.Draw(patch),15+30*j,('|/-\\'[(tick+j)%4] if tick<5 else '>',GREEN),x=3)
                encode(fp,convert(patch),50,2*Y-30,80)
    y=commands[-1][0]
    for t in range(5):
        patch=indexed.crop((0,2*y-30,W*2,H*2))
        if t%2==0:matrix(ImageDraw.Draw(patch),round(cursor/2),8,2,4,spark)
        encode(fp,patch,0,2*y-30,390)
    fp.write(b';')
if DEMO:
    im=Image.open(OUT/name)
    im.seek(im.n_frames-1)
    im.thumbnail((840,H))
    im.save(OUT/'Arch.png')

if not DEMO:
    from html import escape
    from PIL import ImageChops
    gh='https://github.com/'+USER
    cf_url='https://codeforces.com/profile/'+HANDLE
    parts=[
        (264,'profile',site,'Arch Linux | Open interactive terminal'),
        (end+26,'learn',site,'Learning progress | Open interactive terminal'),
        (end+207,'processes',site,'Current projects'),
        (end+279,'projects',gh+'?tab=repositories','All repositories'),
        (end+306,'remote',gh+'/dsh-remote-frp','dsh-remote-frp'),
        (end+333,'tablet',gh+'/mtk-mt6771-ufs-notes','MT6771 tablet notes'),
        (end+370,'words',gh+'/WordBookApp','WordBookApp'),
        (end+577,'cf',cf_url,'Codeforces '+HANDLE),
        (end+622,'log',gh+'?tab=repositories','Public commit history')]
    for i,(_,sha,repo) in enumerate(info['logs'][:5]):
        parts.append((end+649+i*27,'commit'+str(i),gh+'/'+repo+'/commit/'+sha,repo+' '+sha))
    parts += [(end+1019,'calendar',gh+'#year-list-container','GitHub contributions'),
              (end+1097,'contact',gh,'GitHub profile'),
              (H,'launch',site,'Launch interactive terminal at '+site)]
    folder=OUT/'slices'
    folder.mkdir(exist_ok=True)
    with Image.open(OUT/name) as gif:
        top=0
        tracks=[]
        for bottom,key,url,label in parts:
            tracks.append(((0,2*top,W*2,2*bottom),[],[]))
            top=bottom
        for idx in range(gif.n_frames):
            gif.seek(idx)
            frame=gif.convert('RGB')
            for box,images,delays in tracks:
                tile=frame.crop(box)
                if images and not ImageChops.difference(images[-1],tile).getbbox():
                    delays[-1]+=gif.info['duration']
                else:
                    images.append(tile)
                    delays.append(gif.info['duration'])
    links=[]
    for (_,key,url,label),(_,images,times) in zip(parts,tracks):
        # Fix the palette so unchanged pixels stay identical across cuts.
        imgs=[convert(tile) for tile in images]
        imgs[0].save(folder/(key+'.gif'),save_all=True,append_images=imgs[1:],duration=times,optimize=False,disposal=1)
        links.append(f'<a href="{escape(url)}"><img align="top" width="100%" src="./slices/{key}.gif" alt="{escape(label)}"></a>')
    readme=OUT/'README.md'
    tail=readme.read_text(encoding='utf8').split('<details>',1)[1]
    readme.write_text('<p>'+''.join(links)+'</p>\n\n<details>'+tail,encoding='utf8')
