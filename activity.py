"""Only use public repositories and a user-supplied Codeforces handle."""
import json,os,sys,time,urllib.request,urllib.parse
from pathlib import Path
ROOT=Path(__file__).resolve().parent
DEMO='--demo' in sys.argv
SYNC='--sync' in sys.argv
HANDLE=os.getenv('CF_HANDLE','').strip() or '8598091'
def request(url,body=None):
    headers={'User-Agent':'Arch-Profile'}
    if body:
        headers['Authorization']='Bearer '+os.environ['GH_TOKEN']
        headers['Content-Type']='application/json'
    with urllib.request.urlopen(urllib.request.Request(url,data=json.dumps(body).encode() if body else None,headers=headers),timeout=25) as response:
        return json.load(response)

def public_activity():
    query="""query($login:String!) {
      user(login:$login) {
        repositories(first:60,privacy:PUBLIC,isFork:false,ownerAffiliations:[OWNER],orderBy:{field:PUSHED_AT,direction:DESC}) {
          nodes { name defaultBranchRef { target { ... on Commit {
              history(first:5) { nodes { oid committedDate } }
          } } } }
        }
      }
    }"""
    owner=os.environ['GITHUB_REPOSITORY_OWNER']
    payload=request('https://api.github.com/graphql',dict(query=query,variables={'login':owner}))
    if payload.get('errors'):raise ValueError(payload['errors'][0]['message'])
    rows=[]
    for repo in payload['data']['user']['repositories']['nodes']:
        if repo['name'].lower()==owner.lower() or not repo['defaultBranchRef']: continue
        for item in repo['defaultBranchRef']['target'].get('history',{}).get('nodes',[]):
            rows.append([item['committedDate'],item['oid'][:7],repo['name']])
    return [[date[:10],sha,name] for date,sha,name in sorted(rows,reverse=True)[:5]]

def cf(method,**params):
    url='https://codeforces.com/api/'+method+'?'+urllib.parse.urlencode(dict(handle=HANDLE,**params))
    data=request(url)
    if data.get('status')!='OK':raise ValueError('Codeforces request failed')
    return data['result']

def stats():
    ratings=[r['newRating'] for r in cf('user.rating')]
    solved=set()
    for offset in range(1,50002,5000):
        time.sleep(2.2)
        results=cf('user.status',**{'from':offset,'count':5000})
        for item in results:
            if item.get('verdict')=='OK':
                p=item['problem']
                solved.add((p.get('contestId',p.get('problemsetName')),p['index'],p.get('name')))
        if len(results)<5000:break
    else:raise ValueError('Too many submissions to count reliably')
    return dict(handle=HANDLE,history=ratings,solved=len(solved))

def read():
    cache=ROOT/'activity.json'
    data=json.loads(cache.read_text(encoding='utf8')) if cache.exists() else {'logs':[["2026-12-08","b52db78","TiShiNengRunning"],["2026-11-09","313d840","Turing-machine-implementation"],["2026-10-28","475fce0","WordBookApp"],["2026-10-28","f1e1f5d","WordBookApp"],["2026-10-27","366b574","WordBookApp"]]}
    if SYNC:
        data['logs']=public_activity()
        if not HANDLE or data.get('cf',{}).get('handle')!=HANDLE:data.pop('cf',None)
        if HANDLE:
            try:data['cf']=stats()
            except Exception as error:
                print('::warning::Codeforces unavailable, keeping last successful data:',type(error).__name__)
        cache.write_text(json.dumps(data,indent=2),encoding='utf8')
    if DEMO and 'cf' not in data:
        data['cf']=dict(handle='DEMO',history=[712,805,918,894,986,1050,1020,995,1102,1145,1138,1194,1245,1208,1280,1334,1302],solved=168)
    return data
