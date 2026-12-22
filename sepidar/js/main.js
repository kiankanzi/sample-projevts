(()=>{
const $=(s,r=document)=>r.querySelector(s),$$=(s,r=document)=>[...r.querySelectorAll(s)];
const calm=matchMedia('(prefers-reduced-motion:reduce)').matches;
const fa=n=>Number(n).toLocaleString('fa-IR'),toman=k=>fa(Math.round(k)*1000),clamp=(x,a=0,b=1)=>Math.min(b,Math.max(a,x));
const q=new URLSearchParams(location.search);

/* menu */
const burger=$('.burger'),nav=$('#nav');
const menu=o=>{nav.classList.toggle('open',o);burger.setAttribute('aria-expanded',o);burger.textContent=o?'بستن':'فهرست';document.body.style.overflow=o?'hidden':''};
burger.onclick=()=>menu(!nav.classList.contains('open'));
nav.onclick=e=>e.target.closest('a')&&menu(false);
addEventListener('keydown',e=>{if(e.key==='Escape'&&nav.classList.contains('open')){menu(false);burger.focus()}});

/* one job per frame, only while scrolling */
const jobs=[];let asked=0;
const run=()=>{asked=0;for(const j of jobs)j()};
const ask=()=>{if(!asked)asked=requestAnimationFrame(run)};
addEventListener('scroll',ask,{passive:true});addEventListener('resize',ask);
const through=el=>{const r=el.getBoundingClientRect(),t=parseFloat(getComputedStyle(document.documentElement).fontSize)*4.2;return clamp((t-r.top)/(r.height-innerHeight+t))};

/* a mouth: hover pushes a tooth outwards, arrow keys walk along the jaw, a near miss still counts */
function Mouth(el,onpick){
  const T=$$('button.tooth',el);if(!T.length)return;
  const box=t=>{const s=getComputedStyle(t),p=el.getBoundingClientRect();return[(parseFloat(s.left)+parseFloat(s.width)/2)/el.offsetWidth,(parseFloat(s.top)+parseFloat(s.height)/2)/el.offsetHeight]};
  let P=[];const lay=()=>{P=T.map(box);T.forEach((t,i)=>{const dx=P[i][0]-.5,dy=(P[i][1]-.5)*el.offsetHeight/el.offsetWidth,l=Math.hypot(dx,dy)||1;t.style.setProperty('--dx',(dx/l*11).toFixed(1));t.style.setProperty('--dy',(dy/l*11).toFixed(1))})};
  lay();addEventListener('resize',lay);addEventListener('load',lay);
  T[7].tabIndex=0;
  const pick=t=>{T.forEach(o=>{o.setAttribute('aria-pressed',o===t);o.tabIndex=o===t?0:-1});if(!t)T[7].tabIndex=0;el.classList.toggle('picked',!!t);onpick(t)};
  el.addEventListener('click',e=>{
    if(e.target.closest('.say,.tongue'))return;
    let t=e.target.closest('.tooth');
    if(!t){const r=el.getBoundingClientRect(),x=(e.clientX-r.left)/r.width,y=(e.clientY-r.top)/r.height;let b=1e9;P.forEach((p,i)=>{const d=Math.hypot((p[0]-x)*r.width,(p[1]-y)*r.height);if(d<b){b=d;t=T[i]}});if(b>44)return}
    pick(t.getAttribute('aria-pressed')==='true'?null:t)});
  el.addEventListener('keydown',e=>{const i=T.indexOf(e.target);if(i<0)return;const j={ArrowRight:i%16<15?i+1:i,ArrowLeft:i%16?i-1:i,ArrowUp:i>15?i-16:i,ArrowDown:i<16?i+16:i}[e.key];if(j===undefined)return;e.preventDefault();T[i].tabIndex=-1;T[j].tabIndex=0;T[j].focus()});
  return{pick,by:k=>T.find(t=>t.dataset.k===k)};
}

/* what a feeling in a tooth most often means */
const S={cold:'با سرما تیر می‌کشد',bite:'موقع گاز زدن درد دارد',night:'شب‌ها بی‌دلیل درد می‌گیرد',gum:'لثه‌اش خون می‌آید',chip:'لب‌پر شده یا شکسته',gone:'این دندان را ندارم',hue:'رنگش را دوست ندارم',bent:'کج یا نصفه درآمده',none:'اصلاً درنیامده'};
const asks=n=>n===8?['cold','night','gum','bent','none']:n<4?['cold','night','gum','chip','hue','gone']:['cold','bite','night','gum','chip','gone'];
function guess(n,s){
  const back=n>5,pre=n>3&&n<6;
  return{
    cold:['پوسیدگیِ کم‌عمق','اگر تیر کشیدن تا چند ثانیه بعد از آب سرد تمام می‌شود، عصب سالم است و یک ترمیم کافی است.','ترمیم هم‌رنگ','۴۰ دقیقه، یک جلسه',2600,'fill'],
    bite:['پرکردگیِ بلند یا یک ترک ریز','بیشترِ وقت‌ها با چند دقیقه تراش خوب می‌شود. اگر ترک باشد، عکس نشانش می‌دهد.','چکاپ و تنظیم گاز','۳۰ دقیقه، یک جلسه',650,'pain'],
    night:n===8?['فشارِ عقل یا عفونت دور آن','دردی که تا گوش می‌رود و دهان را سخت باز می‌کند، معمولاً کارِ عقل است.','جراحی عقل','۴۵ دقیقه، یک جلسه',7500,'pain']:['التهاب عصب','دردی که بی‌دلیل می‌آید و با مسکن نمی‌رود یعنی پوسیدگی به عصب رسیده. زودتر بیایید.','عصب‌کشی',back?'۹۰ دقیقه، دو جلسه':pre?'۷۵ دقیقه، یک جلسه':'۶۰ دقیقه، یک جلسه',back?8900:pre?6200:4800,'root'],
    gum:['جرم زیر لثه','لثهٔ سالم با مسواک خون نمی‌آید. جرم را برمی‌داریم و لثه در دو هفته آرام می‌شود.','جرم‌گیری همهٔ دندان‌ها','۴۵ دقیقه، یک جلسه',1900,'scale'],
    chip:n<4?['لب‌پریدگیِ مینا','اگر تیز است ولی درد ندارد، عجله‌ای نیست. تکهٔ شکسته را نگه دارید و بیاورید.','بازسازی با کامپوزیت','۵۰ دقیقه، یک جلسه',3400,'fill']:['شکستگیِ دیواره','دندانِ آسیا زیر فشارِ جویدن بیشتر می‌شکند. روکش دورش را می‌گیرد.','روکش زیرکونیا','۶۰ دقیقه، دو جلسه',9800,'fill'],
    gone:['جای خالی','دندان‌های کناری آرام‌آرام توی جای خالی کج می‌شوند. هر چه زودتر پر شود ساده‌تر است.','ایمپلنت با روکش','سه جلسه در چهار ماه',47000,'implant'],
    hue:['رنگ طبیعیِ مینا','چای و قهوه رنگ می‌گذارند و سن هم زردترش می‌کند. تا چهار پله روشن‌تر می‌شود.','سفید کردن همهٔ دندان‌ها','۶۰ دقیقه، یک جلسه',6500,'look'],
    bent:['عقلِ نیمه‌نهفته','اگر تمیز می‌ماند و درد ندارد، دست نمی‌زنیم. اگر زیرش غذا گیر می‌کند، باید برداشته شود.','جراحی عقل','۴۵ دقیقه، یک جلسه',7500,'pain'],
    none:['هیچ مشکلی نیست','خیلی‌ها چهار عقلِ کامل ندارند. اگر درد ندارید، کاری لازم نیست.','هیچ','صفر دقیقه',0,'checkup']}[s]}
const big=$('.mouth.big');
if(big){
  const s0=$('.s0'),s1=$('.s1'),s2=$('.s2'),tg=$('.tongue'),ts=$('span',tg),phone=matchMedia('(max-width:760px)');
  big.addEventListener('animationend',()=>big.classList.add('ready'));
  const dock=()=>(phone.matches?document.body:$('.say')).append(s1,s2);dock();phone.addEventListener('change',dock);   // on phones the answer is a sheet over the page
  const show=k=>{[s0,s1,s2].forEach((s,i)=>s.hidden=i!==k);ts.textContent=k===2?'نوبت برای همین دندان':k===1?'نمی‌دانم، ببینیدش':'جایی درد ندارد، چکاپ می‌خواهم'};
  let cur=null;
  const m=Mouth(big,t=>{cur=t;big.classList.remove('chomp');
    if(!t){show(0);tg.href='appointment.html';return}
    const n=+t.dataset.k.slice(-1);$('.nm').textContent=t.dataset.n;
    const C=$('.chips');C.replaceChildren(...asks(n).map(s=>{const b=document.createElement('button');b.type='button';b.textContent=S[s];b.onclick=()=>result(n,s);return b}));
    if(phone.matches)C.append(again.cloneNode(true)),C.lastChild.onclick=()=>{m.pick(null)};
    tg.href='appointment.html?r=checkup&t='+t.dataset.k;show(1)});
  const again=$('.again');again.onclick=()=>{const c=cur;m.pick(null);c&&c.focus({preventScroll:true})};
  function result(n,s){const[l,w,t,time,p,r]=guess(n,s);
    $('.nm2').textContent=cur.dataset.n+'، '+S[s];$('.lk').textContent=l;$('.why').textContent=w;$('.f-t').textContent=t;$('.f-m').textContent=time;$('.f-p').textContent=p?toman(p)+' تومان':'رایگان';
    tg.href=`appointment.html?r=${r}&t=${cur.dataset.k}`;show(2);
    if(phone.matches){let a=$('.go2',s2);if(!a){a=document.createElement('a');a.className='btn go2';a.style.cssText='background:var(--coral);color:var(--ink);margin-top:.9rem;display:block';a.textContent='نوبت برای همین دندان';s2.append(a)}a.href=tg.href}
    if(!calm){void big.offsetWidth;big.classList.add('chomp')}}
  addEventListener('keydown',e=>{if(e.key==='Escape'&&cur)again.onclick()});
}

/* the price of waiting */
const wait=$('.wait');
if(wait){
  const im=$$('.wait-pic img'),st=$$('.wait-steps article'),out=$('#cost'),r=$('#time'),pr=[0,1600,2600,18700,47000],nm=$$('.ticks span').map(s=>s.textContent);let last=-1,mine=false;
  const draw=v=>{
    const i=Math.min(3,Math.floor(v)),f=v-i,g=clamp((f-.3)/.4);
    im.forEach((m,k)=>m.style.opacity=k===i?1:k===i+1?g:0);
    const c=pr[i]+(pr[i+1]-pr[i])*g*g*(3-2*g);out.textContent=c<1?'صفر':toman(c);wait.style.setProperty('--w',(clamp((v-.8)/3.2)*.92).toFixed(3));
    const k=Math.round(v);if(k!==last){last=k;st.forEach((s,j)=>s.classList.toggle('on',j===k));r.setAttribute('aria-valuetext',nm[k])}};
  jobs.push(()=>{const v=clamp(through(wait)*1.12-.05)*4;if(!mine)r.value=v;draw(v)});
  const go=v=>{const h=wait.offsetHeight-innerHeight,t=($('.top').offsetHeight);scrollTo({top:wait.offsetTop-t+(v/4+.05)/1.12*(h+t),behavior:'instant'})};
  r.addEventListener('input',()=>{mine=true;go(+r.value)});r.addEventListener('change',()=>mine=false);
  r.addEventListener('keydown',e=>{const d={ArrowLeft:1,ArrowUp:1,ArrowRight:-1,ArrowDown:-1}[e.key];if(d){e.preventDefault();go(clamp(Math.round(+r.value)+d,0,4))}});
}

/* the drill: real sound, drawn as it plays, gone the moment you let go */
const hand=$('.hand');
if(hand){
  const c=$('.buzz'),g=c.getContext('2d'),sec=$('.fear');let A,gain,an,buf,on=false,level=0,raf=0,ph=0;
  const size=()=>{const d=Math.min(2,devicePixelRatio);c.width=sec.offsetWidth*d;c.height=sec.offsetHeight*d;draw()};
  function draw(){const w=c.width,h=c.height,y=h*.9;g.clearRect(0,0,w,h);g.beginPath();g.lineWidth=h/75;g.lineJoin='round';g.strokeStyle='#43122f';
    if(an&&level>.01)an.getFloatTimeDomainData(buf);
    for(let i=0;i<=240;i++){const x=i/240,e=Math.sin(Math.PI*x)**.6,s=level>.01?((buf?buf[i*4]*2.6:0)+.5*Math.sin(i*1.9+ph)*Math.sin(i*.37-ph*.4))*level:0;g.lineTo(x*w,y-s*e*h*.13)}g.stroke()}
  const loop=()=>{level+=((on?1:0)-level)*(on?.3:.42);ph+=1.7;draw();raf=on||level>.012?requestAnimationFrame(loop):(level=0,draw(),0)};
  function start(){if(on)return;
    if(!A){try{A=new(window.AudioContext||webkitAudioContext)()}catch(e){}
      if(A){gain=A.createGain();gain.gain.value=0;an=A.createAnalyser();an.fftSize=1024;buf=new Float32Array(1024);
        const bp=A.createBiquadFilter();bp.type='bandpass';bp.frequency.value=3100;bp.Q.value=.7;
        [[742,.5,'sawtooth'],[1489,.35,'sawtooth'],[5920,.12,'square']].forEach(([f,v,t])=>{const o=A.createOscillator(),k=A.createGain(),l=A.createOscillator(),lg=A.createGain();o.type=t;o.frequency.value=f;k.gain.value=v;l.frequency.value=13;lg.gain.value=f*.006;l.connect(lg).connect(o.frequency);o.connect(k).connect(bp);o.start();l.start()});
        const nb=A.createBuffer(1,A.sampleRate,A.sampleRate),d=nb.getChannelData(0);for(let i=0;i<d.length;i++)d[i]=Math.random()*2-1;const ns=A.createBufferSource(),nf=A.createBiquadFilter(),ng=A.createGain();ns.buffer=nb;ns.loop=true;nf.type='highpass';nf.frequency.value=5200;ng.gain.value=.16;ns.connect(nf).connect(ng).connect(bp);ns.start();
        bp.connect(gain).connect(an).connect(A.destination)}}
    A&&A.resume();on=true;hand.setAttribute('aria-pressed','true');$('.hand-t').textContent='رها کنید';
    if(A){gain.gain.cancelScheduledValues(A.currentTime);gain.gain.setTargetAtTime(.13,A.currentTime,.06)}if(!raf)raf=requestAnimationFrame(loop)}
  function stop(){if(!on)return;on=false;hand.setAttribute('aria-pressed','false');$('.hand-t').textContent='ایستاد';clearTimeout(stop.t);stop.t=setTimeout(()=>{if(!on)$('.hand-t').textContent='نگه دارید'},1600);if(A){gain.gain.cancelScheduledValues(A.currentTime);gain.gain.setTargetAtTime(0,A.currentTime,.02)}}
  hand.addEventListener('pointerdown',e=>{e.preventDefault();hand.setPointerCapture(e.pointerId);start()});
  ['pointerup','pointercancel','lostpointercapture','blur'].forEach(k=>hand.addEventListener(k,stop));
  hand.addEventListener('keydown',e=>{if(e.key===' '||e.key==='Enter'){e.preventDefault();start()}});hand.addEventListener('keyup',stop);hand.addEventListener('contextmenu',e=>e.preventDefault());
  document.addEventListener('visibilitychange',stop);addEventListener('resize',size);size();
}

/* the brush crosses once, on scroll */
const sweep=$('.sweep');
if(sweep)jobs.push(()=>{if(calm){sweep.style.setProperty('--b','0%');$('.brush').hidden=true;return}const r=sweep.getBoundingClientRect(),p=clamp((innerHeight*.92-r.top)/(innerHeight*.85));sweep.style.setProperty('--b',(104-p*114).toFixed(2)+'%')});

/* open now? */
const op=$('[data-open]');
if(op){const p=Object.fromEntries(new Intl.DateTimeFormat('en-US',{timeZone:'Asia/Tehran',weekday:'short',hour:'numeric',minute:'numeric',hourCycle:'h23'}).formatToParts(new Date()).map(x=>[x.type,x.value])),h=+p.hour+p.minute/60,d=p.weekday,end=d==='Fri'?0:d==='Thu'?14:20;
  op.textContent=h>=9&&h<end?`الان بازیم، تا ساعت ${fa(end)}.`:h<9&&end?'امروز از ساعت ۹ باز می‌شویم.':d==='Thu'||d==='Fri'?'الان بسته‌ایم. شنبه ساعت ۹ باز می‌شویم.':'الان بسته‌ایم. فردا ساعت ۹ باز می‌شویم.';op.classList.toggle('shut',!(h>=9&&h<end))}

/* bill */
const list=$('.list');
if(list){
  const R=$$('tr[data-id]',list).map(tr=>({tr,id:tr.dataset.id,p:+tr.dataset.p,multi:tr.dataset.multi==='1',name:$('strong',tr).textContent,n:0}));
  const ul=$('.bill-list'),sum=$('#sum'),mo=$('.months'),per=$('.per'),cta=$('.bill .btn');let shown=0,an=0;
  const count=to=>{cancelAnimationFrame(an);const from=shown,t0=performance.now();const f=t=>{const k=calm?1:clamp((t-t0)/380);shown=from+(to-from)*(1-(1-k)**3);sum.textContent=toman(shown);if(k<1)an=requestAnimationFrame(f)};f(t0)};
  const draw=()=>{const L=R.filter(r=>r.n),s=L.reduce((a,r)=>a+r.n*r.p,0);
    R.forEach(r=>{r.tr.classList.toggle('in',r.n>0);$('.add',r.tr).hidden=r.n>0;$('.step',r.tr).hidden=!r.n;$('.step b',r.tr).textContent=fa(r.n);$('.plus',r.tr).disabled=!r.multi;$('.plus',r.tr).style.visibility=r.multi?'':'hidden'});
    ul.replaceChildren(...L.map(r=>{const li=document.createElement('li'),b=document.createElement('b');li.append(r.name+(r.n>1?`، ${fa(r.n)} دندان`:''));b.textContent=toman(r.n*r.p);li.append(b);return li}));
    $('.bill-empty').hidden=L.length>0;$('.bill-sum').hidden=mo.hidden=!L.length;cta.textContent=L.length?'با همین برگه نوبت بگیرید':'نوبت چکاپ بگیرید';
    const m=+$('input[name=mo]:checked').value;per.textContent=m>1?`ماهی ${toman(Math.ceil(s/m))} تومان`:'';count(s);
    const first=L[0]&&{checkup:'checkup',scaling:'scale',fluoride:'kid',filling:'fill',chip:'fill',crown:'fill',implant:'implant',white:'look',veneer:'look',extract:'pain',wisdom:'pain'}[L[0].id];cta.href='appointment.html'+(L.length?'?r='+(first||'root'):'')};
  list.addEventListener('click',e=>{const b=e.target.closest('button'),tr=e.target.closest('tr[data-id]');if(!b||!tr)return;const r=R.find(r=>r.tr===tr);if(b.classList.contains('less'))r.n--;else if(b.classList.contains('plus'))r.n=Math.min(32,r.n+1);else r.n=1;draw();const f=r.n?(r.multi?$('.plus',tr):$('.less',tr)):$('.add',tr);f.focus({preventScroll:true})});
  mo.addEventListener('change',draw);draw();
}

/* the implant closes up along its own axis */
const imp=$('.implant');
if(imp){const a=$('.ia'),b=$('.ib'),c=$('.ic'),gum=$('.imp-gum'),L=$$('.imp-txt li');const e=x=>x*x*(3-2*x);
  jobs.push(()=>{const p=through(imp),s=innerHeight*.01,x1=e(clamp((p-.02)/.24)),x2=e(clamp((p-.55)/.18)),x3=e(clamp((p-.72)/.2));
    gum.style.translate=`0 ${(1-e(clamp(p/.12)))*100}%`;
    const h=a.offsetHeight/100,ux=.235,uy=-.97,mv=(el,d,o)=>{el.style.transform=`translate(${(-ux*d*h).toFixed(1)}px,${(-uy*d*h).toFixed(1)}px)`;el.style.opacity=o};
    mv(a,-26*(1-x1)+4,1);mv(b,-30*(1-x2)+11.2,clamp((p-.5)/.08));mv(c,-34*(1-x3)+30.6,clamp((p-.66)/.08));
    const k=p<.3?0:p<.55?1:2;L.forEach((l,i)=>l.classList.toggle('on',i===k))})}

/* shade guide */
const pic=$('.shade-pic');
if(pic){const F=['brightness(.8) sepia(.85) saturate(1.45) hue-rotate(-7deg)','brightness(.84) sepia(.72) saturate(1.35) hue-rotate(-7deg)','brightness(.88) sepia(.58) saturate(1.28) hue-rotate(-6deg)','brightness(.91) sepia(.44) saturate(1.2) hue-rotate(-6deg)','brightness(.94) sepia(.3) saturate(1.1) hue-rotate(-5deg)','brightness(.97) sepia(.17)','brightness(1.02) sepia(.05)','brightness(1.08) saturate(.4)'],N=$$('.sh span').map(s=>s.textContent);
  const set=()=>{const i=+$('input[name=sh]:checked').value,j=Math.min(7,i+4);$('.now').style.setProperty('--f',F[i]);$('.then').style.setProperty('--f',F[j]);const d=j-i;$('.shade-out').textContent=d?`از ${N[i]} به ${N[j]}، یعنی ${fa(d)} پله. یک ساعت در مطب و ۶٬۵۰۰٬۰۰۰ تومان.`:'روشن‌تر از این رنگی نیست. پولتان را نگه دارید.'};
  $('.shade fieldset').addEventListener('change',set);set();const sp=$('.split');sp.oninput=()=>pic.style.setProperty('--cut',sp.value+'%')}

/* appointment */
const form=$('.appt');
if(form){
  const DAY=864e5,wd=new Intl.DateTimeFormat('fa-IR',{weekday:'long',timeZone:'Asia/Tehran'}),dn=new Intl.DateTimeFormat('fa-IR-u-ca-persian',{day:'numeric',timeZone:'Asia/Tehran'}),mn=new Intl.DateTimeFormat('fa-IR-u-ca-persian',{month:'long',timeZone:'Asia/Tehran'}),ew=new Intl.DateTimeFormat('en-US',{weekday:'short',timeZone:'Asia/Tehran'}),iso=new Intl.DateTimeFormat('en-CA',{timeZone:'Asia/Tehran'});
  const now=new Date(),hourNow=+new Intl.DateTimeFormat('en-US',{timeZone:'Asia/Tehran',hour:'numeric',hourCycle:'h23'}).format(now);
  const days=$('.days'),hours=$('.hours'),st={day:null,h:null,tooth:''};
  const docFor=(r,d)=>r==='kid'?'دکتر سام آرین':r==='implant'?'دکتر بهمن ایزدی':r==='root'||r==='pain'?'دکتر نگار شریعت':r==='look'||r==='fill'?'دکتر لیلا فرهمند':['Sun','Tue'].includes(d)?'دکتر بهمن ایزدی':'دکتر لیلا فرهمند';
  const seeded=(s)=>{let h=2166136261;for(const c of s)h=Math.imul(h^c.charCodeAt(0),16777619);return(h>>>0)/4294967296};
  const D=[...Array(14)].map((_,i)=>{const d=new Date(now.getTime()+i*DAY);return{d,w:ew.format(d),iso:iso.format(d),t:`${wd.format(d)} ${dn.format(d)} ${mn.format(d)}`}});
  D.forEach((o,i)=>{const l=document.createElement('label'),off=o.w==='Fri'||(i===0&&hourNow>=(o.w==='Thu'?13:19));l.className=off?'off':'';l.innerHTML=`<input type="radio" name="d" value="${i}" ${off?'disabled':''}><span class="d"><small>${i===0?'امروز':i===1?'فردا':wd.format(o.d)}</small><b>${dn.format(o.d)}</b><small>${off&&o.w==='Fri'?'بسته':mn.format(o.d)}</small></span>`;days.append(l)});
  const reason=()=>$('input[name=r]:checked'),fear=form.elements.fear;
  const card=()=>{const r=reason();$('.c-r').textContent=r.nextElementSibling.textContent;$('.c-day').textContent=st.day?st.day.t:'انتخاب نشده';$('.c-h').textContent=st.h?`${st.h.t}، حدود ${fa(+r.dataset.m+(fear.checked?10:0))} دقیقه`:'انتخاب نشده';$('.c-d').textContent=docFor(r.value,st.day?st.day.w:'')};
  const slots=()=>{const o=st.day;const max=o.w==='Thu'?13:19,keep=st.h&&st.h.v;st.h=null;hours.replaceChildren();
    for(let h=9;h<=max;h++)for(const m of[0,30]){if(h===13&&o.w!=='Thu')continue;const v=h+m/60;if(o===D[0]&&v<hourNow+1)continue;const busy=seeded(o.iso+v)<.42,l=document.createElement('label'),t=fa(h)+(m?':۳۰':':۰۰');l.className=busy?'off':'';l.innerHTML=`<input type="radio" name="h" value="${v}" ${busy?'disabled':''}><span>${t}</span>`;const i=$('input',l);i.onchange=()=>{st.h={v,t,h,m};card()};if(!busy&&(keep===v||(!keep&&!st.h))){i.checked=true;st.h={v,t,h,m}}hours.append(l)}
    if(!st.h){const f=$('input:not(:disabled)',hours);if(f){f.checked=true;f.onchange()}}card()};
  days.addEventListener('change',e=>{st.day=D[+e.target.value];slots()});form.addEventListener('change',card);
  if(q.get('r')&&$(`input[name=r][value="${CSS.escape(q.get('r'))}"]`))$(`input[name=r][value="${CSS.escape(q.get('r'))}"]`).checked=true;
  if(q.get('fear'))fear.checked=true;
  const m=Mouth($('.mini'),t=>{st.tooth=t?t.dataset.n:'';$('.card-t').textContent=t?t.dataset.n:'اگر دندان خاصی است، نشانش دهید.'});
  if(q.get('t')){const t=m.by(q.get('t'));t&&m.pick(t)}
  const f0=$('input:not(:disabled)',days);f0.checked=true;st.day=D[+f0.value];slots();
  const ne=form.elements.name,pe=form.elements.phone,lat=s=>s.replace(/[۰-۹]/g,d=>'۰۱۲۳۴۵۶۷۸۹'.indexOf(d)).replace(/[٠-٩]/g,d=>'٠١٢٣٤٥٦٧٨٩'.indexOf(d)).replace(/[\s-]/g,'').replace(/^(\+98|0098)/,'0');
  const chk=(el,bad,msg)=>{el.setAttribute('aria-invalid',bad);$('#e-'+el.id).textContent=bad?msg:'';return!bad};
  const vn=()=>chk(ne,ne.value.trim().length<3,'نام و نام خانوادگی را بنویسید تا نوبت به اسم شما ثبت شود.'),vp=()=>chk(pe,!/^09\d{9}$/.test(lat(pe.value)),'شماره باید ۱۱ رقم باشد و با ۰۹ شروع شود. یادآوری به همین شماره می‌رود.');
  ne.onblur=()=>ne.value&&vn();pe.onblur=()=>pe.value&&vp();
  form.onsubmit=e=>{e.preventDefault();const a=vn(),b=vp();if(!a||!b){(a?pe:ne).focus();return}
    const r=reason(),d=$('.done'),dur=+r.dataset.m+(fear.checked?10:0);
    $('.done-t').textContent=`${ne.value.trim()}، نوبت شما ${st.day.t} ساعت ${st.h.t} با ${docFor(r.value,st.day.w)} ثبت شد. دلیل: ${r.nextElementSibling.textContent}${st.tooth?'، '+st.tooth:''}.${fear.checked?' ده دقیقهٔ اول فقط حرف می‌زنیم.':''}`;
    const s=new Date(`${st.day.iso}T${String(st.h.h).padStart(2,'0')}:${st.h.m?'30':'00'}:00+03:30`),z=x=>x.toISOString().replace(/[-:]|\.\d+/g,'');
    $('.ics').href='data:text/calendar;charset=utf-8,'+encodeURIComponent(['BEGIN:VCALENDAR','VERSION:2.0','PRODID:-//Sepidar//FA','BEGIN:VEVENT','UID:'+s.getTime()+'@sepidar.example','DTSTAMP:'+z(new Date()),'DTSTART:'+z(s),'DTEND:'+z(new Date(+s+dur*6e4)),'SUMMARY:دندانپزشکی سپیدار','LOCATION:شیراز، خیابان عفیف‌آباد، کوچهٔ هفتم، پلاک ۱۲','END:VEVENT','END:VCALENDAR'].join('\r\n'));
    form.hidden=true;d.hidden=false;scrollTo({top:0,behavior:'instant'});d.focus({preventScroll:true})};
  card();
}
run();
})();
