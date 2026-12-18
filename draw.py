"""Draw the README charts with standard Python. All coordinates are in SVG units."""
from pathlib import Path
from xml.sax.saxutils import escape
import csv

ROOT = Path(__file__).resolve().parent
INK, WHITE, MUTED = '#102137', '#f7fbff', '#bfd0e0'
GRID, BASE = '#30455d', '#98afcc'
DARK, SMALL = '#15273e', '#455d74'

def rect(x,y,w,h,color,r=0):
    parts.append(f'<rect x="{x}" y="{y}" width="{w:g}" height="{h}" rx="{r}" fill="{color}"/>')

def line(x,y,u,v,color=GRID,w=1):
    parts.append(f'<path d="M{x:g} {y:g}L{u:g} {v:g}" stroke="{color}" stroke-width="{w}"/>')

def dot(x,y,r,color):
    parts.append(f'<circle cx="{x:g}" cy="{y:g}" r="{r}" fill="{color}"/>')

def label(x,y,msg,size=18,c=WHITE,b=400,a='start'):
    parts.append(f'<text x="{x:g}" y="{y:g}" font-size="{size}" font-weight="{b}" text-anchor="{a}" fill="{c}">{escape(str(msg))}</text>')

def start(w,h,title,bg):
    global parts
    parts=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" font-family="Arial, Helvetica, sans-serif">',f'<title>{escape(title)}</title>']
    rect(0,0,w,h,bg,16)

def save(name):
    (ROOT / (prefix+name+'.svg')).write_bytes(('\n'.join(parts+['</svg>',''])).encode())

def hero(topic,metric,lines,context,chart,draw,accent):
    for compact in (False,True):
        w,h=(480,552) if compact else (920,314)
        start(w,h,metric+' · '+' '.join(lines)+' · '+chart,INK)
        for j in range(3):
            rect(30+j*9,39-j*5,5,9+j*5,accent,2)
        label(68,47,topic,16,accent,700)
        label(28,128,metric,65 if len(metric)<9 else 55,WHITE,700)
        for j,s in enumerate(lines):
            label(31,172+31*j,s,24,WHITE,700)
        label(31,244 if compact else 268,context,17,MUTED)
        if compact:
            line(30,267,450,267)
            parts.append('<g transform="translate(10 268)">')
        else:
            line(432,32,432,282)
            parts.append('<g transform="translate(445 14)">')
        label(20,40,chart,19,WHITE,700)
        draw(accent)
        parts.append('</g>')
        save('overview-mobile' if compact else 'overview')

def panel(title,sub,height=288):
    start(920,height,title+' · '+sub,'#f1f5fa')
    label(30,40,title,25,DARK,700)
    label(30,70,sub,18,SMALL)

def paired(title,sub,keys,rows,scale,fmt,color):
    panel(title,sub,146+len(rows)*55)
    for x,key,c in zip([32,425],keys,['#677f9e',color]):
        rect(x,93,22,10,c,3)
        label(x+32,105,key,17,DARK,700)
    for j,(s,v1,v2) in enumerate(rows):
        y=130+55*j
        label(30,y+21,s,18,DARK,700)
        for k,(v,c) in enumerate([(v1,'#677f9e'),(v2,color)]):
            width=v/scale*566
            rect(214,y+k*21,width,13,c,2)
            label(224+width,y+13+k*21,fmt.format(v),17,DARK,700)
    save('comparison')

prefix=''

def read(name):
    with (ROOT / (name+'.csv')).open(encoding='utf8') as f:
        return list(csv.DictReader(f))

latency=read('latency')
buckets=read('buckets')
atomics=read('atomics')
assert len(buckets)==6 and len(atomics)==4 and len(latency)==4
gains=[float(r['median128_mops'])/float(r['median64_mops']) for r in buckets]
for gain,r in zip(gains,buckets):
    assert round(gain,2)==float(r['paper_gain'])
for r in atomics:
    # Published rates are rounded independently to one decimal place.
    assert abs(float(r['cpu_mops'])+float(r['gpu_mops'])-float(r['total_mops']))<0.11
    assert abs(100*float(r['cpu_mops'])/float(r['total_mops'])-float(r['cpu_pct']))<0.11

def spacing(accent):
    for x,key in [(20,'CPU–CPU'),(224,'CPU–GPU')]:
        dot(x+6,71,6,BASE if x==20 else accent)
        label(x+21,77,key,17)
    for j,gap in enumerate([32,64,128]):
        x=78+135*j
        for k,r in enumerate(latency[:2]):
            value=float(r['ns'+str(gap)])
            h=value*8
            c=BASE if k==0 else accent
            rect(x-32+k*40,225-h,28,h,c,2)
            label(x-18+k*40,216-h,value,17,c,700,'middle')
        label(x+2,252,str(gap)+' B',17,WHITE,400,'middle')
    line(22,225,430,225)

hero('GRACE–BLACKWELL   /   NVLINK-C2C',f'{max(gains):.2f}×',
     ['Bucket throughput with','128 B vs. 64 B alignment'],
     'Local memory  ·  16 buckets  ·  Median',
     'CPU latency by spacing  /  ns per add',spacing,'#ff9d97')

paired('Alignment helps at both memory locations',
       'Sharded bucket throughput   /   Million operations per second   /   Medians of five repeats',
       ['64 B alignment','128 B alignment'],
       [(r['home']+'  /  '+r['buckets']+' buckets',float(r['median64_mops']),float(r['median128_mops'])) for r in buckets],
       7000,'{:,.1f}','#b3384b')

panel('Moving the counter changes who gets the updates',
      'Relaxed system-scope atomics   /   32 CPU cores and 64 GPU SMs   /   Share of operations',350)
for j,r in enumerate(atomics):
    y=109+j*58
    cpu=float(r['cpu_pct'])
    local=int(r['gpu'])//2==int(r['home'])
    label(30,y+21,'GPU '+r['gpu']+'  /  '+('local' if local else 'remote'),18,DARK,700)
    width=5.3*cpu
    rect(196,y,width,31,'#264972')
    rect(196+width,y,530-width,31,'#ac354a')
    label(208,y+22,f'CPU {cpu:.1f}%',17,WHITE,700)
    label(714,y+22,f'GPU {100-cpu:.1f}%',17,WHITE,700,'end')
    label(891,y+22,r['total_mops']+' Mops/s',17,DARK,700,'end')
save('placement')
print('Verified six gains and four atomic splits. Wrote four SVG files.')

