(()=>{
const $=s=>document.getElementById(s), cv=$('cv'),gl=cv.getContext('webgl2',{antialias:true,alpha:true});

let running=!matchMedia('(prefers-reduced-motion: reduce)').matches,frame=0,last=0,turn=0,current=0,v=1,az,el,scale,dx,dy,fallback=false,playingFilm=false;
const views=[
[1.13,0,1.4,-.79,.31,11.1,5.3,'The inclined belt delivers shredded material to the feed drum.'],
[1.16,0,1.43,-.23,.17,11.6,4.7,'The feed drum, perforated auger and ash outlet share one continuous path.'],
[-1.60,0,1.64,-1.16,.85,5.15,3.8,'The moving belt carries fine shreds uphill to the covered inlet.'],
[.71,0,1.98,-.19,.12,2.52,2.7,'The single waste inlet is at the end of the machine. The feed drum delivers shreds to the auger.'],
[2.62,0,1.01,-.11,.12,5.05,1.8,'The screw moves the material along the chamber. Air enters through the shaft.'],
[4.41,0,1.24,.15,.04,3.5,2.78,'Hot gases rise towards heat recovery equipment. Ash drops through the lower outlet.'],
[2.97,0,1.56,-.30,.26,15.46,4.35,'Power concept • Heat recovery supplies steam to a turbine coupled to a generator.'],
[8.51,0,1.06,-.12,.18,3.98,2.38,'Concept cutaway • The turbine on the left turns the generator on the right through a shared shaft.'],
[4.916,.122,1.31,-.23,.16,13.7,5.25,'40 ft high cube • Single burner module with the conveyor detached. Estimated fit only.']];

const btns=[...document.querySelectorAll('.modes button')], hasMotion=!matchMedia('(prefers-reduced-motion: reduce)').matches;
let active=false,loaded=false,touring=false,lastView=0,flight=null,pose=views[1].slice(0,7),split=100,auto=0,record=0;
function select(i,fly=true){
 const start=performance.now();
 const old=pose.slice();
 old[3]=az??old[3];old[4]=el??old[4];
 old[5]/=scale||1;old[6]/=scale||1;
 v=i;scale=1;dx=dy=0;lastView=start;
 const end=views[v].slice(0,7), cut=[0,2,6,8].includes(i)?0:100;
 if(fly&&loaded&&hasMotion&&!fallback){
    old[3]=end[3]+Math.atan2(Math.sin(old[3]-end[3]),Math.cos(old[3]-end[3]));
    flight={start,old,end,from:split,cut};
 }else{flight=null;pose=end;az=end[3];el=end[4];split=cut}
 $('spread').value=cut;
 btns.forEach((b,k)=>b.setAttribute('aria-pressed',String(i===k)));
 const rail=btns[0].parentNode;
 rail.scrollTo({left:btns[i].offsetLeft-(rail.offsetWidth-btns[i].offsetWidth)/2,behavior:hasMotion?'smooth':'instant'});
 $('note').textContent=i===8?'Transport concept':i>=6?'Power concept':'3D process study';
 $('viewno').textContent='0'+(i+1)+' / 09';
 $('activeview').textContent=btns[i].textContent;
 $('desc').textContent=views[i][7];
 $('ex').hidden=![0,1,6].includes(i);
 if(fallback){alternative(i);return}
 redraw()
}
function reset(){select(v)}
function filmHint(){
 $('run').setAttribute('aria-label',running?'Pause motion':'Play motion');
 $('run').querySelector('use').setAttribute('href',running?'#pause':'#play');
 $('tour').setAttribute('aria-pressed',String(touring));
 $('tour').lastChild.textContent=touring?' Stop tour':' Guided tour';
}
function stopTour(){touring=false;filmHint()}
function manual(i){stopTour();select(i)}
function alternative(i){
 const vid=$('backup');
 const clips=['screw','screw','infeed','screw','screw','screw','electric','electric',''];
 const offsets=[0,1,0,5,10,14,0,3,0];
 const pics=['full-section','inside','line','full-section','flow','inside','power-overview','generator','container-side'];
 vid.poster='/gw2e-website/static/media/'+pics[i]+'.webp';
 if(clips[i])vid.src='/gw2e-website/static/media/'+clips[i]+'.mp4#t='+offsets[i];
 else {vid.removeAttribute('src');vid.load()}
 vid.controls=!!clips[i];
 $('desc').textContent=views[i][7];
 if(clips[i]&&hasMotion&&active)vid.play().catch(()=>{});
}
function safeMode(){
 if(fallback)return;
 fallback=true;running=false;stopTour();
 $('viewer').classList.add('alternative');$('cv').hidden=true;$('backup').hidden=false;
 $('note').textContent='Recorded preview';$('status').textContent='Video preview · 3D unavailable';alternative(v)
}
function shader(type,src){const s=gl.createShader(type);gl.shaderSource(s,src);gl.compileShader(s);if(!gl.getShaderParameter(s,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(s));return s}
let program,U,buf,shapes=[];
function setup(){
if(!gl)throw Error('Requires WebGL 2');
program=gl.createProgram();
gl.attachShader(program,shader(gl.VERTEX_SHADER,`#version 300 es
precision highp float;precision highp int;
layout(location=0)in vec3 p;layout(location=1)in vec3 n;layout(location=2)in vec3 color;layout(location=3)in float g;
uniform mat3 V;uniform vec3 centre;uniform vec4 sf;uniform float sec;
flat out float part;out vec3 N,C,P;
float hash(float n){uint x=uint(n)*747796405u+2891336453u; uint v=((x>>((x>>28u)+4u))^x)*277803737u;return float((v>>22u)^v)/4294967296.;}
mat2 rot(float a){return mat2(cos(a),sin(a),-sin(a),cos(a));}
vec3 mixload(float seed){
 float col=hash(seed+1.);
 vec3 c=vec3(.75,.63,.49);
 if(col<.13)c=vec3(.91,.9,.82);else if(col<.21)c=vec3(.08,.57,.72);else if(col<.31)c=vec3(.14,.125,.11);else if(col<.39)c=vec3(.86,.61,.09);else if(col<.51)c=vec3(.55,.65,.71);else if(col<.59)c=vec3(.46,.29,.19);
 return c*(.8+.28*hash(seed+7.));
}
void particle(float seed, float sec, inout vec3 local,inout vec3 nn,out vec3 p0,out vec3 col){
 seed=seed*13.;float y=hash(seed+4.)*2.-1., f=hash(seed+2.),h=hash(seed+9.),r=hash(seed+8.);
 float a=mod(sec+26.*hash(seed+3.),26.);
 float u=(a-10.2)*.5;
 float m=.119+(.013+.078*(1.-pow(abs(y),4.)))*h;
 float w=.52+1.1*f;
 local*=vec3(.020,.010,.0038)*w;
 col=mixload(seed);
 float angle=r*6.28;
 float ang=.43633+.76*(r-.5);
 if(u<0.){
   p0=vec3(.748+.906308*u-.422618*m,y*.314,2.66+.422618*u+.906308*m);
   col*=.6+.5*h;
 }else if(a<11.15){
   float t=(a-10.2)/.95;
   p0=vec3(.748+.17*smoothstep(0.,.26,t)-.17*smoothstep(.57,.94,t),y*.314*(1.-.6*smoothstep(.05,.46,t)),2.66+m-1.37*t*t);
   p0.x-=.422618*m*(1.-smoothstep(0.,.17,t));
   p0.x+=.028*(h-.5)*sin(11.*t);
   p0.z-=.16*t+.06*t*h;
   ang+=t*(5.+5.*h);angle+=4.*t;
 }else if(a<25.26){
   float x=.748+(a-11.15)*.2625;
   float hot=smoothstep(1.38,2.45,x)*(1.-smoothstep(3.44,4.35,x));
   float ash=smoothstep(2.4,4.35,x);
   float side=sign(y)*(.117+.17*abs(y));
   float z=.77+.11*h+.052*sin(6.*x+r*30.+sec*3.1)*f;
   p0=vec3(x,mix(y*.117,side,smoothstep(.748,1.04,x)),mix(1.138,z,smoothstep(.748,1.11,x)));
   angle+=sec*(2.+h);ang+=a*4.+hash(seed+10.)*5.2;
   local*=1.-ash*.45;
   col=mix(col,vec3(.35,.15,.07)+vec3(1.,.34,.04)*f,hot);
   col=mix(col,vec3(.4+.37*f),ash);
 }else{
   float t=(a-25.26)/.74;
   p0=vec3(4.448+.08*y,.145*(f*2.-1.),.813-.69*t*t);
   angle+=t*11.;ang+=t*8.;local*=.52;col=vec3(.36+.44*h);
 }
 local.xy=rot(angle)*local.xy;nn.xy=rot(angle)*nn.xy;
 local.xz=rot(ang)*local.xz;nn.xz=rot(ang)*nn.xz;
 p0+=local;
}
void belt(float seed,float sec,inout vec3 local,inout vec3 nn,out vec3 p0){
 float rad=.116, arc=.36442475;
 float u=mod(sec*.5+seed*(10.2+2.*arc)/26.,10.2+2.*arc);
 float a=.4363323;
 vec2 dir=vec2(.906308,.422618);
 vec2 center=vec2(.748,2.66);
 if(u<5.1)center+=dir*(u-5.1);
 else if(u<5.1+arc)a-=(u-5.1)/rad;
 else if(u<10.2+arc){a-=3.141593;center-=(u-5.1-arc)*dir;}
 else{center-=5.1*dir;a-=3.141593+(u-10.2-arc)/rad;}
 local*=vec3(.009,.34,.004);
 local.z+=rad;local.xz=rot(a)*local.xz;nn.xz=rot(a)*nn.xz;
 p0=vec3(center.x,0.,center.y)+local;
}



void main(){
vec3 q=p*(g>=50.?.0005:.00025);N=n;C=color;part=g;if(g==39.)q.x+=4.5;
if(g==51.){mat2 r=rot(-sec*4.90);q.yz=r*(q.yz-vec2(0.,1.02))+vec2(0.,1.02);N.yz=r*n.yz;}
if(g==28.||g==29.){mat2 r=rot(-sec*3.14159265);q.yz=r*(q.yz-vec2(0,.955))+vec2(0,.955);N.yz=r*n.yz;}
if(g==40.||g==41.){vec3 lc=q;float seed=float(gl_InstanceID);if(g==40.)particle(seed,sec,lc,N,q,C);else belt(seed,sec,lc,N,q);}
P=q;vec3 view=V*(q-centre);N=V*N;
gl_Position=vec4(view.xy*sf.xy+sf.zw,-view.z*.055,1);
}`));
gl.attachShader(program,shader(gl.FRAGMENT_SHADER,`#version 300 es
precision highp float;in vec3 N,C,P;flat in float part;uniform float split,sec;out vec4 frag;
float rnd(vec2 x){vec3 p=fract(vec3(x.xyx)*.1031);p+=dot(p,p.yzx+33.33);return fract((p.x+p.y)*p.z);}
float field(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(rnd(i),rnd(i+vec2(1,0)),f.x),mix(rnd(i+vec2(0,1)),rnd(i+1.),f.x),f.y);}
vec3 burner(vec3 p,float time){
 float x=p.x,z=p.z;float rt=time*.92;
 vec2 u=vec2(11.*x+p.y*33.,(z-.74)*6.-rt*4.);
 u.x+=1.2*field(u*.8+rt*.1);u.y+=field(u*1.6);
 float n=.5*field(u)+.25*field(2.1*u)+.15*field(5.1*u)+.08*field(10.*u);
 float low=(1.-smoothstep(.76,1.26,z));
 float f=(n+.77*low-.61)*smoothstep(1.38,1.97,x)*(1.-smoothstep(3.47,4.31,x));
 if(f<.025||z>1.246)discard;
 return mix(vec3(.81,.125,.02),vec3(1.,.51,.045),smoothstep(.012,.22,f))+vec3(.18,.42,.45)*smoothstep(.23,.68,f);
}
float glow(vec3 p,float t){
 vec3 d=abs(p-vec3(2.81,0.,.98));d.x=max(d.x-.94,0.);
 return exp(-dot(d,d)*5.3)*(.8+.18*sin(14.*p.x+8.*t)+.09*sin(32.*p.x-13.*t));
}

void main(){
if(split < -2. && part>=15. && part<=19.)discard;
if(part==52. && P.y<.018 && P.z>.82 && split>0.)discard;
if(P.x<split && P.y<-.012 && ((part>=11.&&part<=13.)||part==18.||part==19.||part==36.||part==26.||part==27.||part==25.))discard;
if(P.x<split && (part==23. || ((part==3.||part==4.||part==8.||part==7.||part==6.) && P.y<.03 && P.x>.21 && P.x<6.13)))discard;
if(part==42.){vec3 hot=burner(P,sec);frag=vec4(hot,min(1.,.28+hot.g));return;}
if(part==43.){float f=fract((P.z-1.30)*2.65-sec*1.6+P.x*3.);if(f<.56)discard;frag=vec4(1.,.38+.45*f,.19,1);return;}
vec3 n=normalize(N);
vec3 r=reflect(vec3(0,0,-1),n);
float d=.63+.53*max(0.,dot(n,normalize(vec3(-.46,.75,.70))))+.23*max(0.,dot(n,normalize(vec3(.8,.36,-.6))));
float sheen=.30*pow(max(0.,r.y),8.)+.16*pow(max(0.,1.-abs(n.z)),4.)+.18*exp(-abs(r.x+.29*r.y-.28)*7.);
vec3 c=C*(d*.94)+vec3(.91,.97,1.)*sheen;
float rim=pow(clamp(1.-abs(n.z),0.,1.),3.);
c+=vec3(.12,.17,.15)*rim;
if (C.r>C.g*1.9 && part<38.)c=vec3(c.r*1.11,c.g*.79,c.b*.72);
c*=.79+.21*smoothstep(-.06,.55,P.z);
if(C.g>C.r*2.0)c*=1.24;
if(abs(P.y-.374)<.002&&P.z<1.74)c*=.70;
if(part==40.)c=C*(.52+.58*abs(dot(n,normalize(vec3(.6,.5,.5)))));
if(split > -2.&&part>19.&&part!=41.)c+=vec3(.75,.24,.03)*glow(P,sec);
frag=vec4(c,1);}`));
gl.linkProgram(program);if(!gl.getProgramParameter(program,gl.LINK_STATUS))throw Error(gl.getProgramInfoLog(program));
gl.useProgram(program);U=s=>gl.getUniformLocation(program,s);
buf=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,buf);
for(let [a,n,t,b,o] of [[0,3,gl.SHORT,false,0],[1,3,gl.BYTE,true,6],[2,3,gl.UNSIGNED_BYTE,true,9],[3,1,gl.UNSIGNED_BYTE,false,12]]){
gl.enableVertexAttribArray(a);gl.vertexAttribPointer(a,n,t,b,14,o)}
gl.enable(gl.DEPTH_TEST);gl.clearColor(0,0,0,0)
}

function redraw(){if(active&&!fallback&&!frame&&!document.hidden)frame=requestAnimationFrame(draw)}
function draw(now){
 frame=0;if(!active||!current||fallback)return;
 if(touring&&now-lastView>5200)select((v+1)%views.length);
 if(flight){
  const {start,old,end,from,cut}=flight;
  let t=Math.max(0,Math.min(1,(now-start)/1050));t=t*t*(3-2*t);
  pose=old.map((n,k)=>n*(1-t)+end[k]*t);
  az=pose[3];el=pose[4];split=from*(1-t)+cut*t;$('spread').value=split;
  if(t===1)flight=null
 }
 const m=Math.min(1.7,devicePixelRatio||1,2000/Math.max(1,cv.clientWidth)),w=Math.max(1,Math.round(cv.clientWidth*m)),h=Math.max(1,Math.round(cv.clientHeight*m));
 if(cv.width!=w||cv.height!=h){cv.width=w;cv.height=h}gl.viewport(0,0,w,h);
 const a=az+(touring&&!flight&&v!==8 ? .045*Math.sin((now-lastView)/720):0);
 let c=Math.cos(a),s=Math.sin(a),l=Math.cos(el),j=Math.sin(el),e=split/100;
gl.uniformMatrix3fv(U('V'),false,[c,-s*j,s*l,s,c*j,-c*l,0,l,j]);
let opt=pose,span=opt[5];gl.uniform3fv(U('centre'),opt.slice(0,3));
let q=scale*2/Math.max(span*h/w,opt[6]*.92,Math.abs(l*s)*span*.56+(v<3?2.45:1.24));
gl.uniform4f(U('sf'),q*h/w,q,dx,dy);
if(running&&last)turn+=Math.min(.14,(now-last)*.001);last=now;
gl.uniform1f(U('sec'),v===8?0:turn);gl.uniform1f(U('split'),v===8?-4:-.05+6.32*e);
gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);gl.drawArrays(gl.TRIANGLES,0,current);if(v===8)gl.drawArrays(gl.TRIANGLES,1362534,1980);else if(v>=6)gl.drawArrays(gl.TRIANGLES,1201698,160836);
gl.enable(gl.BLEND);gl.blendFunc(gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA);
if(v!==8)for(const [start,count,instances] of shapes)gl.drawArraysInstanced(gl.TRIANGLES,start,count,instances);

gl.disable(gl.BLEND);
if(running||flight||touring)redraw()
}
btns.forEach((b,i)=>b.onclick=()=>manual(i));
$('backview').onclick=()=>manual((v+8)%9);
$('nextview').onclick=()=>manual((v+1)%9);
$('spread').oninput=e=>{stopTour();flight=null;split=+e.target.value;redraw()};
$('reset').onclick=()=>manual(v);
$('run').onclick=()=>{touring=false;running=!running;filmHint();last=0;redraw()};
$('tour').onclick=()=>{touring=!touring;if(touring){running=true;select(0)}filmHint();redraw()};
$('expand').onclick=async()=>{
 const el=$('viewer');
 if(el.classList.contains('large'))el.classList.remove('large');
 else if(document.fullscreenElement)await document.exitFullscreen();
 else try{await el.requestFullscreen()}catch{el.classList.add('large')}
};
document.addEventListener('keydown',e=>{if(e.key==='Escape')$('viewer').classList.remove('large')});
filmHint();
function interact(){stopTour();flight=null}
function zoom(f){interact();scale=Math.max(.35,Math.min(11,scale*f));redraw()}
$('plus').onclick=()=>zoom(1.3);$('minus').onclick=()=>zoom(1/1.3);
cv.onwheel=e=>{if(!document.fullscreenElement&&!e.ctrlKey&&!e.altKey)return;e.preventDefault();zoom(Math.exp(-.001*e.deltaY))};cv.ondblclick=reset;
let pt=null,points=new Map(),pinch=0;
function dist(){let [a,b]=points.values();return Math.max(1,Math.hypot(a.clientX-b.clientX,a.clientY-b.clientY))}
cv.onpointerdown=e=>{interact();cv.setPointerCapture(e.pointerId);points.set(e.pointerId,e);pt=e;if(points.size===2)pinch=dist()};
cv.onpointermove=e=>{if(!pt||!points.has(e.pointerId))return;points.set(e.pointerId,e);if(points.size>=2){let q=dist();zoom(q/pinch);pinch=q;return}let x=e.clientX-pt.clientX,y=e.clientY-pt.clientY;pt=e;
if(e.shiftKey){dx+=2*x/cv.clientWidth;dy-=2*y/cv.clientHeight}else{az-=x*.008;el=Math.max(-1.57,Math.min(1.57,el+y*.007))}redraw()};
cv.onpointerup=cv.onpointercancel=e=>{points.delete(e.pointerId);pt=points.values().next().value||null};

cv.onkeydown=e=>{
 if(!['ArrowLeft','ArrowRight','ArrowUp','ArrowDown','+','-','Home'].includes(e.key))return;
 e.preventDefault();interact();
 if(e.key==='Home')reset();
 if(e.key==='+'||e.key==='-')zoom(e.key==='+'?1.18:.85);
 az+=e.key==='ArrowRight'?.09:e.key==='ArrowLeft'?-.09:0;
 el=Math.max(-1.5,Math.min(1.5,el+(e.key==='ArrowUp'?.09:e.key==='ArrowDown'?-.09:0)));redraw()
};
new ResizeObserver(redraw).observe(cv);
document.addEventListener('visibilitychange',()=>{last=0;redraw()});
cv.addEventListener('webglcontextlost',safeMode);
let initialized=false;
async function start(){
 initialized=true;setup();
 const result=await fetch('/gw2e-website/static/media/assembly.bin');
 if(!result.ok)throw Error('Missing model');
 const arr=new Uint8Array(await new Response(result.body.pipeThrough(new DecompressionStream('gzip'))).arrayBuffer());
gl.bufferData(gl.ARRAY_BUFFER,arr,gl.STATIC_DRAW);current=1201596;shapes=[[1201596, 18, 37000], [1201614, 36, 26], [1201650, 18, 1], [1201668, 30, 1]];
if(matchMedia('(pointer:coarse)').matches)shapes[0][2]=14500;

 loaded=true;
 $('status').textContent='Drag to rotate  ·  Pinch or use + / − to zoom';
 $('viewer').classList.add('ready');
 if(v===1&&hasMotion&&active){az=-.77;el=.41;split=0;select(1)}
 redraw();
}
select(1,false);
document.querySelectorAll('[data-view]').forEach(x=>x.addEventListener('click',()=>manual(+x.dataset.view)));
new IntersectionObserver(([entry])=>{
 if(entry.isIntersecting&&!initialized)start().catch(e=>{console.warn(e);safeMode()})
},{rootMargin:'350px'}).observe($('viewer'));
new IntersectionObserver(([entry])=>{
 active=entry.isIntersecting;last=0;
 if(active){lastView=performance.now();if(fallback&&hasMotion&&v!==8)$('backup').play().catch(()=>{});redraw()}
 else $('backup').pause();
}).observe($('viewer'));
})();