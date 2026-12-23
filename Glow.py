from http.server import ThreadingHTTPServer
from pathlib import Path
import webbrowser, threading
from urllib.parse import urlsplit
from api.chapters import handler as ChapterHandler
PAGE=r"""<!doctype html><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>Glow • Karaoke</title>
<link rel="icon" type="image/png" href="favicon.png">
<style>
*{box-sizing:border-box}body{margin:0;background:#101320;color:white;font:16px system-ui}#sky{position:fixed;inset:-12%;z-index:-2;background:radial-gradient(ellipse at 25% 15%,#ff9846,transparent 55%),linear-gradient(155deg,#60284c,#943f39 40%,#147699 70%,#141251);background-size:cover;background-position:center;filter:blur(68px) brightness(.54)}
header,main,footer,form,.controls{display:flex;align-items:center;gap:12px}header,footer{justify-content:space-between;padding:22px 5vw}header strong{font-size:26px;letter-spacing:-1px}form{background:#100e1e55;border:1px solid #fff3;border-radius:30px;padding:5px 5px 5px 20px;width:min(52vw,600px)}input{background:none;border:none;color:white;font:inherit;min-width:0;flex:1}input::placeholder{color:#fffc}button{cursor:pointer;color:white;background:#ffffff1c;border:1px solid #fff3;border-radius:26px;font:600 14px system-ui;padding:11px 18px}button:hover{background:#fff4}form button,#demo button{background:white;color:#181424}main{min-height:calc(100vh - 190px);justify-content:center;gap:6vw}article{width:37vw;text-align:center}iframe,#demo{width:100%;height:auto;aspect-ratio:16/9;min-height:200px;border:0;border-radius:18px;box-shadow:0 20px 65px #0004}#demo{width:min(100%,43vh);aspect-ratio:1;margin:auto;display:grid;place-items:center;background:repeating-radial-gradient(circle at 50% 74%,transparent 0 12px,#fff3 13px 14px),radial-gradient(circle at 50% 74%,#fff7ac 0 16%,transparent 16.4%),linear-gradient(#161449,#d35454 48%,#ffb368 74%,#115476 75%,#101834)}h2{margin:20px 0 4px}small,footer{color:#fffc}footer{font-size:14px}#lyrics{width:45vw;height:68vh}#shift{min-width:54px;text-align:center}
@media(max-width:780px){header,main,footer{flex-direction:column}article,form,#lyrics{width:90vw}#lyrics{height:40vh}}
#manual{margin:0 5vw 24px;text-align:left}
#manual summary{cursor:pointer;width:max-content}
#manual-form{width:auto;max-width:760px;margin-top:12px;flex-wrap:wrap;border-radius:18px;padding:12px}
#manual-form label{display:grid;gap:5px;flex:1;min-width:115px}
#manual-form input{padding:8px;background:#100e1e88;border-radius:6px}
#manual-error{display:block;margin-top:6px}
#mix-timing{margin:0 5vw 16px}
#mix-timing summary{cursor:pointer;width:max-content}
#mix-step{width:7em;padding:8px;background:#100e1e88;border-radius:6px}
</style>
<style id=theme>
.verse{position:relative;overflow:hidden;mask-image:linear-gradient(transparent,#000 22% 78%,transparent);font:700 clamp(23px,3vw,58px)/1.19 system-ui;letter-spacing:-.035em}
.track{transition:transform .48s ease;position:absolute;width:100%;top:0}
.line{padding:.32em 0;color:#ffffff62;cursor:pointer}
.live{color:white}
</style>
<div id=sky></div><header><strong>◖ Glow</strong><form id=play-form><input id=video-link aria-label="YouTube link" placeholder="Paste a YouTube video or playlist link" required><button>Play ↗</button></form><button id=float>▣　Float lyrics</button></header>
<main><article><div id=media><div id=demo><button id=preview>▶　Preview lyrics</button></div></div><h2 id=song>Afterglow</h2><small id=artist>Glow · Silent timing demo</small></article><div id=lyrics class=verse></div></main>
<footer><span id=info role=status>Try the demo or paste a link to play music.</span><div class=controls>Lyrics <button id=early>Earlier</button><span id=shift>0.0s</span><button id=late>Later</button></div></footer>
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
<script>
const $=s=>document.getElementById(s), info=$('info'),views=()=>[$('lyrics'),pip?.document.querySelector('.verse')].filter(Boolean)
let pip,player,id='',generation=0,submission=0,offset=0,playing=false,t=6,last=performance.now(),api
let video,selectedSong,timingKey='',chapterRequest=0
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
 updateSong()
 let x=t-offset,i=rows.findLastIndex(r=>r[0]<=x)
 for(let v of views()){
 let a=v.firstChild,l=a.children[Math.max(0,i)]
 if(!l)continue
 if(a.active!==i){a.querySelector('.live')?.classList.remove('live');if(i>=0)l.classList.add('live');a.active=i}
 a.style.transform='translateY('+(v.clientHeight*.47-l.offsetTop-l.offsetHeight/2)+'px)'
 }}
$('preview').onclick=()=>{playing=!playing;$('preview').textContent=playing?'Ⅱ　Pause demo':'▶　Preview lyrics'}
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
