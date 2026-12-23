from http.server import ThreadingHTTPServer
from pathlib import Path
import webbrowser, threading
from urllib.parse import urlsplit
from api.chapters import handler as ChapterHandler
PAGE=r"""<!doctype html><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>Glow • Karaoke</title>
<link rel="icon" type="image/png" href="favicon.png">
<style>
:root{color-scheme:dark;--cream:#fff4e3;--muted:#f6d7c0;--edge:#ffdfa942}
*{box-sizing:border-box}
body{margin:0;min-height:100svh;color:var(--cream);background:#1a1115;font:16px system-ui,sans-serif;isolation:isolate}
#sky{position:fixed;inset:-55px;z-index:-2;background:radial-gradient(ellipse at 29% 42%,#c74323,transparent 53%),radial-gradient(ellipse at 67% 30%,#de8d34,transparent 58%),linear-gradient(135deg,#281320,#873528 55%,#24101c);background-size:cover;background-position:center;filter:blur(36px) saturate(1.12)}
body::before{content:"";position:fixed;inset:0;z-index:-1;background:linear-gradient(180deg,#1b1017a8,transparent 28%,#1b10175e 65%,#120c13ef),linear-gradient(90deg,#210f1a30,#210f1a54)}
.shell{width:min(1360px,calc(100% - 80px));margin-inline:auto}
.glass{border:1px solid var(--edge);background:linear-gradient(135deg,#492822d9,#21141edb);box-shadow:0 12px 44px #11091060,inset 0 1px #fff1;backdrop-filter:blur(18px)}
header{display:grid;grid-template-columns:1fr minmax(290px,550px) 1fr;align-items:center;gap:20px;padding:26px 0}
.brand{display:flex;align-items:center;gap:10px;font-size:23px;letter-spacing:-.04em}
.brand img{width:34px;height:34px}
form,.controls,.transport{display:flex;align-items:center;gap:10px}
#play-form{min-width:0;border-radius:18px;padding:5px 5px 5px 15px}
#float{justify-self:end}
input{font:inherit;min-width:0;color:inherit}
#video-link{flex:1;border:0;background:transparent}
input::placeholder{color:var(--muted);opacity:.82}
button{cursor:pointer;color:inherit;background:#fff2;border:1px solid #fff3;border-radius:13px;font:650 14px system-ui;padding:10px 15px;white-space:nowrap}
button:hover{background:#fff3}
button:focus-visible,input:focus-visible,summary:focus-visible{outline:2px solid #ffd092;outline-offset:3px}
button:disabled{cursor:default;opacity:.55}
#play-form button,#preview{background:#ffe0af;color:#351b1a;border-color:#ffe9cb}
main{min-height:65vh;display:grid;grid-template-columns:minmax(240px,.8fr) minmax(0,1.2fr);align-items:center;gap:clamp(28px,6vw,96px)}
article{min-width:0}
#media{border:1px solid var(--edge);border-radius:24px;overflow:hidden;background:#180e17;box-shadow:0 25px 68px #160b14a0}
iframe,#demo{width:100%;height:auto;aspect-ratio:16/9;min-height:200px;border:0;display:block}
#demo{display:grid;place-items:end start;aspect-ratio:5/4;padding:24px;background:repeating-radial-gradient(ellipse at 70% 64%,transparent 0 22px,#ffd8a632 23px 24px),radial-gradient(circle at 70% 60%,#ffda94 0 11%,#e66e3b 11.5% 22%,transparent 42%),linear-gradient(150deg,#311629,#8d342e 58%,#2f172c)}
h2{margin:16px 0 3px;font-size:clamp(20px,3vw,34px);letter-spacing:-.035em;overflow-wrap:anywhere}
small,#info{color:var(--muted)}
#lyrics{height:clamp(300px,61vh,680px);overflow-wrap:anywhere}
footer{display:grid;gap:12px;justify-items:center;padding:8px 0 22px}
.transport{min-width:min(100%,420px);border-radius:22px;padding:8px 12px;gap:14px}
#toggle-playback{width:44px;height:44px;padding:0;border-radius:14px;font-size:16px;background:#ffe0af;color:#351b1a}
.timeline{flex:1;display:grid;gap:4px;min-width:100px}
.timeline progress{width:100%;height:8px;accent-color:#ffc178}
#clock,#shift{font-variant-numeric:tabular-nums;font-size:13px}
#shift{min-width:54px;text-align:center}
#info{margin:0;text-align:center;font-size:13px;min-height:1.4em}
#options{display:grid;gap:10px;padding-bottom:24px}
#options details{border:1px solid var(--edge);border-radius:14px;padding:13px 16px;background:#261822a8}
#options summary{cursor:pointer;width:max-content;max-width:100%}
#manual-form{margin-top:12px;flex-wrap:wrap}
#manual-form label{display:grid;gap:5px;flex:1;min-width:115px}
#manual-form input,#mix-step{padding:8px;background:#190f19;border:1px solid var(--edge);border-radius:7px}
#mix-step{width:7em;margin:10px 0}
#manual-error{display:block;margin-top:6px}
@media(max-width:760px){
 .shell{width:calc(100% - 32px)}
 header{grid-template-columns:1fr auto;gap:12px;padding:16px 0}
 #play-form{grid-column:1/-1;grid-row:2}
 main{grid-template-columns:1fr;gap:8px}
 #media{max-width:520px}
 #lyrics{height:clamp(230px,39vh,390px)}
 .transport{width:100%;min-width:0}
}
@media(max-width:460px){
 .transport{display:grid;grid-template-columns:auto minmax(0,1fr)}
 .controls{grid-column:1/-1;justify-content:center}
}
</style>
<style id=theme>
.verse{position:relative;overflow:hidden;mask-image:linear-gradient(transparent,#000 22% 78%,transparent);font:750 clamp(25px,4.1vw,65px)/1.13 system-ui;letter-spacing:-.045em}
.track{transition:transform .48s ease;position:absolute;width:100%;top:0}
.line{padding:.28em 0;color:#fff1dc70;cursor:pointer}
.live{color:#fff5e1;text-shadow:0 3px 26px #1609109c}
@media(prefers-reduced-motion:reduce){.track{transition:none}}
</style>
<div id=sky aria-hidden=true></div>
<header class=shell><strong class=brand><img src=favicon.png alt="">Glow</strong><form id=play-form class=glass><input id=video-link aria-label="YouTube link" placeholder="Paste a YouTube video or playlist link" required><button>Play ↗</button></form><button id=float class=glass>Float lyrics</button></header>
<main class=shell><article><div id=media><div id=demo><button id=preview>Preview lyrics</button></div></div><h2 id=song>Afterglow</h2><small id=artist>Glow · Silent timing demo</small></article><section id=lyrics class=verse aria-label="Synced lyrics"></section></main>
<footer class=shell>
 <div class="transport glass">
  <button id=toggle-playback type=button aria-label="Play preview">▶</button>
  <div class=timeline><span id=clock>0:00 / 0:21</span><progress id=progress aria-label="Playback progress" max=21 value=0></progress></div>
  <div class=controls aria-label="Lyric timing"><button id=early>Earlier</button><span id=shift>0.00s</span><button id=late>Later</button></div>
 </div>
 <p id=info role=status>Try the demo or paste a link to play music.</p>
</footer>
<div id=options class=shell>
<details id=mix-timing hidden><summary>Mix timing</summary>
<label>Timing change per chapter (seconds) <input id=mix-step type=number step=0.25 value=0></label>
<small>Enter −5 for 0 s, −5 s, −10 s, and so on.</small>
<button type=button id=reset-chapter-timing hidden>Use mix timing for this chapter</button>
</details>
<details id=manual hidden><summary>Match a song manually</summary>
<form id=manual-form>
<label>Artist<input id=manual-artist required></label>
<label>Song<input id=manual-song required></label>
<label>Song start<input id=manual-start placeholder="m:ss or seconds" required></label>
<button type=button id=use-time>Use current time</button>
<button>Find lyrics</button>
<button type=button id=automatic hidden>Use automatic lyrics</button>
</form><span id=manual-error role=status></span></details>
</div>
<script>
const $=s=>document.getElementById(s), info=$('info'),views=()=>[$('lyrics'),pip?.document.querySelector('.verse')].filter(Boolean)
let pip,player,id='',generation=0,submission=0,offset=0,playing=false,t=6,last=performance.now(),api
let video,selectedSong,timingKey='',chapterRequest=0
let rows=['Out past the city','Where the headlights fade','We chase the last light','Across the waves','Hold on to the afterglow','Until the morning breaks','And we find our way home'].map((s,i)=>[3*i,s])
function playbackTime(seconds){
 const whole=Math.max(0,Math.floor(seconds))
 return Math.floor(whole/60)+':'+String(whole%60).padStart(2,'0')
}
function updateDock(){
 const toggle=$('toggle-playback'),progress=$('progress'),clock=$('clock')
 const duration=submission?player?.getDuration?.()||0:21
 const active=submission?player?.getPlayerState?.()===1:playing
 const label=(active?'Pause':'Play')+(submission?' video':' preview')
 toggle.disabled=Boolean(submission&&!duration)
 if(toggle.getAttribute('aria-label')!==label){
  toggle.setAttribute('aria-label',label)
  toggle.textContent=active?'Ⅱ':'▶'
 }
 progress.max=duration||1
 progress.value=t
 const time=playbackTime(t)+' / '+playbackTime(duration)
 if(clock.textContent!==time)clock.textContent=time
}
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
 updateDock()
 updateSong()
 let x=t-offset,i=rows.findLastIndex(r=>r[0]<=x)
 for(let v of views()){
 let a=v.firstChild,l=a.children[Math.max(0,i)]
 if(!l)continue
 if(a.active!==i){a.querySelector('.live')?.classList.remove('live');if(i>=0)l.classList.add('live');a.active=i}
 a.style.transform='translateY('+(v.clientHeight*.47-l.offsetTop-l.offsetHeight/2)+'px)'
 }}
$('preview').onclick=()=>{playing=!playing;$('preview').textContent=playing?'Pause demo':'Preview lyrics';updateDock()}
$('toggle-playback').onclick=()=>{
 if(!submission){$('preview').click();return}
 if(player?.getPlayerState?.()===1)player.pauseVideo()
 else player?.playVideo?.()
}
function showOffset(value){
 offset=value
 $('shift').textContent=offset.toFixed(2)+'s'
 $('reset-chapter-timing').hidden=selectedSong?.override===undefined
}
function savedOffset(key){
 try{
  const saved=localStorage.getItem('glow:'+key)
  if(saved!==null&&Number.isFinite(Number(saved)))return Number(saved)
 }catch{}
}
function adjust(d){
 const value=offset+d
 if(selectedSong?.chapterIndex!==undefined)selectedSong.override=value
 showOffset(value)
 if(timingKey)try{
  const key=selectedSong?.chapterIndex===undefined?timingKey:'chapter-override:'+timingKey
  localStorage.setItem('glow:'+key,value)
 }catch{}
}
$('early').onclick=()=>adjust(-.25);$('late').onclick=()=>adjust(.25)
$('float').onclick=async()=>{
 try{if(pip){pip.close();return}
 pip=await documentPictureInPicture.requestWindow({width:520,height:310})
 let doc=pip.document;doc.head.append($('theme').cloneNode(true));doc.body.style='background:#090909;margin:0';doc.body.innerHTML='<div class="verse" style="height:100vh;margin:0 6vw;font-size:clamp(20px,5vw,55px)"></div>'
 let timer=pip.setInterval(tick,50);pip.onpagehide=()=>{pip?.clearInterval(timer);pip=null;$('float').textContent='Float lyrics'}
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
function songDetails(title,author=''){
 let clean=title.replace(/\s*[\[(][^\])]*(official|video|audio|lyrics?|visualizer|HD|4K)[^\])]*[\])]/gi,'').replace(/\s*\|.*/,'').trim()
 let parts=clean.split(/\s+[-–—]\s+/),artist=parts.length>1?parts.shift():author.replace(/(VEVO| - Topic)$/i,''),name=parts.join(' - ')
 return {name,artist}
}
function normalize(value){
 return (value||'').normalize('NFKD').toLowerCase().replace(/[^\p{L}\p{N}]/gu,'')
}
function offsetKey(song){
 return song.kind==='video'?id:id+':'+song.kind+':'+song.start+':'+normalize(song.artist+' '+song.name)
}
function chapterOffset(chapter){
 return chapter.override??(chapter.chapterIndex===0?0:chapter.chapterIndex*video.mixStep)
}
async function lookup(g,{name,artist,duration,start,kind,noMatch}){
 info.textContent='Looking for synced lyrics…'
 try{
 for(let q of [{track_name:name,artist_name:artist},{q:artist+' '+name}]){
 let r=await fetch('https://lrclib.net/api/search?'+new URLSearchParams(q),{signal:AbortSignal.timeout(10000)})
 if(!r.ok)throw Error()
 let hits=await r.json();if(g!==generation)return
 const matches=h=>normalize(h.trackName||h.name)===normalize(name)&&(!artist||normalize(h.artistName)===normalize(artist))
 let best=hits.filter(h=>h.syncedLyrics&&(kind==='video'
  ? !duration||Math.abs(h.duration-duration)<35
  : matches(h))).sort((a,b)=>(duration?Math.abs(a.duration-duration)-Math.abs(b.duration-duration):0))[0]
 if(!best)continue
 rows=[...best.syncedLyrics.matchAll(/\[(\d+):(\d+(?:\.\d+)?)\]([^\n]*)/g)]
  .map(m=>[start+60*m[1]+Number(m[2]),m[3].trim()])
  .filter(([time])=>kind!=='chapter'||time<start+duration).sort((a,b)=>a[0]-b[0])
 if(rows.length){render();info.textContent='Synced via LRCLIB · Click a line to jump';return}
 }
 info.textContent=noMatch||'No timed lyrics for this song. Try matching it manually or use the official audio.'
 }catch{if(g===generation)info.textContent='Lyrics service unavailable. Try matching the song again.'}}

function selectSong(song){
 if(selectedSong===song)return
 selectedSong=song
 const g=++generation
 rows=[]
 timingKey=offsetKey(song)
 showOffset(song.chapterIndex===undefined?savedOffset(timingKey)??0:chapterOffset(song))
 $('song').textContent=song.name
 $('artist').textContent=song.artist
 render()
 if(song.message)info.textContent=song.message
 else lookup(g,song)
}

function updateSong(){
 if(!video||video.manual||!video.chapters)return
 const index=video.chapters.findLastIndex(chapter=>t>=Math.max(0,chapter.start+chapterOffset(chapter)))
 if(index>=0)selectSong(video.chapters[index])
 else selectSong(video.beforeChapters)
}

async function loadVideoLyrics(data,duration){
 const current={...songDetails(data.title,data.author),kind:'video',duration,start:0}
 video=current
 if(duration<=8*60){selectSong(current);return}
 const request=++chapterRequest
 $('song').textContent=data.title
 $('artist').textContent=data.author||''
 info.textContent='Looking for a YouTube tracklist…'
 try{
  const result=await fetch('/api/chapters?v='+encodeURIComponent(id),{signal:AbortSignal.timeout(18000)})
  if(!result.ok)throw Error()
  const {chapters}=await result.json()
  if(request!==chapterRequest)return
  const available=chapters.filter(chapter=>chapter.start<duration)
  if(available.some(chapter=>songDetails(chapter.title).artist)){
   current.mixStep=savedOffset('mix-step:'+id)??0
   $('mix-step').value=current.mixStep
   $('mix-timing').hidden=false
   current.chapters=available.map(({title,start},i)=>{
    const details=songDetails(title)
    const chapter={...details,start,kind:'chapter',chapterIndex:i,duration:(available[i+1]?.start??duration)-start,
     message:details.artist?'':'This chapter has no artist and song label. Match it manually below.'}
    const key=offsetKey(chapter)
    // Older versions saved zero when opening an untouched chapter.
    chapter.override=savedOffset('chapter-override:'+key)??(savedOffset(key)||undefined)
    return chapter
   })
   current.beforeChapters={...current,kind:'chapter',message:'Waiting for the first song chapter.'}
   updateSong()
   return
  }
  current.noMatch='No usable song tracklist found. Match a song manually below.'
 }catch{
  if(request!==chapterRequest)return
  current.noMatch='Could not read the YouTube tracklist. Match a song manually below.'
 }
 if(!current.manual)selectSong(current)
}
function resetLyrics(videoId=''){
 generation++
 chapterRequest++
 video=null
 selectedSong=null
 id=videoId
 timingKey=''
 rows=[]
 showOffset(0)
 $('mix-step').value=0
 $('mix-timing').open=false
 $('mix-timing').hidden=true
 $('manual-form').reset()
 $('manual').open=false
 $('manual').hidden=!id
 $('automatic').hidden=true
 $('manual-error').textContent=''
 $('sky').style.backgroundImage=id?'url(https://i.ytimg.com/vi/'+id+'/hqdefault.jpg)':''
 $('song').textContent='YouTube'
 $('artist').textContent=''
 render()
}
function parseStart(value){
 if(/^\d+(?:\.\d+)?$/.test(value))return Number(value)
 if(!/^(?:\d+:)?\d+:[0-5]\d(?:\.\d+)?$/.test(value))return NaN
 const parts=value.split(':').map(Number)
 if(parts.length===3&&parts[1]>=60)return NaN
 return parts.reduce((seconds,part)=>seconds*60+part,0)
}
$('mix-step').onchange=()=>{
 if(!video?.chapters)return
 const value=$('mix-step').valueAsNumber
 if(!Number.isFinite(value)){$('mix-step').value=video.mixStep;return}
 video.mixStep=value
 try{localStorage.setItem('glow:mix-step:'+id,value)}catch{}
 if(selectedSong?.chapterIndex!==undefined)showOffset(chapterOffset(selectedSong))
 tick()
}
$('reset-chapter-timing').onclick=()=>{
 if(selectedSong?.chapterIndex===undefined)return
 delete selectedSong.override
 try{
  localStorage.removeItem('glow:chapter-override:'+timingKey)
  localStorage.removeItem('glow:'+timingKey)
 }catch{}
 showOffset(chapterOffset(selectedSong))
 tick()
}
$('use-time').onclick=()=>{
 $('manual-start').value=(player?.getCurrentTime?.()||0).toFixed(2)
}
$('manual-form').onsubmit=event=>{
 event.preventDefault()
 if(!video)return
 const artist=$('manual-artist').value.trim(),name=$('manual-song').value.trim()
 const start=parseStart($('manual-start').value.trim())
 if(!artist||!name||!Number.isFinite(start)||start>=video.duration){
  $('manual-error').textContent='Enter an artist, a song, and a start time within the video.'
  return
 }
 $('manual-error').textContent=''
 $('automatic').hidden=false
 video.manual=true
 selectSong({name,artist,start,kind:'manual'})
}
$('automatic').onclick=()=>{
 if(!video)return
 video.manual=false
 $('automatic').hidden=true
 if(video.chapters)updateSong()
 else if(video.duration<=8*60||video.noMatch)selectSong(video)
 else selectSong({...video,message:'Looking for a YouTube tracklist…'})
}
$('play-form').onsubmit=async e=>{
 e.preventDefault()
 const source=parseYouTubeLink($('video-link').value.trim())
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
   const duration=target.getDuration()
   if(requested||failed||!data.title||!duration)return
   requested=true
   loadVideoLyrics(data,duration)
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
class Handler(ChapterHandler):
 def do_GET(self):
  path=urlsplit(self.path).path
  if path=='/api/chapters':return super().do_GET()
  if path=='/':
   content_type='text/html; charset=utf-8'
   data=PAGE.encode()
  elif path=='/favicon.png':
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
