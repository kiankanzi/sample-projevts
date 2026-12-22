(()=>{
const $=(s,r=document)=>r.querySelector(s),$$=(s,r=document)=>[...r.querySelectorAll(s)],root=document.documentElement;
const calm=matchMedia('(prefers-reduced-motion:reduce)').matches,T=window.Tahvil||{};
const fa=(n,p=0)=>String(Math.floor(n)).padStart(p,'0').replace(/\d/g,d=>'۰۱۲۳۴۵۶۷۸۹'[d]),big=n=>Math.round(n).toLocaleString('fa-IR'),clamp=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),lerp=(a,b,t)=>a+(b-a)*t,smooth=t=>t*t*(3-2*t);
const TZ={timeZone:'Asia/Tehran'},J=o=>new Intl.DateTimeFormat('fa-IR-u-ca-persian',{...TZ,...o}),dm=J({day:'numeric',month:'long'}),clock=new Intl.DateTimeFormat('fa-IR',{...TZ,hour:'2-digit',minute:'2-digit',second:'2-digit',hourCycle:'h23'});
const year=d=>+new Intl.DateTimeFormat('en-US-u-ca-persian',{...TZ,year:'numeric'}).formatToParts(d).find(p=>p.type==='year').value;

/* menu */
const burger=$('.burger'),nav=$('#nav'),menu=o=>{document.body.classList.toggle('menu',o);burger.setAttribute('aria-expanded',o);burger.textContent=o?'بستن':'فهرست';document.body.style.overflow=o?'hidden':''};
burger.onclick=()=>menu(!document.body.classList.contains('menu'));nav.onclick=e=>e.target.closest('a')&&menu(false);
addEventListener('keydown',e=>{if(e.key==='Escape'&&document.body.classList.contains('menu')){menu(false);burger.focus()}});

/* the header: clear over a pinned scene, solid elsewhere, out of the way while reading */
const top=$('.top'),zones=$$('.stage,.cfg,.year');let ly=scrollY;
const head=()=>{const y=scrollY,over=zones.some(z=>{const r=z.getBoundingClientRect();return z.classList.contains('cfg')?r.top<=1&&r.top>-60:r.top<=1&&r.bottom>=innerHeight-2});
  top.classList.toggle('solid',!over);if(over)top.classList.remove('away');else if(Math.abs(y-ly)>4)top.classList.toggle('away',y>ly&&!top.contains(document.activeElement));
  if(!over||!$('#stage'))tint(over&&$('.cfg')&&innerWidth>760?[0,1]:[0,0]);if(Math.abs(y-ly)>4)ly=y},tint=([l,n])=>{top.classList.toggle('ln',!!l);top.classList.toggle('nn',!!n)};
addEventListener('scroll',head,{passive:true});addEventListener('resize',head);top.addEventListener('focusin',()=>top.classList.remove('away'));

/* today, and the next equinox */
const S=T.season(),next=S.next,newYear=year(new Date(+next+864e5)),left=()=>Math.max(0,next-Date.now());
$$('[data-days]').forEach(e=>e.textContent=fa(left()/864e5));$$('[data-year]').forEach(e=>e.textContent=fa(newYear));
const dl=T.daylight(),hm=h=>{const m=Math.round(h*60);return`${fa(m/60)} ساعت و ${fa(m%60)} دقیقه`};
if($('[data-day]')){$('[data-day]').textContent=hm(dl);$('[data-night]').textContent=hm(24-dl);root.style.setProperty('--s',(dl/24).toFixed(4));
  $('[data-today]').textContent=`امروز روی ${dm.format(new Date())} است و ${fa(left()/864e5)} روز دیگر به بالا می‌رسد.`;
  $('[data-moment]').textContent=`${J({weekday:'long'}).format(next)} ${dm.format(next)} ${fa(year(next))}، ساعت ${clock.format(next)} به وقت تهران. در این لحظه روز و شب برابر می‌شوند و عقربهٔ آبی به بالا می‌رسد.`;
  $('[data-moment-h]').textContent=`تحویل ${fa(newYear)}`}

/* can this browser draw it? */
const cv=$('canvas.w3'),gl=(()=>{try{const c=document.createElement('canvas');return!!c.getContext('webgl2')}catch(e){return false}})();
const fonts=()=>Promise.race([Promise.all([300,400,500].map(w=>document.fonts.load(w+' 20px Alexandria','تحویل فروردین'))),new Promise(r=>setTimeout(r,2500))]).catch(()=>{});
const phone=()=>innerWidth<=760;

/* sound: six beats a second, and a bell for the new year */
let A;const audio=()=>{try{A=A||new(window.AudioContext||webkitAudioContext)();A.resume()}catch(e){}return A};
function beat(t,v){const b=A.createBufferSource(),n=beat.n||(beat.n=(()=>{const x=A.createBuffer(1,A.sampleRate*.03,A.sampleRate),d=x.getChannelData(0);for(let i=0;i<d.length;i++)d[i]=(Math.random()*2-1)*Math.exp(-i/(A.sampleRate*.0035));return x})()),f=A.createBiquadFilter(),g=A.createGain();b.buffer=n;f.type='bandpass';f.frequency.value=v?5200:4100;f.Q.value=5;g.gain.value=v?.9:.6;b.connect(f).connect(g).connect(A.destination);b.start(t)}
function bell(t,f,v=.14){[[1,1,3.4],[2.01,.5,2.2],[2.76,.36,1.6],[5.4,.16,.7],[8.9,.07,.4]].forEach(([k,a,d])=>{const o=A.createOscillator(),g=A.createGain();o.frequency.value=f*k;g.gain.setValueAtTime(0,t);g.gain.linearRampToValueAtTime(a*v,t+.006);g.gain.exponentialRampToValueAtTime(.0001,t+d);o.connect(g).connect(A.destination);o.start(t);o.stop(t+d)})}

head();
/* ---------- home: one watch, six looks ---------- */
const stage=$('#stage');
if(stage&&gl){
  root.classList.add('live');
  const ch=$$('.ch'),tags=$('.tags'),tag=$$('.tags span').map((s,i)=>{const l=document.createElement('i');s.append(l);s.classList.toggle('dn',i%2===1);return s});
  let W,mx=0,my=0,sx=0,sy=0,jump=null,hold=null,last=-1;
  const f=S.f*Math.PI*2,tip=[Math.sin(f)*14.6,Math.cos(f)*14.6];
  // x,y: where the looked-at point sits on screen; d: distance; s: share of the screen that is day
  const DESK=[{d:176,s:dl/24},{d:64},{d:80,ty:-8.6,x:.5,rx:-.3,ry:-.42,s:0},{d:262,ex:1,rx:.3,ry:1.02,y:-.2,x:-.02,strap:0,s:1},{d:146,x:-.3,ry:Math.PI-.18,rx:.04,strap:0,s:0},{d:206,ry:Math.PI*2,s:dl/24}];
  const PHONE=[{d:316,y:.33,s:dl/24},{d:92,tx:tip[0],ty:tip[1],y:.34,rx:-.2,ry:-.2,s:1},{d:84,ty:-8.6,y:.36,rx:-.3,ry:-.35,s:0},{d:530,ex:1,rx:-1.02,ry:.22,y:-.16,x:0,strap:0,s:1},{d:290,y:.32,ry:Math.PI-.15,strap:0,s:0},{d:350,y:.38,ry:Math.PI*2,s:dl/24}];
  const BASE={x:0,y:0,tx:0,ty:0,rx:0,ry:0,rz:0,ex:0,strap:1};
  // close-ups on a wide screen: keep the case clear of the text column, which takes the side the year hand points to
  const west=Math.sin(f)<0,c1=$('.c1');
  const fit=()=>{const w=innerWidth,H=innerHeight,m=Math.max(1,1.6*H/w),col=Math.min(27*parseFloat(getComputedStyle(root).fontSize),w*.34)+Math.min(77,Math.max(19,w*.044))+36,a=Math.abs(Math.sin(f)),d=64+(1-a)*34,mm=q=>37*64/q*H/900/m;
    const x=2*Math.min(w*.86,col+(20.5-14.6*a)*mm(d))/w-1;Object.assign(DESK[1],{d,tx:tip[0],ty:tip[1],x:west?x:-x,rx:-.2,ry:-.2,s:west?.44:.56});DESK[2].x=Math.min(.72,2*(col+20.6*mm(80))/w-1);
    const low=H<780;Object.assign(DESK[3],{d:low?300:m>1.5?200:262,x:low?-.16:-.02,y:low?-.28:-.2});DESK.m=m;c1.classList.toggle('dark',west&&!phone());c1.classList.toggle('west',west)};fit();addEventListener('resize',fit);
  const prog=()=>clamp(-stage.getBoundingClientRect().top/(stage.offsetHeight-innerHeight))*(ch.length-1);
  const before=t=>{
    const P=phone()?PHONE:DESK,p=prog(),i=Math.min(ch.length-2,Math.floor(p)),k=smooth(clamp((p-i-.24)/.52)),a={...BASE,...P[i]},b={...BASE,...P[i+1]},o={};
    for(const q in a)o[q]=lerp(a[q],b[q],k);
    if(i===2){o.strap=1-smooth(clamp(k/.35));o.ex=smooth(clamp((k-.25)/.75))}                 // strap leaves first, then the parts spread
    if(i===3)o.ex=1-smooth(clamp(k/.7));if(i===4)o.strap=smooth(clamp((k-.6)/.4));
    if(P===DESK)o.d*=DESK.m;if(i<2||i>3)o.d+=Math.sin(k*Math.PI)*(i===1?60:20);
    sx+=(mx-sx)*.07;sy+=(my-sy)*.07;const w=calm?0:i===3||p>2.6&&p<3.4?.4:1;o.ry+=sx*.13*w;o.rx+=sy*.1*w;
    let s=o.s;if(jump||hold)s=lerp(dl/24,.5,jump?jump.k:1);
    if(jump){const e=clamp((t-jump.t0)/jump.len),q=1-(1-e)**3.2;jump.k=smooth(e);W.time=new Date(jump.from+(next-jump.from)*q);if(e>=1)arrive(t)}
    else if(hold)W.time=new Date(+next+(t-hold));
    W.p=Object.assign(W.p,o);stage.style.setProperty('--s',s.toFixed(4));
    const n=Math.round(p),show=Math.abs(p-n)<.27?n:-1;if(show!==last){last=show;ch.forEach((c,j)=>c.classList.toggle('on',j===show));tags.classList.toggle('on',show===3);if(show!==2)stopTick();if(show!==5&&(hold||jump))home()}
    top.classList.toggle('bare',(west||phone())&&Math.abs(p-1)<.5||Math.abs(p-2)<.5);if(!top.classList.contains('solid'))tint([s<.12||!phone()&&west&&Math.abs(p-1)<.5,s<.88||!phone()&&!west&&Math.abs(p-1)<.5])};
  const V=(x,y,z)=>({x,y,z});
  const frame=()=>{
    if(last===3){const v=!phone(),R={min:14.5,plate:17.6,gears:15,bridge:16.8,dial:17.8},Q=tag.map(s=>{const up=!s.classList.contains('dn'),r=(R[s.dataset.p]||20)*(up?1:-1);return{s,up,q:W.project(W.cam.position.clone().set(v?0:r,v?r:0,0),s.dataset.p)}});
      const hi=Math.min(...Q.filter(o=>o.up).map(o=>o.q[1])),lo=Math.max(...Q.filter(o=>!o.up).map(o=>o.q[1]));let nu=0,nd=0;
      Q.forEach(({s,up,q})=>{const w=s.offsetWidth,H=s.offsetHeight,n=(up?nu++:nd++)%2;let x,y,h;
        if(v){x=q[0]-w/2;y=up?hi-H-14-n*28:lo+14+n*28;h=up?q[1]-y-H:y-q[1]}else{x=up?innerWidth-w-10:10;y=q[1]-H/2;h=Math.max(0,up?x-q[0]-5:q[0]-x-w-5)}
        s.style.setProperty('--h',h+'px');s.style.transform=`translate(${x}px,${y}px)`})}
    if(last===5||last===-1)tickCount()};
  const C=Object.fromEntries($$('[data-c]').map(e=>[e.dataset.c,e]));let shown='';
  const tickCount=()=>{const r=Math.max(0,next-(W&&W.time?W.time:Date.now()))/1000,v=[r/86400,r/3600%24,r/60%60,r%60].map(Math.floor),k=v.join();if(k===shown)return;shown=k;['d','h','m','s'].forEach((n,i)=>C[n].textContent=fa(v[i],n==='d'?0:2))};
  const jb=$('.jump'),mh=$('[data-moment-h]'),mt=$('[data-moment]'),t0=mt.textContent,h0=mh.textContent;
  function arrive(t){jump=null;hold=t;mh.textContent=`سال ${fa(newYear)} مبارک.`;mt.textContent='روز و شب برابرند. خطِ آسمان از وسط ساعت می‌گذرد و عقربهٔ آبی از امشب دور تازه‌ای را شروع می‌کند.';jb.textContent='برگردید به امروز';stage.classList.add('newyear');if(A){const n=A.currentTime+.02;[[0,523.25],[.42,659.25],[.84,783.99],[1.5,1046.5]].forEach(([d,f])=>bell(n+d,f))}}
  function home(){jump=hold=null;W.time=null;mh.textContent=h0;mt.textContent=t0;jb.textContent='بروید به همان لحظه';stage.classList.remove('newyear')}
  jb.onclick=()=>{if(hold||jump)return home();audio();jump={t0:performance.now(),from:Date.now(),len:calm?10:7200,k:0}};
  const tb=$('.tick');let iv=0,nt=0,nb=0;
  function stopTick(){if(!iv)return;clearInterval(iv);iv=0;tb.setAttribute('aria-pressed','false');tb.textContent='صدایش را پخش کنید'}
  tb.onclick=()=>{if(iv)return stopTick();if(!audio())return;nt=A.currentTime+.05;tb.setAttribute('aria-pressed','true');tb.textContent='صدا را قطع کنید';iv=setInterval(()=>{while(nt<A.currentTime+.25){beat(nt,nb++%2);nt+=1/6}},90)};
  document.addEventListener('visibilitychange',()=>document.hidden&&stopTick());
  addEventListener('pointermove',e=>{if(e.pointerType==='mouse'){mx=e.clientX/innerWidth*2-1;my=e.clientY/innerHeight*2-1}},{passive:true});
  fonts().then(()=>setTimeout(()=>{try{W=new T.Watch(cv,{before,frame,ready:()=>root.classList.add('ready')});window.__w=W}catch(e){root.classList.remove('live');console.warn(e)}},30));
}

/* ---------- configurator ---------- */
const cfg=$('.cfg');
if(cfg){
  const F=$('.cfg-f'),q=new URLSearchParams(location.search).get('dial'),pic=$('.cfg-pic'),post=$('.poster',cfg);
  if(q&&$(`input[name=dial][value="${CSS.escape(q)}"]`)){$(`input[name=dial][value="${CSS.escape(q)}"]`).checked=true;const s={moon:'grey',turquoise:'turquoise'}[q];if(s)$(`input[name=strap][value=${s}]`).checked=true}
  const v=n=>F.elements[n].value;let W,rx=0,ry=0,tx=-.12,ty=.32,vy=0,drag=null,ex=0,st=1,shown=0,an=0,dd=0;
  const price=()=>{const to=(2850+(v('metal')==='rose'?640:0)+(v('dial')==='turquoise'?90:0))*1e6,from=shown||to,t0=performance.now();cancelAnimationFrame(an);const f=t=>{const k=calm||!shown?1:clamp((t-t0)/420);$('#price').textContent=big((from+(to-from)*smooth(k))/1e6)+'٬۰۰۰٬۰۰۰';if(k<1)an=requestAnimationFrame(f);else shown=to};f(t0)};
  const put=()=>{post.src=`img/w-${v('dial')}.webp`;const a=$('.arm img');if(a)a.src=post.src;W&&W.set({dial:v('dial'),strap:v('strap'),metal:v('metal')});price()};
  F.addEventListener('change',e=>{if(e.target.name==='view'){const k=e.target.value;if(k==='front'){tx=-.12;ty=.32}else if(k==='back'){tx=.06;ty=Math.PI-.2}else{tx=.32;ty=1}vy=0}else put()});put();
  if(gl){root.classList.add('live');
    const before=()=>{const k=v('view'),P=innerWidth<=760;if(!drag){ty+=vy;vy*=.94}const e=calm?1:.09;rx+=(tx-rx)*e;ry+=(ty-ry)*e;ex+=((k==='open'?1:0)-ex)*(calm?1:.06);const back=Math.cos(ry)<.25||k!=='front';st+=((back?0:1)-st)*(calm?1:.12);const A=pic.clientWidth/pic.clientHeight,D=P?205:172*Math.max(1,.89/A);dd+=((k==='open'?(P?520:340*Math.max(1,1.14/A)):D)-dd)*(dd?(calm?1:.07):1);Object.assign(W.p,{x:0,y:P?-.03:-.02,rx,ry,rz:0,tx:0,ty:0,d:dd,ex,strap:st})};
    pic.addEventListener('pointerdown',e=>{drag=[e.clientX,e.clientY,tx,ty];vy=0;pic.setPointerCapture(e.pointerId)});
    pic.addEventListener('pointermove',e=>{if(!drag)return;const n=drag[3]+(e.clientX-drag[0])*.0085;vy=(n-ty)*.5;ty=n;if(e.pointerType==='mouse')tx=clamp(drag[2]+(e.clientY-drag[1])*.006,-1.1,1.1)});
    ['pointerup','pointercancel'].forEach(k=>pic.addEventListener(k,()=>{drag=null}));
    fonts().then(()=>setTimeout(()=>{try{W=new T.Watch(cv,{before,dial:v('dial'),strap:v('strap'),ready:()=>root.classList.add('ready')});W.set({metal:v('metal')});window.__w=W}catch(e){root.classList.remove('live')}},30));
  }
  /* true size */
  const sp=$('.size-p'),mm=$('#mm'),wr=$('#wrist'),out=$('.verdict');
  const size=()=>{sp.style.setProperty('--mm',mm.value+'px');const c=+wr.value,w=c*10/Math.PI*1.13;sp.style.setProperty('--wrist',w.toFixed(1));$('#wr').textContent=c.toLocaleString('fa-IR');const lug=48,r=lug/w;out.textContent=r>1?'شاخک‌ها از مچ بیرون می‌زنند. برای این مچ، ۴۱ میلی‌متر بزرگ است و ما هم همین را می‌گوییم.':r>.9?'لبهٔ مچ را پر می‌کند. اگر ساعت بزرگ دوست دارید، خوب می‌نشیند.':'خوب می‌نشیند و زیر سرآستین هم می‌رود.'};
  try{const s=localStorage.getItem('mm');if(s)mm.value=s}catch(e){}mm.oninput=()=>{size();try{localStorage.setItem('mm',mm.value)}catch(e){}};wr.oninput=size;size();
}

/* ---------- a year at the bench ---------- */
const yr=$('#year');
if(yr){
  const L=[31,31,31,31,31,31,30,30,30,30,30,29.24],spin=$('.yr .spin'),li=$$('.year-t li'),im=$$('.disc-in img'),nm=$$('.yr text');let last=-1,cum=[0];L.forEach(l=>cum.push(cum[cum.length-1]+l));
  const draw=()=>{const p=clamp(-yr.getBoundingClientRect().top/(yr.offsetHeight-innerHeight))*11.99,i=Math.floor(p),f=p-i,c=k=>(cum[k]+L[k]/2)/365.24*360,a=i<11?lerp(c(i),c(i+1),smooth(clamp((f-.55)/.45))):c(11);
    spin.setAttribute('transform',`rotate(${(90-a).toFixed(2)})`);const n=i<11&&f>.78?i+1:i;if(n!==last){last=n;li.forEach((l,j)=>l.classList.toggle('on',j===n));nm.forEach((t,j)=>t.classList.toggle('on',j===n));im.forEach(g=>g.classList.toggle('on',g.dataset.n===li[n].dataset.n))}};
  let q=0;const ask=()=>{if(!q)q=requestAnimationFrame(()=>{q=0;draw()})};addEventListener('scroll',ask,{passive:true});addEventListener('resize',ask);draw();

  /* the engraved moment: a Jalali date to a real instant, then to a place on the year ring */
  const jd=$('#jd'),jm=$('#jm'),jy=$('#jy'),tm=$('#tm'),wd=$('#wd'),pf=new Intl.DateTimeFormat('en-US-u-ca-persian',{timeZone:'UTC',year:'numeric',month:'numeric',day:'numeric'}),parts=d=>Object.fromEntries(pf.formatToParts(d).map(p=>[p.type,+p.value]));
  const greg=(y,m,d)=>{let t=Date.UTC(y+621,2,21)+((m<=7?(m-1)*31:186+(m-7)*30)+d-1)*864e5;for(let i=-3;i<=3;i++){const x=new Date(t+i*864e5),p=parts(x);if(p.year===y&&p.month===m&&p.day===d)return x}return null};
  let turn=0;
  const eng=()=>{const y=+jy.value,m=+jm.value;let mxd=m<7?31:m<12?30:greg(y,12,30)?30:29;[...jd.options].forEach((o,i)=>o.hidden=o.disabled=i>=mxd);if(+jd.value>mxd)jd.value=mxd;
    const d=+jd.value,g=greg(y,m,d),[H,M]=(tm.value||'00:00').split(':').map(Number),at=new Date(+g+(H*60+M-210)*6e4),s=T.season(at),deg=s.f*360;let dlt=((deg-turn)%360+540)%360-180;turn+=dlt;$('#eh').style.rotate=turn+'deg';
    $('#et1').textContent=`${fa(d)} ${jm.selectedOptions[0].textContent} ${fa(y)}`;$('#et2').textContent=`ساعت ${fa(H,2)}:${fa(M,2)}`;$('#et3').textContent=wd.value;$('.engr-t').classList.toggle('up',Math.cos(deg*Math.PI/180)<0);
    const n=(at-s.prev)/864e5;$('#ecap').textContent=m===1&&d===1&&deg>350?'چند ساعت پیش از تحویلِ همان سال. عقربه هنوز به بالا نرسیده بود.':n<1?'همان شبانه‌روزِ تحویل. عقربه تازه راه افتاده بود.':`${fa(n)} روز از تحویلِ آن سال گذشته بود. عقربه را همین‌جا می‌کشیم.`};
  [jd,jm,jy,tm].forEach(e=>e.addEventListener('change',eng));wd.addEventListener('input',eng);eng();
  const form=$('.order form'),ne=$('#name'),pe=$('#phone'),lat=s=>s.replace(/[۰-۹]/g,d=>'۰۱۲۳۴۵۶۷۸۹'.indexOf(d)).replace(/[٠-٩]/g,d=>'٠١٢٣٤٥٦٧٨٩'.indexOf(d)).replace(/[\s-]/g,'').replace(/^(\+98|0098)/,'0');
  const chk=(el,bad,msg)=>{el.setAttribute('aria-invalid',bad);$('#e-'+el.id).textContent=bad?msg:'';return!bad},vn=()=>chk(ne,ne.value.trim().length<2,'نامتان را بنویسید تا بدانیم با چه کسی حرف می‌زنیم.'),vp=()=>chk(pe,!/^09\d{9}$/.test(lat(pe.value)),'شماره باید ۱۱ رقم باشد و با ۰۹ شروع شود.');
  ne.onblur=()=>ne.value&&vn();pe.onblur=()=>pe.value&&vp();
  form.onsubmit=e=>{e.preventDefault();const a=vn(),b=vp();if(!a||!b){(a?pe:ne).focus();return}$('.sent-t').textContent=`${ne.value.trim()}، شماره‌ای که نوشتید را تا سه روز دیگر می‌گیریم. لحظهٔ شما، ${$('#et1').textContent}، ${$('#et2').textContent}، پیش ما یادداشت شد.`;form.hidden=true;const s=$('.sent');s.hidden=false;s.focus({preventScroll:true});$('#order').scrollIntoView({block:'start'})};
  $('.again').onclick=()=>{form.hidden=false;$('.sent').hidden=true;ne.focus()};
}
})();
