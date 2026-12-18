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
