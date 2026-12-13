"""Render GitHub's public contribution calendar. Only --demo uses synthetic data."""
import os, sys, json, random, urllib.request, datetime as dt
COLORS = ['#153822','#176a37','#1fab4b','#38ed62','#93ffab']
GRAY, WHITE, CYAN, GREEN = '#80b893','#c1f9cf','#57ff8a','#42ff77'

def matrix(d,x,y,cols,rows,color):
    # Every dot is 3x3 logical pixels on a 4px pitch at 2x resolution.
    for i in range(cols):
        for j in range(rows):
            a,b=2*x+8*i,2*y+8*j
            d.rectangle((a,b,a+5,b+5),fill=color)

def fetch():
    body = {'query': '''query($login: String!) {
      user(login: $login) {
        contributionsCollection {
          contributionCalendar {
            weeks { contributionDays { date contributionCount contributionLevel } }
          }
        }
      }
    }''', 'variables': {'login':os.getenv('GITHUB_REPOSITORY_OWNER','baigei0710')}}
    req = urllib.request.Request('https://api.github.com/graphql',data=json.dumps(body).encode(),
          headers={'Authorization':'Bearer '+os.environ['GH_TOKEN'],'Content-Type':'application/json','User-Agent':'profile-calendar'})
    with urllib.request.urlopen(req,timeout=30) as res:
        payload = json.load(res)
    if payload.get('errors'): raise ValueError(payload['errors'][0]['message'])
    weeks = payload['data']['user']['contributionsCollection']['contributionCalendar']['weeks']
    levels = ['NONE','FIRST_QUARTILE','SECOND_QUARTILE','THIRD_QUARTILE','FOURTH_QUARTILE']
    days = [(dt.date.fromisoformat(day['date']),day['contributionCount'],levels.index(day['contributionLevel']))
            for week in weeks for day in week['contributionDays']]
    if len(days)<360: raise ValueError('Incomplete calendar')
    return days

def draw_calendar(d,line,command,y,out):
    command(y,'./contributions.sh',' --year')
    demo = '--demo' in sys.argv
    if demo:
        rng=random.Random(71)
        days=[]
        for i in range(365):
            level=rng.choices(range(5),[55-i//14,19,14,8,4])[0]
            days.append((dt.date(2026,12,13)-dt.timedelta(days=364-i),[0,1,3,5,9][level],level))
    elif '--sync' in sys.argv:
        days=fetch()
        (out/'calendar.json').write_text(json.dumps([(day.isoformat(),n,k) for day,n,k in days]),encoding='utf8')
    elif (out/'calendar.json').exists():
        days=[(dt.date.fromisoformat(t),n,k) for t,n,k in json.loads((out/'calendar.json').read_text(encoding='utf8'))]
    else:
        days=[]
    line(d,y+35,('[github] ',CYAN))
    if days:
        count=sum(n for _,n,_ in days)
        line(d,y+35,(f'{count:,}',WHITE,1),(' contributions',GRAY),('  /  ',GRAY),
             (f'{days[0][0]} .. {days[-1][0]}',GRAY),('  [DEMO]' if demo else '', '#8effa0'),x=116)
    else:
        line(d,y+35,('awaiting first sync',GRAY),('  /  Actions > Sync Arch Linux',WHITE),x=116)
    def rect(x,b,k):
        matrix(d,x,b,3,3,COLORS[k])
    for r,day in [(1,'Mon'),(3,'Wed'),(5,'Fri')]:
        line(d,y+85+r*14,(day,GRAY),x=28)
    if days:
        start=days[0][0]-dt.timedelta(days=(days[0][0].weekday()+1)%7)
        last=-4
        for day,n,k in days:
            col,row=divmod((day-start).days,7)
            if day.day==1 and col-last>=3 and col<=51:
                line(d,y+62,(day.strftime('%b'),GRAY),x=73+col*14)
                last=col
            rect(73+col*14,y+80+row*14,k)
    else:
        for i in range(53*7): rect(73+(i//7)*14,y+80+(i%7)*14,0)
    line(d,y+203,('active days  ',GRAY),(str(sum(n>0 for _,n,_ in days)) if days else '--',GREEN,1))
    line(d,y+203,('less',GRAY),x=624)
    for k in range(5):rect(677+k*15,y+197,k)
    line(d,y+203,('more',GRAY),x=764)
