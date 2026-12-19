from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import webbrowser, threading
PAGE=r"""<!doctype html><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>Glow • Karaoke</title>
<link rel="icon" type="image/png" href="favicon.png">
<style>
*{box-sizing:border-box}body{margin:0;background:#101320;color:white;font:16px system-ui}#sky{position:fixed;inset:-12%;z-index:-2;background:radial-gradient(ellipse at 25% 15%,#ff9846,transparent 55%),linear-gradient(155deg,#60284c,#943f39 40%,#147699 70%,#141251);background-size:cover;background-position:center;filter:blur(68px) brightness(.54)}
header,main,footer,form,.controls{display:flex;align-items:center;gap:12px}header,footer{justify-content:space-between;padding:22px 5vw}header strong{font-size:26px;letter-spacing:-1px}form{background:#100e1e55;border:1px solid #fff3;border-radius:30px;padding:5px 5px 5px 20px;width:min(52vw,600px)}input{background:none;border:none;color:white;font:inherit;min-width:0;flex:1}input::placeholder{color:#fffc}button{cursor:pointer;color:white;background:#ffffff1c;border:1px solid #fff3;border-radius:26px;font:600 14px system-ui;padding:11px 18px}button:hover{background:#fff4}form button,#demo button{background:white;color:#181424}main{min-height:calc(100vh - 190px);justify-content:center;gap:6vw}article{width:37vw;text-align:center}iframe,#demo{width:100%;height:auto;aspect-ratio:16/9;min-height:200px;border:0;border-radius:18px;box-shadow:0 20px 65px #0004}#demo{width:min(100%,43vh);aspect-ratio:1;margin:auto;display:grid;place-items:center;background:repeating-radial-gradient(circle at 50% 74%,transparent 0 12px,#fff3 13px 14px),radial-gradient(circle at 50% 74%,#fff7ac 0 16%,transparent 16.4%),linear-gradient(#161449,#d35454 48%,#ffb368 74%,#115476 75%,#101834)}h2{margin:20px 0 4px}small,footer{color:#fffc}footer{font-size:14px}#lyrics{width:45vw;height:68vh}#shift{min-width:54px;text-align:center}
@media(max-width:780px){header,main,footer{flex-direction:column}article,form,#lyrics{width:90vw}#lyrics{height:40vh}}
</style>
<style id=theme>
.verse{position:relative;overflow:hidden;mask-image:linear-gradient(transparent,#000 22% 78%,transparent);font:700 clamp(23px,3vw,58px)/1.19 system-ui;letter-spacing:-.035em}
.track{transition:transform .48s ease;position:absolute;width:100%;top:0}
.line{padding:.32em 0;color:#ffffff62;cursor:pointer}
.live{color:white}
</style>
<div id=sky></div><header><strong>◖ Glow</strong><form><input aria-label="YouTube link" placeholder="Paste a YouTube video or playlist link" required><button>Play ↗</button></form><button id=float>▣　Float lyrics</button></header>
<main><article><div id=media><div id=demo><button id=preview>▶　Preview lyrics</button></div></div><h2 id=song>Afterglow</h2><small id=artist>Glow · Silent timing demo</small></article><div id=lyrics class=verse></div></main>
<footer><span id=info role=status>Try the demo or paste a link to play music.</span><div class=controls>Lyrics <button id=early>Earlier</button><span id=shift>0.0s</span><button id=late>Later</button></div></footer>
<script>
const $=s=>document.getElementById(s), info=$('info'),views=()=>[$('lyrics'),pip?.document.querySelector('.verse')].filter(Boolean)
let pip,player,id='',generation=0,submission=0,offset=0,playing=false,t=6,last=performance.now(),api
let rows=['Out past the city','Where the headlights fade','We chase the last light','Across the waves','Hold on to the afterglow','Until the morning breaks','And we find our way home'].map((s,i)=>[3*i,s])
function render(){
 for(let v of views()){
 let track=document.createElement('div');track.className='track'
 for(let [time,s] of rows){let l=document.createElement('div');l.className='line';l.textContent=s||'♪';l.onclick=()=>{if(player)player.seekTo(Math.max(0,time+offset),true);else t=time+offset};track.append(l)}
 v.replaceChildren(track)}
 tick()
}
function tick(){
 let now=performance.now()
 if(!submission&&playing)t=(t+(now-last)/1000)%21
 last=now
 if(submission)t=player?.getCurrentTime?.()||0
 let x=t-offset,i=rows.findLastIndex(r=>r[0]<=x)
 for(let v of views()){
 let a=v.firstChild,l=a.children[Math.max(0,i)]
 if(!l)continue
 if(a.active!==i){a.querySelector('.live')?.classList.remove('live');if(i>=0)l.classList.add('live');a.active=i}
 a.style.transform='translateY('+(v.clientHeight*.47-l.offsetTop-l.offsetHeight/2)+'px)'
 }}
$('preview').onclick=()=>{playing=!playing;$('preview').textContent=playing?'Ⅱ　Pause demo':'▶　Preview lyrics'}
function adjust(d){offset+=d;$('shift').textContent=offset.toFixed(2)+'s';if(id)try{localStorage.setItem('glow:'+id,offset)}catch{}}
$('early').onclick=()=>adjust(-.25);$('late').onclick=()=>adjust(.25)
$('float').onclick=async()=>{
 try{if(pip){pip.close();return}
 pip=await documentPictureInPicture.requestWindow({width:520,height:310})
 let doc=pip.document;doc.head.append($('theme').cloneNode(true));doc.body.style='background:#090909;margin:0';doc.body.innerHTML='<div class="verse" style="height:100vh;margin:0 6vw;font-size:clamp(20px,5vw,55px)"></div>'
 let timer=pip.setInterval(tick,50);pip.onpagehide=()=>{pip?.clearInterval(timer);pip=null;$('float').textContent='▣　Float lyrics'}
 $('float').textContent='Close lyrics';render()
 }catch{info.textContent='Open this page in desktop Chrome to float lyrics.'}}
function parseYouTubeLink(link){
 try{let u=new URL(link.includes('://')?link:'https://'+link),h=u.hostname.replace(/^(www|music|m)\./,''),p=u.pathname.split('/')
 let k=h==='youtu.be'?p[1]:h==='youtube.com'?(['embed','shorts','live'].includes(p[1])?p[2]:u.searchParams.get('v')):''
 if(!['youtube.com','youtu.be'].includes(h))return
 const list=u.searchParams.get('list')
 if(list&&/^[\w-]+$/.test(list)){
  const index=Number(u.searchParams.get('index'))
  return {list,index:Number.isSafeInteger(index)&&index>0?index-1:0}
 }
 if(/^[\w-]{11}$/.test(k))return {videoId:k}
 }catch{}}
function youtube(){if(window.YT?.Player)return Promise.resolve();return api??=new Promise((ok,no)=>{window.onYouTubeIframeAPIReady=ok;let s=document.createElement('script');s.src='https://www.youtube.com/iframe_api';s.onerror=no;document.head.append(s);setTimeout(no,15000)})}
async function lookup(g,title,author,duration){
 let clean=title.replace(/\s*[\[(][^\])]*(official|video|audio|lyrics?|visualizer|HD|4K)[^\])]*[\])]/gi,'').replace(/\s*\|.*/,'').trim()
 let parts=clean.split(/\s+[-–—]\s+/),artist=parts.length>1?parts.shift():author.replace(/(VEVO| - Topic)$/i,''),name=parts.join(' - ')
 $('song').textContent=name;$('artist').textContent=artist
 info.textContent='Looking for synced lyrics…'
 try{
 for(let q of [{track_name:name,artist_name:artist},{q:clean}]){
 let r=await fetch('https://lrclib.net/api/search?'+new URLSearchParams(q),{signal:AbortSignal.timeout(10000)})
 if(!r.ok)throw Error()
 let hits=await r.json();if(g!==generation)return
 let best=hits.filter(h=>h.syncedLyrics&&(!duration||Math.abs(h.duration-duration)<35)).sort((a,b)=>Math.abs(a.duration-duration)-Math.abs(b.duration-duration))[0]
 if(!best)continue
 rows=[...best.syncedLyrics.matchAll(/\[(\d+):(\d+(?:\.\d+)?)\]([^\n]*)/g)].map(m=>[60*m[1]+Number(m[2]),m[3].trim()]).sort((a,b)=>a[0]-b[0])
 if(rows.length){render();info.textContent='Synced via LRCLIB · Click a line to jump';return}
 }
 info.textContent='No timed lyrics for this version. Try the official audio.'
 }catch{if(g===generation)info.textContent='Lyrics service unavailable. Press Play to retry.'}}
function resetLyrics(videoId=''){
 generation++
 id=videoId
 rows=[]
 offset=0
 if(id)try{offset=Number(localStorage.getItem('glow:'+id))||0}catch{}
 adjust(0)
 $('sky').style.backgroundImage=id?'url(https://i.ytimg.com/vi/'+id+'/hqdefault.jpg)':''
 $('song').textContent='YouTube'
 $('artist').textContent=''
 render()
}
document.querySelector('form').onsubmit=async e=>{
 e.preventDefault()
 const source=parseYouTubeLink(document.querySelector('input').value.trim())
 if(!source){info.textContent='Paste a YouTube video or playlist link.';return}
 const request=++submission
 player?.destroy?.()
 player=null
 resetLyrics()
 $('media').innerHTML='<div id="yt"></div>'
 info.textContent='Connecting to YouTube…'
 try{
  await youtube()
  if(request!==submission)return
  let requested=false, failed=false
  function identify({target}){
   if(request!==submission)return
   const data=target.getVideoData?.()
   if(!data?.video_id)return
   if(data.video_id!==id){
    resetLyrics(data.video_id)
    requested=false
    failed=false
    info.textContent='Loading track details…'
   }
   if(requested||failed||!data.title)return
   requested=true
   lookup(generation,data.title,data.author||'',target.getDuration())
  }
  player=new YT.Player('yt',{width:'100%',height:'100%',videoId:source.videoId??'',
   playerVars:{playsinline:1,origin:location.origin},events:{
    onReady:event=>{
     if(request!==submission)return
     info.textContent='Press play in the video if needed.'
     if(source.list)event.target.loadPlaylist({list:source.list,listType:'playlist',index:source.index})
     else{event.target.playVideo();identify(event)}
    },
    onStateChange:identify,
    onAutoplayBlocked:()=>{if(request===submission)info.textContent='Press play in the video to start playback.'},
    onError:()=>{
     if(request!==submission)return
     resetLyrics(id)
     failed=true
     info.textContent=source.list?'YouTube cannot play this playlist item. Try the next video.':'YouTube cannot play this embed. Try another video.'
    }
   }})
  setTimeout(()=>{
   if(request===submission&&!requested&&!failed)info.textContent='Video details unavailable. Try playing the video or use another link.'
  },12000)
 }catch{
  if(request!==submission)return
  api=null
  info.textContent='YouTube unavailable. Check your connection and retry.'
 }
}
render();setInterval(tick,50)
</script>"""
class Handler(BaseHTTPRequestHandler):
 def do_GET(self):
  if self.path=='/':
   content_type='text/html; charset=utf-8'
   data=PAGE.encode()
  elif self.path=='/favicon.png':
   icon=Path(__file__).with_name('favicon.png')
   if not icon.is_file():return self.send_error(404)
   content_type='image/png'
   data=icon.read_bytes()
  else:return self.send_error(404)
  self.send_response(200)
  self.send_header('Content-Type',content_type)
  self.send_header('Content-Length',str(len(data)))
  self.end_headers()
  self.wfile.write(data)
if __name__=='__main__':
 server=ThreadingHTTPServer(('127.0.0.1',3000),Handler)
 url='http://127.0.0.1:3000/'
 print('Glow is running at',url,'— close this terminal to stop.')
 threading.Timer(.4,webbrowser.open,args=(url,)).start()
 server.serve_forever()
