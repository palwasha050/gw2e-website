const $=s=>document.querySelector(s), all=s=>[...document.querySelectorAll(s)];
const nav=$('nav'), menu=$('.hamb'), areas=all('nav details');
function closeMenus(except){areas.forEach(d=>{if(d!==except)d.open=false})}
function mobile(open){
 menu.setAttribute('aria-expanded',String(open));nav.classList.toggle('visible',open);
 menu.querySelector('use').setAttribute('href',open?'#close':'#menu');
 if(!open)closeMenus()
}
menu.onclick=()=>mobile(!nav.classList.contains('visible'));
areas.forEach(d=>d.addEventListener('toggle',()=>{if(d.open)closeMenus(d)}));
document.addEventListener('click',e=>{if(!e.target.closest('header'))mobile(false);else if(!e.target.closest('nav details'))closeMenus()});
document.addEventListener('keydown',e=>{if(e.key==='Escape'){const focus=nav.classList.contains('visible')?menu:$('nav details[open] summary');mobile(false);focus?.focus()}});
nav.addEventListener('focusout',e=>{if(e.relatedTarget&&!nav.contains(e.relatedTarget))closeMenus()});
let resume=()=>{};
const modal=$('dialog'),film=modal.querySelector('video');
all('[data-film]').forEach(x=>x.onclick=()=>{modal.showModal();resume();film.play().catch(()=>{})});
modal.querySelector('button').onclick=()=>modal.close();
modal.onclick=e=>{if(e.target===modal)modal.close()};
modal.onclose=()=>{film.pause();resume()};
const motion=!matchMedia('(prefers-reduced-motion: reduce)').matches;
const reels=all('.reels button'), hero=$('.hero'), shots=all('.shot');
if(hero){
 let idx=0,playing=motion&&!navigator.connection?.saveData,visible=true,start=0,last=0,frame=0;
 const toggle=$('[data-toggle]'), first=shots[0], titles=all('.hero h1 i'), eyebrow=$('.heroText .eyebrow'), copy=$('.heroText p');
 const initial=[eyebrow.textContent,...titles.map(t=>t.textContent),copy.textContent];
 const chapters=[initial,['Patented auger design','Inside the','burner.','A rotating auger moves the waste and delivers air through small openings along its hollow shaft.'],['Energy recovery','Heat into','electricity.','A separate turbine and generator can convert recovered heat into electricity for local use.']];
 function clock(now){
   frame=0;if(!playing||modal.open||!visible||document.hidden)return;
   if(hero.querySelector('.pin:hover,.pin:focus-visible')){last=now;frame=requestAnimationFrame(clock);return}
   if(last)start+=Math.min(160,now-last);last=now;
   const length=idx?8500:13200;
   reels[idx].querySelector('i').style.setProperty('--pos',Math.min(1,start/length));
   if(start>=length){select(1);return}
   frame=requestAnimationFrame(clock)
 }
 resume=()=>{
  const moving=playing&&!modal.open&&!document.hidden&&visible;
  toggle.setAttribute('aria-label',(playing?'Pause':'Play')+' background video');
  toggle.querySelector('use').setAttribute('href',playing?'#pause':'#play');
  if(moving&&idx===0){first.muted=true;first.play().catch(()=>{})}else first.pause();
  hero.classList.toggle('still',!moving);
  last=0;
  if(moving&&!frame)frame=requestAnimationFrame(clock)
 };
 function select(direction){
  idx=(idx+direction+3)%3;start=0;
  hero.dataset.index=idx;
  shots.forEach((v,i)=>{v.classList.toggle('current',i===idx);reels[i].setAttribute('aria-pressed',String(i===idx));reels[i].querySelector('i').style.setProperty('--pos',0)});
  if(idx===0)first.currentTime=0;
  $('#num').textContent='0'+(idx+1);
  const c=chapters[idx];
  [eyebrow,...titles,copy].forEach((el,k)=>{el.textContent=c[k]||'';if(motion)el.animate([{opacity:0,transform:'translateY(25px)'},{opacity:1,transform:'translateY(0px)'}],{duration:650,delay:55*k,fill:'backwards',easing:'cubic-bezier(.15,.7,.25,1)'})});
  $('.explore').dataset.view=[1,4,7][idx];resume()
 }
 toggle.onclick=()=>{playing=!playing;resume()};
 $('[data-prev]').onclick=()=>select(-1);$('[data-next]').onclick=()=>select(1);
 reels.forEach((b,i)=>b.onclick=()=>select(i-idx));
 document.addEventListener('visibilitychange',resume);
 new IntersectionObserver(([e])=>{visible=e.isIntersecting;resume()}).observe(hero);
 resume()
}
const articles=all('.narrative article'),pictures=all('.stage');
if(articles.length){
 let live=false,previous=-1;
 const playStage=(pic,go)=>{
  const clip=pic.querySelector('video');
  if(go&&!clip.src)clip.src='/gw2e-website/static/media/'+clip.dataset.clip+'.mp4';
  if(go)clip.play().catch(()=>{});else clip.pause();
  pic.querySelector('use').setAttribute('href',go?'#pause':'#play');
  pic.querySelector('button').setAttribute('aria-label',go?'Pause stage video':'Play stage video')
 };
 pictures.forEach(pic=>pic.querySelector('button').onclick=()=>playStage(pic,pic.querySelector('video').paused));
 function update(){
  const target=articles.findIndex(a=>a.getBoundingClientRect().bottom>=innerHeight*.46);
  const t=target===-1?articles.length-1:target;
  if(t===previous)return;
  previous=t;
  pictures.forEach((pic,i)=>{pic.classList.toggle('hidden',i!==t);pic.inert=i!==t;playStage(pic,t===i&&live&&motion)});
  articles.forEach((a,i)=>a.classList.toggle('active',i===t))
 }
 new IntersectionObserver(([e])=>{live=e.isIntersecting;previous=-1;update()}).observe($('.sticky'));
 window.addEventListener('scroll',update,{passive:true});update()
}
if(motion){
 const observer=new IntersectionObserver(entries=>{
   entries.forEach(e=>{if(!e.isIntersecting)return;
    const el=e.target;observer.unobserve(el);
    if(el.matches('.numbers strong')){
      const node=el.firstChild,n=parseFloat(node.textContent),start=performance.now();
      function count(t){let x=Math.min((t-start)/1400,1);node.nodeValue=(n*(1-(1-x)**3)).toFixed(n<1?1:0)+' ';if(x<1)requestAnimationFrame(count)}requestAnimationFrame(count)
    }else{
      el.animate([{opacity:0,transform:'translateY(38px)'},{opacity:1,transform:'none'}],{duration:780,fill:'backwards',easing:'cubic-bezier(.2,.7,.2,1)',delay:(el.matches('.sectorGrid a,.machine')?[...el.parentElement.children].indexOf(el)*85:0)})
    }
   })
 },{threshold:.08});
 all('.numbers strong,.labTitle,.realSite>div,.story h2,.viewer,.machine,.articles h3,.narrative h3,.sectorGrid a,.between h2,.band,.news,.field,.list a,.contact form,.contact>div,.compare .two,.rows a,.top>div').forEach(el=>observer.observe(el));
 const parallax=$('.feature-banner img');
 function track(){
  $('#reading').style.transform='scaleX('+scrollY/Math.max(1,document.documentElement.scrollHeight-innerHeight)+')';
  if(parallax&&scrollY<innerHeight*1.6)parallax.style.transform='translateY('+scrollY*.18+'px) scale(1.05)';
 }
 window.addEventListener('scroll',track,{passive:true});track()
}

if($('#filter'))$('#filter').oninput=e=>{
 const val=e.target.value.toLowerCase().trim();
 all('.list a').forEach(el=>el.hidden=!el.textContent.toLowerCase().includes(val));
 $('#none').hidden=!!$('.list a:not([hidden])')
};

const reviewForm = document.querySelector('[data-review]');
if (reviewForm) {
  const brief = new URLSearchParams(location.search).get('project');
  if (brief) reviewForm.querySelector('textarea').value = brief.slice(0, 500);
  reviewForm.addEventListener('submit', event => {
    event.preventDefault();
    const note = document.querySelector('#receipt');
    note.hidden = false;
    note.focus();
  });
}
