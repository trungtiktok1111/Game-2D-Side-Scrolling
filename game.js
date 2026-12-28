'use strict';
(() => {
 const W=1280,H=720,D=window.WORLD,$=id=>document.getElementById(id),canvas=$('stage'),ctx=canvas.getContext('2d',{alpha:false});
 const sprites=new Map(),assets=new Map(D.assets.map(a=>[a.id,a])),keys=new Set(),hold=new Set(),clamp=(v,a,b)=>Math.max(a,Math.min(b,v));
 const SAVE='side-scrolling-environment-v02';
 const blank=()=>({v:1,map:'town',x:555,quest:'new',survey:[],completed:false});
 let state=blank();try{const s=JSON.parse(localStorage.getItem(SAVE));if(s?.v===1&&D.maps[s.map]&&Number.isFinite(s.x)&&['new','active','return','done'].includes(s.quest)&&Array.isArray(s.survey)){state={...blank(),...s};state.survey=[...new Set(s.survey.filter(id=>['survey1','survey2','survey3'].includes(id)))];state.x=clamp(state.x,70,D.maps[state.map].width-70)}}catch(e){}
 let map=D.maps[state.map],camera=clamp(state.x-W*.5,0,map.width-W),facing=1,destination=null,nearest=null,ready=false,last=0,acc=0,toastTimer=0,saveTimer=0,showDebug=false,maxScale=0,draws=0,elapsed=0,animTime=0,moving=false,animFrame=0;
 const isOpen=() => !$('modal').hidden;
 function save(){try{localStorage.setItem(SAVE,JSON.stringify(state))}catch(e){}}
 function notify(t){$('toast').textContent=t;$('toast').classList.add('show');clearTimeout(toastTimer);toastTimer=setTimeout(()=>$('toast').classList.remove('show'),2700)}
 function load(a){return new Promise((yes,no)=>{const i=new Image();i.onload=()=>{sprites.set(a.id,i);yes()};i.onerror=()=>no(new Error(a.path));i.src=a.path})}
 function pos(id,x,y,h,flip=false,camFactor=1,anchored=true){
  const a=assets.get(id),im=sprites.get(id);if(!a||!im)return;
  const r=Math.min(h/im.height,1),w=im.width*r,hh=im.height*r;
  const pivot=anchored?(flip?im.width-a.anchor[0]:a.anchor[0])*r:0;
  const xx=x-camera*camFactor-pivot,yy=y-(anchored?a.anchor[1]*r:0);
  if(xx+w<0||xx>W||yy+hh<0||yy>H)return;
  ctx.save();if(flip){ctx.translate(xx+w,yy);ctx.scale(-1,1);ctx.drawImage(im,0,0,w,hh)}else ctx.drawImage(im,xx,yy,w,hh);ctx.restore();draws++;maxScale=Math.max(maxScale,r);
  if(showDebug){ctx.strokeStyle='#f5d385';ctx.strokeRect(xx,yy,w,hh);ctx.fillStyle='#ec614a';ctx.fillRect(x-camera*camFactor-2,y-2,4,4)}
 }
 function tile(id,top,height,anchor=0,factor=1,min=-Infinity,max=Infinity){
  const im=sprites.get(id),r=Math.min(height/im.height,1),w=im.width*r;let first=Math.floor((camera*factor-anchor)/w);
  for(let k=first;k<=first+Math.ceil(W/w)+1;k++){const x=anchor+k*w;if(x>=min-.1&&x+w<=max+.1)pos(id,x,top,height,Math.abs(k)%2===1,factor,false)}
 }
 // Sprite frame is anchored by the foot, not the bounding rectangle.
 function actor(){
  const a=assets.get(moving?'walk':'idle'),im=sprites.get(a.id);
  if(!im){pos('monk',state.x,map.footY,144,facing<0);return}
  const [fw,fh]=a.frame,r=moving?.51:.435;
  animFrame=Math.floor(animTime*1000/a.duration)%a.count;
  const x=state.x-camera,y=map.footY;
  ctx.save();ctx.translate(x,y);if(facing<0)ctx.scale(-1,1);
  ctx.drawImage(im,(animFrame%a.columns)*fw,Math.floor(animFrame/a.columns)*fh,fw,fh,-a.anchor[0]*r,-a.anchor[1]*r,fw*r,fh*r);
  ctx.restore();draws++;maxScale=Math.max(maxScale,r);
 }
 const noise=n=>{const v=Math.sin(n*78.233+13.71)*43758.5453;return v-Math.floor(v)};
 function atmosphere(town){
  // Subtle independent depth: drift through the world rather than attached to the screen.
  for(let i=0;i<36;i++){
   const f=noise(i+11),x=((noise(i+27)*2400+elapsed*(9+f*12))%2400)-120-camera*.82;
   const y=130+noise(i+99)*425+Math.sin(elapsed*.7+i)*16;
   if(x<-12||x>W+12)continue;
   ctx.save();ctx.translate(x,y);ctx.rotate(elapsed*.7+i);ctx.globalAlpha=.34+f*.24;
   ctx.fillStyle=town&&i%3===0?'#f5acd0':i%4===0?'#e5da91':'#b8cc63';
   ctx.beginPath();ctx.ellipse(0,0,2.6+f*2,1.2+f*.8,0,0,Math.PI*2);ctx.fill();ctx.restore();
  }
  // Animate glints only across the actual painted pond, with the bottom ramp kept unobstructed.
  if(town){
   ctx.save();ctx.beginPath();ctx.rect(0,632,W,76);ctx.clip();
   for(let i=0;i<65;i++){
    const x=noise(i+401)*2160-camera,y=635+noise(i+501)*73;
    if(x<-50||x>W+50)continue;
    const pulse=(Math.sin(elapsed*1.8+i*2.39)+1)/2;
    ctx.strokeStyle='rgba(188,247,236,'+(pulse*.26)+')';ctx.lineWidth=1;
    const dx=Math.sin(elapsed*.7+i)*9;
    ctx.beginPath();ctx.moveTo(x+dx,y);ctx.lineTo(x+dx+9+noise(i)*36,y);ctx.stroke();
   }ctx.restore();
  }
  // Fine descending water highlights, registered to the painted waterfalls.
  for(const [bx,by,bw,bh] of (town?[[1318,186,118,64],[1500,403,50,60]]:[[1842,174,38,86],[1870,285,48,91]])){
   ctx.save();ctx.beginPath();ctx.rect(bx-camera,by,bw,bh);ctx.clip();
   for(let i=0;i<14;i++){
    const x=bx+bw*noise(i+bx)-camera,y=by+((elapsed*46+noise(i+by)*bh)%bh);
    ctx.strokeStyle='rgba(212,248,255,.15)';ctx.lineWidth=1+noise(i)*1.3;
    ctx.beginPath();ctx.moveTo(x,y);ctx.lineTo(x-1,y+9+noise(i+7)*10);ctx.stroke();
   }ctx.restore();
  }
 }
 function foreground(){
  // Assets sit below the walking lane; closer foliage scrolls faster than the panorama.
  for(const [id,x,y,h,flip] of map.foreground||[]){
   ctx.save();
   const drift=id==='nearbamboo'?Math.sin(elapsed*1.15+x)*1.8:0;
   pos(id,x+drift,y,h,flip,1.12);
   ctx.restore();
  }
 }
 function render(){
  if(!ready)return;draws=0;maxScale=0;
  const t=map.id==='town',foot=map.footY,im=sprites.get(map.panorama);
  // Native panorama: a single continuous painting, no mirrored tiles or seams.
  ctx.drawImage(im,0,0,im.width,im.height,-camera,0,map.width,H);
  draws++;
  atmosphere(t);
  // Contact shadow stays on the stone ground; main sprite uses its original foot anchor.
  const sx=state.x-camera;
  const shadow=ctx.createRadialGradient(sx,foot-2,1,sx,foot-2,40);
  shadow.addColorStop(0,'#18251f75');shadow.addColorStop(1,'#18251f00');
  ctx.save();ctx.translate(sx,foot);ctx.scale(1,.25);ctx.translate(-sx,-foot);ctx.fillStyle=shadow;ctx.beginPath();ctx.arc(sx,foot,40,0,Math.PI*2);ctx.fill();ctx.restore();
  actor();
  foreground();
  // Contextual location markers: only the nearest relevant point has a text label.
  for(const p of map.interactions){
    const px=p.x-camera;if(px<30||px>W-30)continue;
    const done=state.survey.includes(p.id),close=Math.abs(p.x-state.x)<280;
    const yy=foot-168;
    ctx.save();ctx.translate(px,yy);ctx.shadowColor='#09150d';ctx.shadowBlur=7;
    ctx.strokeStyle='#5f431c';ctx.fillStyle=done?'#b6d99b':'#f9d584';
    ctx.beginPath();ctx.moveTo(0,-12);ctx.lineTo(12,0);ctx.lineTo(0,12);ctx.lineTo(-12,0);ctx.closePath();ctx.fill();ctx.lineWidth=1.5;ctx.stroke();ctx.shadowBlur=0;
    ctx.font="bold 15px Georgia,serif";ctx.textAlign='center';ctx.textBaseline='middle';ctx.fillStyle='#3c321d';ctx.fillText(done?'✓':p.kind==='portal'?'›':'!',0,0);
    if(close){ctx.font='bold 13px "Noto Sans", Arial, sans-serif';const label=p.label,ww=ctx.measureText(label).width+20;ctx.fillStyle='#1b261edc';ctx.strokeStyle='#d1ad63';ctx.beginPath();ctx.roundRect(-ww/2,-42,ww,23,5);ctx.fill();ctx.stroke();ctx.fillStyle='#fff0c3';ctx.fillText(label,0,-30)}
    ctx.restore();
  }
  if(destination!==null){ctx.strokeStyle='#edd18c';ctx.lineWidth=2;ctx.beginPath();ctx.ellipse(destination-camera,foot,13,5,0,0,Math.PI*2);ctx.stroke()}
  if(showDebug){ctx.setLineDash([6,5]);ctx.strokeStyle='#fff2b8';ctx.beginPath();ctx.moveTo(0,foot);ctx.lineTo(W,foot);ctx.stroke();ctx.setLineDash([])}
 }
 function updateUI(){
  if($('track').dataset.map!==map.id){$('track').dataset.map=map.id;$('track').style.backgroundImage='url('+assets.get(map.panorama).path+')'}
  $('zone').textContent=map.name;$('zone-type').textContent=map.id==='town'?'Khu vực an toàn':'Khu vực thăm dò';
  $('position').textContent='Vị trí: '+Math.round(state.x/map.width*100)+'%';$('playerMark').style.left=(state.x/map.width*100)+'%';$('viewRange').style.left=(camera/map.width*100)+'%';$('viewRange').style.width=(W/map.width*100)+'%';
  $('safeLabel').textContent=map.id==='town'?'KHU VỰC AN TOÀN':'KHU VỰC THĂM DÒ';
  const q={new:['Khởi hành giang hồ','Đến bảng nhiệm vụ tại thành trấn.',''],active:['Khảo sát Trúc Ảnh lâm','Tìm ba mốc khảo sát ngoài thành trấn.',state.survey.length+' / 3 mốc'],return:['Khảo sát hoàn tất','Trở về bảng nhiệm vụ trong thành trấn.','3 / 3 mốc'],done:['Khởi hành giang hồ','Đã hoàn thành nhiệm vụ khảo sát.','✓ Hoàn thành']}[state.quest];
  $('questTitle').textContent=q[0];$('questText').textContent=q[1];$('questProgress').textContent=q[2];
  nearest=map.interactions.reduce((best,p)=>Math.abs(p.x-state.x)<140&&(!best||Math.abs(p.x-state.x)<Math.abs(best.x-state.x))?p:best,null);
  $('interaction').hidden=!nearest||isOpen();if(nearest)$('interactLabel').textContent=nearest.label;
 }
 function travel(id,x){moving=false;animTime=0;map=D.maps[id];state.map=id;state.x=clamp(x,70,map.width-70);destination=null;keys.clear();hold.clear();camera=clamp(state.x-W*.5,0,map.width-W);hide();save();updateUI();notify('Đã đến '+map.name)}
 function dialog(title,html){keys.clear();hold.clear();destination=null;$('modalTitle').textContent=title;$('modalContent').innerHTML=html;$('modal').hidden=false;$('interaction').hidden=true;$('close').focus()}
 function hide(){$('modal').hidden=true;keys.clear();hold.clear();updateUI()}
 function questDialog(){
  if(state.quest==='new'){dialog('Bảng nhiệm vụ','<p>Hãy ra khỏi thành trấn, tìm và ghi nhận ba mốc trên đường Trúc Ảnh lâm rồi trở về báo cáo.</p><button class="action primary" id="accept">Nhận nhiệm vụ khảo sát</button>');$('accept').onclick=()=>{state.quest='active';save();hide();notify('Đã nhận nhiệm vụ. Đi về phía cổng bên phải.')}} 
  else if(state.quest==='return'){dialog('Bảng nhiệm vụ','<p>Ba mốc đã được ghi nhận. Bạn đã hoàn thành đường khảo sát.</p><button class="action primary" id="finish">Hoàn thành nhiệm vụ</button>');$('finish').onclick=()=>{state.quest='done';state.completed=true;save();hide();notify('Hoàn thành nhiệm vụ!')}} 
  else dialog('Nhiệm vụ hiện tại',state.quest==='done'?'<p>✓ Đã hoàn thành nhiệm vụ khảo sát. Bạn có thể tiếp tục tự do khám phá hai khu vực.</p>':'<p>Đi đến Trúc Ảnh lâm và tương tác với ba điểm khảo sát.</p><p>Tiến độ: '+state.survey.length+'/3</p>');
 }
 function interact(){
  if(!nearest||isOpen())return;const p=nearest;
  if(p.kind==='portal'){travel(p.target,p.spawn);return}
  if(p.kind==='quest'){questDialog();return}
  if(p.kind==='rest'){dialog('Khách điếm','<p>Bạn đang ở khu vực an toàn. Hãy nghỉ chân rồi tiếp tục hành trình.</p><button class="action" id="rest">Nghỉ chân</button>');$('rest').onclick=()=>{hide();notify('Đã nghỉ chân tại khách điếm.')};return}
  if(p.kind==='survey'){
   if(state.quest==='new'){notify('Hãy nhận nhiệm vụ tại bảng trong thành trấn.');return}
   if(state.survey.includes(p.id)){notify('Mốc này đã được ghi nhận.');return}
   if(state.quest==='done')return;
   state.survey.push(p.id);if(state.survey.length===3)state.quest='return';save();updateUI();notify(state.quest==='return'?'Đã đủ ba mốc. Trở về thành trấn!':'Đã khảo sát '+state.survey.length+'/3 mốc.');
  }
 }
 function mapDialog(){
  dialog('Bản đồ giang hồ','<p>Hai khu vực được nối bằng cổng. Chọn khu vực để đặt đích đến cổng gần nhất, không dịch chuyển tức thời.</p><button class="action '+(map.id==='town'?'primary':'')+'" id="goTown">Thanh Trúc trấn '+(map.id==='town'?'· Đang ở':'· Cổng trở về')+'</button><button class="action '+(map.id==='forest'?'primary':'')+'" id="goForest">Trúc Ảnh lâm '+(map.id==='forest'?'· Đang ở':'· Cổng bên phải')+'</button><small>Đi đến cổng rồi nhấn E để chuyển cảnh.</small>');
  for(const [id,target] of [['goTown','town'],['goForest','forest']])$(id).onclick=()=>{hide();if(map.id!==target){destination=map.interactions.find(p=>p.kind==='portal'&&p.target===target).x;notify('Đang đi đến cổng chuyển khu vực.')}else notify('Bạn đang ở khu vực này.')};
 }
 function profile(){dialog('Nhân vật chính','<div class="row"><img src="'+assets.get('monk').path+'" alt="Thiếu Lâm Quyền"><div><h3>Thiếu Lâm Quyền</h3><p>Nam · Hệ Kim · Cận chiến<br>Cấp 1 · Tầng võ công 1</p><small>Nhân vật chính bắt buộc xuất trận. Hình ảnh nhân vật đang ở giai đoạn thử nghiệm.</small></div></div><p>Đây là bản dựng môi trường. Thuộc tính, võ công, trang bị và đội hình chưa nối với dữ liệu chiến đấu chính thức.</p>')}
 function settings(){dialog('Cài đặt · v0.3','<button class="action" id="debug">Điểm neo và vùng vẽ: '+(showDebug?'Bật':'Tắt')+'</button><button class="action" id="reset">Khởi đầu lại nhiệm vụ khảo sát</button>');$('debug').onclick=()=>{showDebug=!showDebug;$('debug').textContent='Điểm neo và vùng vẽ: '+(showDebug?'Bật':'Tắt')};$('reset').onclick=()=>{dialog('Khởi đầu lại?','<p>Xóa tiến trình khảo sát lưu trên thiết bị này.</p><button id="yesReset" class="action primary">Xác nhận</button><button id="noReset" class="action">Hủy</button>');$('yesReset').onclick=()=>{state=blank();travel('town',555)};$('noReset').onclick=settings}}
 function step(dt){
  elapsed+=dt;const before=state.x;
  if(!isOpen()){
   const left=keys.has('a')||keys.has('arrowleft')||hold.has(-1),right=keys.has('d')||keys.has('arrowright')||hold.has(1);
   let dir=Number(right)-Number(left);
   if(left||right)destination=null;
   if(destination!==null){const dx=destination-state.x;if(Math.abs(dx)<=3){state.x=destination;destination=null}else dir=Math.sign(dx)}
   if(dir){facing=dir;const dx=dir*183*dt;state.x=clamp(destination!==null&&Math.abs(destination-state.x)<Math.abs(dx)?destination:state.x+dx,70,map.width-70)}
   const target=clamp(state.x-W*.5,0,map.width-W);camera+=(target-camera)*(1-Math.exp(-dt*12));if(Math.abs(target-camera)<.25)camera=target;
  }
  const nextMoving=Math.abs(state.x-before)>.05;if(nextMoving!==moving){moving=nextMoving;animTime=0}else animTime+=dt;
  saveTimer+=dt;if(saveTimer>=1){saveTimer=0;save()}
 }
 function loop(ms){if(!last)last=ms;acc+=Math.min(.05,(ms-last)/1000);last=ms;while(acc>=1/60){step(1/60);acc-=1/60}render();updateUI();requestAnimationFrame(loop)}
 window.addEventListener('keydown',e=>{const k=e.key.toLowerCase();if(['a','d','arrowleft','arrowright','e','escape'].includes(k)){e.preventDefault();if(k==='escape'){hide();return}if(isOpen())return;if(k==='e'&&!e.repeat)interact();else keys.add(k)}});
 window.addEventListener('keyup',e=>keys.delete(e.key.toLowerCase()));window.addEventListener('blur',()=>{keys.clear();hold.clear()});window.addEventListener('pagehide',save);
 for(const [id,n] of [['left',-1],['right',1]]){$(id).onpointerdown=e=>{if(isOpen())return;e.currentTarget.setPointerCapture(e.pointerId);hold.add(n)};$(id).onpointerup=$(id).onpointercancel=$(id).onlostpointercapture=()=>hold.delete(n)}
 canvas.onpointerdown=e=>{if(isOpen()||!ready)return;const rect=canvas.getBoundingClientRect(),x=(e.clientX-rect.left)*W/rect.width;destination=clamp(camera+x,70,map.width-70)};
 $('interact').onclick=interact;$('close').onclick=hide;$('mapBtn').onclick=$('homeBtn').onclick=mapDialog;$('character').onclick=$('characterNav').onclick=profile;$('settings').onclick=settings;$('questBtn').onclick=()=>{if(nearest?.kind==='quest')questDialog();else dialog('Nhiệm vụ','<p>'+$('questText').textContent+'</p><p>'+$('questProgress').textContent+'</p>')};
 Promise.all(D.assets.map(load)).then(()=>{ready=true;$('loading').hidden=true;updateUI();requestAnimationFrame(loop)}).catch(e=>{$('loading').textContent='Không tải được tài nguyên: '+e.message});
 // Read-only QA state for browser evidence.
 window.gameInspect=()=>({ready,map:map.id,x:state.x,camera,quest:state.quest,survey:[...state.survey],completed:state.completed,maxScale,draws,assets:sprites.size,version:'v0.3',motion:moving?'walk':'idle',frame:animFrame,elapsed});
})();

