"""Build the standalone GitHub Pages copy of the dashboard.
Usage: python3 build_pages.py <d3.min.js path> <output dir>
Reads the dashboard page (index.html) and the record CSVs, writes
<out>/index.html (page + d3 + data shim) and <out>/data.js (records)."""
import json, sys, os, datetime
T = '/mnt/project-files/training-system/'
FILES = {'calendar':'04_TRAINING_CALENDAR.csv','workouts':'05_WORKOUT_LOG.csv','body':'07_BODY_MEASUREMENTS.csv',
         'recovery':'08_RECOVERY_LOG.csv','plan':'17_PLAN_EXERCISES.csv','devworkouts':'18_DEVICE_WORKOUTS.csv','cardio':'06_CARDIO_LOG.csv','whoop':'20_WHOOP_WORKOUTS.csv','vo2':'19_VO2MAX_LOG.csv'}
d3_path, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
data = {k: open(T+v, encoding='utf-8').read() for k, v in FILES.items()}
built = datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%d %H:%M UTC')
open(os.path.join(out,'data.js'),'w',encoding='utf-8').write('window.RAW=%s;\nwindow.BUILT=%s;\n' % (json.dumps(data), json.dumps(built)))
page = open(T+'dashboard/index.html', encoding='utf-8').read()
d3 = open(d3_path, encoding='utf-8').read()
shim = r'''
const DATA={};for(const k in RAW){DATA[k]=d3.csvParse(RAW[k]).map(r=>{for(const c in r) if(r[c]==='') r[c]=null; return r;});}
const CALC={},DRAW={},ON=[];const cache={};
window.dash={
 data(id){ if(DATA[id]) return {status:'ok',data:DATA[id]};
  if(CALC[id]){ if(!(id in cache)){ try{cache[id]=CALC[id].fn(...CALC[id].inputs.map(i=>dash.data(i).data));}catch(e){console.error('calc '+id,e);cache[id]=null;} } return {status:'ok',data:cache[id]}; }
  return {status:'missing',data:[]}; },
 calc(id,o){CALC[id]=o;},
 draw(name,fn){ if(fn){(DRAW[name]=DRAW[name]||[]).push(fn);} else runName(name); },
 onData(fn){ON.push(fn);}, setLink(id){ try{history.replaceState(null,'','#'+id);}catch(e){} },
 params(){return{}}, setParams(){}, colors:[]
};
function runName(name){ for(const fn of DRAW[name]||[]){ document.querySelectorAll('[data-draw="'+name+'"]').forEach(el=>{ if(el.closest('[hidden]')) return; try{ typeof fn==='function'?fn(el):fn.update(el,fn.mount&&fn.mount(el)); }catch(e){console.error('draw '+name,e);} }); } }
window.__runAll=()=>{ ON.forEach(f=>f()); Object.keys(DRAW).forEach(runName); };
'''
head = ('<!doctype html><html lang="en"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">'
        '<meta name="robots" content="noindex,nofollow"><meta name="theme-color" content="#000000">'
        '<meta name="apple-mobile-web-app-capable" content="yes"><meta name="apple-mobile-web-app-status-bar-style" content="black">'
        '<meta name="apple-mobile-web-app-title" content="Training">'
        '<link rel="icon" type="image/png" sizes="32x32" href="icons/icon-32.png"><link rel="icon" type="image/svg+xml" href="icons/icon.svg">'
        '<link rel="apple-touch-icon" href="icons/icon-180.png"><link rel="manifest" href="manifest.webmanifest">'
        '<title>Training Dashboard</title><style>html,body{margin:0;background:#000}</style>')
html = (head + '<script>'+d3+'</script><script src="data.js"></script><script>'+shim+'</script></head><body><div id="dash-root">'
        + page + '</div><script>__runAll();new MutationObserver(m=>{if(m.some(x=>x.attributeName==="hidden"&&!x.target.hidden))__runAll();})'
        '.observe(document.body,{attributes:true,subtree:true,attributeFilter:["hidden"]});</script></body></html>')
open(os.path.join(out,'index.html'),'w',encoding='utf-8').write(html)
import shutil
shutil.copytree(T+'dashboard/icons', os.path.join(out,'icons'), dirs_exist_ok=True)
open(os.path.join(out,'manifest.webmanifest'),'w').write(json.dumps({'name':'Training Dashboard','short_name':'Training','start_url':'./','scope':'./','display':'standalone','background_color':'#000000','theme_color':'#000000',
  'icons':[{'src':'icons/icon-192.png','sizes':'192x192','type':'image/png'},{'src':'icons/icon-512.png','sizes':'512x512','type':'image/png','purpose':'any maskable'}]},indent=1))
print('built', out, built)
