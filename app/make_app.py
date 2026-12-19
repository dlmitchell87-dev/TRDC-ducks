"""Turn the club page (artifact index.html + images) into the installable app folder.

Usage: python3 make_app.py <artifact index.html> <folder with page images> <out dir>
Idempotent: safe to run on every daily refresh. The page itself is unchanged except for
a few <head> tags, an "offline copy" note, and a small one-time "Add to Home Screen" tip.
"""
import sys, shutil, os, re
src, imgs, out = sys.argv[1:4]
here = os.path.dirname(os.path.abspath(__file__))
os.makedirs(out, exist_ok=True)
html = open(src, encoding="utf-8").read()
html = re.sub(r"<!--app-head-->.*?<!--/app-head-->\n?", "", html, flags=re.S)
html = re.sub(r"<!--app-body-->.*?<!--/app-body-->\n?", "", html, flags=re.S)
HEAD = """<!--app-head-->
<link rel="manifest" href="manifest.webmanifest">
<meta name="theme-color" content="#24302f">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-title" content="TRDC Ducks">
<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
<link rel="apple-touch-icon" href="icons/apple-touch-icon.png">
<link rel="icon" type="image/png" sizes="32x32" href="icons/favicon-32.png">
<style>
.inst{position:fixed;left:10px;right:10px;bottom:calc(10px + env(safe-area-inset-bottom));z-index:60;display:none;gap:10px;align-items:center;
background:#24302f;color:#f3efe6;border-radius:12px;padding:10px 12px;font-size:15px;box-shadow:0 4px 16px rgba(0,0,0,.35);max-width:560px;margin:0 auto}
.inst.on{display:flex}.inst img{width:40px;height:40px;border-radius:9px;flex:none}.inst span{flex:1}
.inst button{font:600 15px Barlow,sans-serif;border:0;border-radius:18px;padding:7px 13px;cursor:pointer}
.inst .go{background:#e2b9a2;color:#1b1f1c}.inst .no{background:transparent;color:#c9cfc6}
.offl{display:none;background:#8a5a1d;color:#fff;text-align:center;font-size:14px;padding:6px}
.offl.on{display:block}
@media(display-mode:standalone){.rib{padding-top:calc(8px + env(safe-area-inset-top))}}
</style>
<!--/app-head-->
"""
BODY = """<!--app-body-->
<div class="offl" id="offl">No signal: showing the last copy you opened.</div>
<div class="inst" id="inst" role="dialog" aria-label="Install the club app"><img src="icons/icon-192.png" alt=""><span id="instT">Put the club outlook on your home screen.</span><button class="go" id="instGo" type="button">Install</button><button class="no" id="instNo" type="button">Not now</button></div>
<script>
{
if("serviceWorker" in navigator)addEventListener("load",()=>navigator.serviceWorker.register("sw.js"));
const off=document.getElementById("offl"),upd=()=>off.classList.toggle("on",!navigator.onLine);addEventListener("online",upd);addEventListener("offline",upd);upd();
document.body.prepend(off);
const bar=document.getElementById("inst"),t=document.getElementById("instT"),go=document.getElementById("instGo");
const standalone=matchMedia("(display-mode: standalone)").matches||navigator.standalone;
const seen=()=>{try{return localStorage.getItem("trdcInst")}catch(e){return 1}};
const hide=()=>{bar.classList.remove("on");try{localStorage.setItem("trdcInst","1")}catch(e){}};
document.getElementById("instNo").onclick=hide;
let ev=null;
addEventListener("beforeinstallprompt",e=>{e.preventDefault();ev=e;if(!standalone&&!seen())bar.classList.add("on")});
go.onclick=()=>{if(ev){ev.prompt();ev.userChoice.finally(hide)}else hide()};
const ios=/iphone|ipad|ipod/i.test(navigator.userAgent)||(navigator.platform==="MacIntel"&&navigator.maxTouchPoints>1);
if(ios&&!standalone&&!seen()){t.innerHTML='Install: tap <b>Share</b> <span aria-hidden="true">&#x2191;</span> then <b>Add to Home Screen</b>.';go.textContent="Got it";bar.classList.add("on")}
}
</script>
<script>
{
// Live refresh: NWS Stuttgart obs + Open-Meteo 7-day + USGS gauges on every open. Snapshot stays if offline or a source fails.
const $=id=>document.getElementById(id);
const cond=c=>c===0?"Clear":c<=2?"Partly cloudy":c===3?"Cloudy":c<50?"Fog":c<60?"Drizzle":c<70?"Rain":c<80?"Snow":c<83?"Showers":c<87?"Snow showers":"Storms";
const dir=d=>["N","NE","E","SE","S","SW","W","NW"][Math.round(d/45)%8];
const wk=["Sun","Mon","Tue","Wed","Thu","Fri","Sat"],mo=["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"];
const t12=d=>{let h=d.getHours(),m=d.getMinutes();const ap=h>=12?"PM":"AM";h=h%12||12;return h+":"+String(m).padStart(2,"0")+" "+ap};
const ct=d=>new Date(d.toLocaleString("en-US",{timeZone:"America/Chicago"}));
const j=(u,o)=>fetch(u,Object.assign({cache:"no-store"},o)).then(r=>{if(!r.ok)throw r.status;return r.json()});
const OM="https://api.open-meteo.com/v1/forecast?latitude=34.89&longitude=-91.19&current=weather_code,temperature_2m,wind_speed_10m,wind_direction_10m&daily=weather_code,temperature_2m_max,temperature_2m_min,precipitation_sum,wind_speed_10m_max,wind_direction_10m_dominant&temperature_unit=fahrenheit&wind_speed_unit=mph&precipitation_unit=inch&timezone=America%2FChicago&forecast_days=7";
async function wx(){
  if(!$("wDays"))return;
  const [om,nws]=await Promise.allSettled([j(OM),j("https://api.weather.gov/stations/KSGT/observations/latest",{headers:{Accept:"application/geo+json"}})]);
  let now=null,src="";
  if(nws.status==="fulfilled"){const p=nws.value.properties,ts=new Date(p.timestamp);
    if(p.temperature&&p.temperature.value!=null&&Date.now()-ts<3*3600e3)now={t:p.temperature.value*9/5+32,ws:(p.windSpeed&&p.windSpeed.value||0)/1.609,wd:p.windDirection&&p.windDirection.value,txt:p.textDescription,ts,src:"Stuttgart airport reading"}}
  if(om.status==="fulfilled"){const c=om.value.current,d=om.value.daily;
    if(!now)now={t:c.temperature_2m,ws:c.wind_speed_10m,wd:c.wind_direction_10m,ts:new Date(),src:"Open-Meteo"};
    if(!now.txt)now.txt=cond(c.weather_code);
    $("wDays").innerHTML=d.time.map((s,i)=>{const [y,m,dd]=s.split("-").map(Number),x=new Date(Date.UTC(y,m-1,dd)),w=d.wind_speed_10m_max[i],p=d.precipitation_sum[i];
      return `<div class="d${m===12&&dd===27?' w':''}"><b>${wk[x.getUTCDay()]} ${dd}</b><br>${Math.round(d.temperature_2m_max[i])}° / ${Math.round(d.temperature_2m_min[i])}°<br>${cond(d.weather_code[i])}${p>=.05?' '+p.toFixed(2)+'"':''}<br>${w<1?"calm":dir(d.wind_direction_10m_dominant[i])+" "+Math.round(w)+" mph"}</div>`}).join("")}
  if(now){$("wNow").textContent=Math.round(now.t)+"°F";
    $("wNowTxt").textContent=now.txt+(now.wd!=null?", "+dir(now.wd)+" "+Math.round(now.ws)+" mph":"");
    const x=ct(now.ts);$("wStamp").textContent=`As of ${mo[x.getMonth()]} ${x.getDate()}, ${t12(x)} CT (${now.src}). Live`}
}
async function gauges(){
  const as=[...document.querySelectorAll(".gau a.g")];if(!as.length)return;
  const ids=as.map(a=>(a.href.match(/([0-9]{8})/)||[])[1]).filter(Boolean);
  const r=await j("https://waterservices.usgs.gov/nwis/iv/?format=json&parameterCd=00065&period=P1D&siteStatus=all&sites="+ids.join(","));
  let last=null;
  for(const ts of r.value.timeSeries){const id=ts.sourceInfo.siteCode[0].value,v=ts.values[0].value.filter(o=>+o.value>-999);if(!v.length)continue;
    const a=as.find(a=>a.href.includes(id)),b=a&&a.querySelector("b"),sp=b&&b.nextElementSibling;if(!b)continue;
    const h=+v[v.length-1].value,t=new Date(v[v.length-1].dateTime),d=h- +v[0].value,days=(t-new Date(v[0].dateTime))/864e5;
    b.textContent=h.toFixed(2)+" ft";
    if(sp&&days>.5){const r1=d/days;sp.className=r1>=.05?"up":r1<=-.05?"dn":"fl";sp.textContent=r1>=.05?`rising ${r1.toFixed(2)} ft/day`:r1<=-.05?`falling ${Math.abs(r1).toFixed(2)} ft/day`:"steady"}
    if(!last||t>last)last=t}
  if(last&&$("gStamp")){const x=ct(last);$("gStamp").textContent=`USGS gauge height, provisional, live as of ${mo[x.getMonth()]} ${x.getDate()}, ${t12(x)} CT. Tap a gauge for its USGS page.`}
}
const go=()=>{if(navigator.onLine){wx().catch(()=>{});gauges().catch(()=>{})}};
go();addEventListener("online",go);document.addEventListener("visibilitychange",()=>{if(!document.hidden)go()});
}
</script>
<!--/app-body-->
"""
html = html.replace("</head>", HEAD + "</head>", 1).replace("</body>", BODY + "</body>", 1)
open(os.path.join(out, "index.html"), "w", encoding="utf-8").write(html)
for f in ["logo.webp", "flyway.webp", "wma_map.webp", "hero-poster.webp", "hero.mp4", "hero.webm"]:
    p = os.path.join(imgs, f)
    if os.path.exists(p): shutil.copy2(p, os.path.join(out, f))
for f in ["manifest.webmanifest", "sw.js"]:
    shutil.copy2(os.path.join(here, f), os.path.join(out, f))
shutil.copytree(os.path.join(here, "icons"), os.path.join(out, "icons"), dirs_exist_ok=True)
open(os.path.join(out, ".nojekyll"), "w").close()
print("app built in", out)
