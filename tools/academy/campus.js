import * as T from "three";
import { OrbitControls } from "three/addons/controls/OrbitControls.js";

const $=s=>document.querySelector(s), all=s=>[...document.querySelectorAll(s)];
const viewer=$('#viewer'), stage=$('#stage'), photo=$('#photo'), move=$('#motion');
let show, playing=!matchMedia('(prefers-reduced-motion: reduce)').matches;
function motion(on){
  playing=on;
  move.textContent=on?'Ⅱ':'▶';
  move.setAttribute('aria-label',on?move.dataset.pause:move.dataset.play);
  viewer.closest('main').classList.toggle('still',!on);
}
motion(playing);
move.onclick=()=>motion(!playing);
function select(i){
  all('[data-view]').forEach(a=>a.setAttribute('aria-pressed',String(+a.dataset.view===i)));
  if(viewer.classList.contains('expanded')){
    const button=all('.tabs button')[i];
    button.parentElement.scrollLeft=button.offsetLeft-button.parentElement.offsetLeft-12;
  }
  all('[data-info]').forEach(a=>a.hidden=+a.dataset.info!==i);
  if(show){ viewer.classList.remove('photo'); photo.setAttribute('aria-pressed','false'); show(i); }
}
all('[data-view]').forEach(a=>a.onclick=()=>select(+a.dataset.view));
photo.onclick=()=>{
 const on=viewer.classList.toggle('photo');
 photo.setAttribute('aria-pressed',String(on));
};
const expand=$('#expand'), menu=$('details.mobile');
document.addEventListener('click',e=>{if(!e.target.closest('summary'))menu.open=false});
function fullscreen(on){
 viewer.classList.toggle('expanded',on);
 expand.setAttribute('aria-expanded',String(on));
 for(const item of all('.bar, main > :not(#viewer),footer'))item.inert=on;
 document.documentElement.classList.toggle('locked',on);
 expand.focus({preventScroll:true});
}
expand.onclick=()=>fullscreen(!viewer.classList.contains('expanded'));
document.addEventListener('keydown',e=>{
 if(e.key==='Escape'){
  if(viewer.classList.contains('expanded'))fullscreen(false);
  menu.open=false;
 }
});
function fallback(){
  viewer.classList.add('photo','simple');
  show=null;
}
function init(){
 const renderer=new T.WebGLRenderer({antialias:true,alpha:true});
 renderer.setPixelRatio(Math.min(1.6,window.devicePixelRatio));
 renderer.shadowMap.enabled=true;
 renderer.shadowMap.type=T.PCFSoftShadowMap;
 renderer.shadowMap.autoUpdate=false;
 renderer.shadowMap.needsUpdate=true;
 const canvas=renderer.domElement;
 stage.appendChild(canvas);
 canvas.addEventListener('webglcontextlost',fallback);
 const scene=new T.Scene(), camera=new T.PerspectiveCamera(34,1,.5,600);
 const controls=new OrbitControls(camera,canvas);
 controls.enablePan=false;
 controls.enableDamping=true;
 controls.dampingFactor=.1;
 controls.minDistance=17;controls.maxDistance=305;
 controls.maxPolarAngle=1.42;controls.minPolarAngle=.16;
 controls.zoomToCursor=false;
 const target=controls.target;
 const compact=matchMedia('(max-width:760px), (pointer:coarse)');
 function gestures(){
   const locked=compact.matches&&!viewer.classList.contains('expanded');
   controls.enabled=!locked;
   canvas.style.touchAction=locked?'pan-y pinch-zoom':'none';
 }
 compact.addEventListener('change',gestures);
 new MutationObserver(gestures).observe(viewer,{attributes:true,attributeFilter:['class']});
 gestures();
 scene.add(new T.HemisphereLight(0xfffcf3,0xc7d0b7,1.85));
 const sun=new T.DirectionalLight(0xffefd4,2.25);
 sun.position.set(-48,78,42);
 sun.castShadow=true;
 Object.assign(sun.shadow.camera,{left:-77,right:77,top:72,bottom:-72,near:1,far:205});
 const size=compact.matches?1024:2048;sun.shadow.mapSize.set(size,size);sun.shadow.normalBias=.035;sun.shadow.bias=-.00022;
 scene.add(sun);
 let seed=42;
 function random(){seed=(seed*16807)%2147483647;return seed/2147483647}
 const boxG=new T.BoxGeometry(), treeG=new T.DodecahedronGeometry(1,0);
 const cylG=new T.CylinderGeometry(1,1,1,16),coneG=new T.ConeGeometry(1,1,9);
 const batches=new Map(), temp=new T.Object3D();
 function part(g,c,x,y,z,w,h,d,rx=0,ry=0,rz=0){
   if(!batches.has(g)) batches.set(g,[]);
   temp.position.set(x,y,z);temp.scale.set(w,h,d);temp.rotation.set(rx,ry,rz);temp.updateMatrix();
   batches.get(g).push([temp.matrix.clone(),new T.Color(c)]);
 }
 const box=(...a)=>part(boxG,...a), tube=(...a)=>part(cylG,...a);
 const stone=0xe0cba8, timber=0x99673e, ivory=0xfff8e7, steel=0x495d5b, path=0xe5dcc6, road=0x89988e;
 // The model uses illustrative dimensions only.
 box(0xb3a48a,0,-2.2,0,110,3.6,76);
 box(0x97b775,0,-.28,0,110,.56,76);
 box(road,0,.016,-26,110,.04,4.8);
 box(road,38,.025,5,4.6,.05,62);
 for(let i=-53;i<54;i+=4)box(ivory,i,.05,-26,2,.03,.09);
 box(path,0,.04,9,4,.08,58);
 box(path,0,.04,14,52,.08,3.5);
 box(path,0,.04,-7,52,.08,3);
 box(path,-15,.04,4,2.6,.08,22);
 box(path,15,.04,4,2.6,.08,22);
 box(path,16,.04,27,32,.08,2.6);
 // Flume, bridge and two observation decks
 box(0x5eaaaf,-39,.045,0,8,.09,76);
 for(const x of [-43,-35]) box(0xbbb9a4,x,.13,0,.55,.28,76);
 for(let i=0;i<90;i++) box(0x9cd4ce,-42+random()*6,.1,random()*75-37,.06,.02,random()*1.6+.3);
 for(const z of [14,-26]){
   box(z===14?timber:road,-39,.16,z,12,.3,5);
   for(const s of [-1,1]){
     box(steel,-39,1.05,z+s*2.38,12,.09,.08);
     for(let k=-44;k<-32;k++)box(steel,k,.66,z+s*2.38,.06,.86,.06);
   }
 }
 box(path,-30,.05,14,12,.1,3.5);
 box(path,-30,.05,0,2.8,.1,29);
 // Academic building, conference wing and a tall testing hall
 function hall(x,z,w,d,h,floors){
   box(stone,x,h/2,z,w,h,d);
   box(0xb9ab92,x,.17,z,w+.9,.32,d+.9);
   for(let f=0;f<floors;f++){
    let level=h/floors, y=level*(f+.5);
    for(let side of [-1,1]){
     let count=Math.floor(w/1.65);
     for(let i=0;i<count;i++){
       const cx=x-w/2+(i+.5)*w/count;
       box(i%4===0?0x426061:0x344e55,cx,y,z+side*d/2,w/count-.10,level-.8,.12);
       box(timber,cx+w/count/2,y,z+side*(d/2+.17),.14,level-.25,.37);
     }
     count=Math.floor(d/1.55);
     for(let i=0;i<count;i++){
       let cz=z-d/2+(i+.5)*d/count;
       box(i%3?0x36545b:0x506762,x+side*w/2,y,cz,.15,level-.8,d/count-.1);
       box(timber,x+side*(w/2+.15),y,cz+d/count/2,.37,level,.15);
     }
    }
    box(ivory,x,(f+1)*level-.13,z,w+.9,.28,d+.9);
   }
   for(const a of [-1,1]) for(const b of [-1,1])box(stone,x+a*(w/2-.3),h/2,z+b*(d/2-.3),1.5,h,1.5);
   box(0xb5af98,x,h+.04,z,w,.16,d);
   box(timber,x,3.24,z+d/2+1,6,.22,2.8);
   for(const b of [-1,1])box(steel,x+2.8*b,1.66,z+d/2+2,.14,3.2,.14);
   for(let i=0;i<3;i++)box(ivory,x,.29-i*.09,z+d/2+1+i*.6,6,.14,2);
 }
 function pv(x,y,z,n,m){
  for(let i=0;i<n;i++) for(let j=0;j<m;j++){
   let a=x+(i-(n-1)/2)*1.17,b=z+(j-(m-1)/2)*2.55;
   box(0x263e60,a,y+.55,b,1.11,.09,2,.27);
   box(0x7696ab,a,y+.61,b,1.1,.025,.028,.27);
   box(steel,a,y+.31,b,.09,.6,.1);
  }
 }
 hall(-22,0,11,22,8,2); pv(-22,8.22,0,8,8);
 hall(0,-15,48,10,6.8,2); pv(-6,7,-15,26,3);
 hall(23,-1,13,22,9,1);
 for(let j=-9;j<=7;j+=4)box(0xccdfd8,23,9.3,j,11,.4,1.8,.11);
 // Outdoor test area: solar strings, thermal storage, heat pipes and weather mast
 box(0xc5c7b5,24,.08,22,19,.16,19);
 pv(21,.22,20,8,4);
 for(let x of [28,31]){
  tube(0xdde4db,x,2,18,1.12,3.8,1.12);
  for(let y of [.39,2.8,3.85])tube(steel,x,y,18,1.15,.1,1.15);
  tube(steel,x,4,18,.15,.6,.15);
  box(0xeaab48,x,1.35,21,.24,.24,5);box(steel,x,.83,23.5,.22,1.2,.22);
 }
 for(let x of [20,24,28])box(0x71817b,x,.74,28,2.7,1.32,1.25);
 tube(ivory,32,3.6,27,.087,7,.087);box(steel,32,7,27,1.7,.08,.09);
 for(let k=0;k<7;k++)box(0xd8b579,-12+k*2.05,.52,24,.4,1,4);
 for(let k=0;k<5;k++)box(timber,-6,2.85,22.4+k*.8,14,.12,.28);
 for(let x of [-12,0])for(let z of [22.4,25.6])box(timber,x,1.4,z,.2,2.8,.2);
 function tree(x,z,h){
   let c=[0x567949,0x668d51,0x8da351,0x839952,0x416e51][Math.floor(random()*5)];
   tube(0x735538,x,h*.23,z,h*.038,h*.46,h*.038);
   if(random()<.35){
     part(coneG,c,x,h*.61,z,h*.26,h*.85,h*.26);
     part(coneG,c,x,h*.83,z,h*.18,h*.6,h*.18);
   }else{
     part(treeG,c,x,h*.69,z,h*.32,h*.41,h*.33,.12,random()*3);
     part(treeG,c,x+h*.16,h*.63,z+h*.13,h*.23,h*.3,h*.24,0,random()*3);
   }
 }
 for(let i=0;i<170;i++){
   let x=random()*106-53,z=random()*72-36;
   if(Math.abs(z+26)<4||Math.abs(z-14)<3||Math.abs(x+39)<6||Math.abs(x-38)<4)continue;
   if(x<-32||x>42||z<-30||(z>18&&x<-17)||(z>31&&Math.abs(x)>4))tree(x,z,2+random()*4.3);
 }
 for(let i of [-1,1])for(let j=0;j<5;j++)tree(i*11,-3+j*3.28,3.4+random());
 for(let x of [-6,6])for(let z of [1,8,19,32]){
   box(timber,x,.6,z,2,.22,.68);
   for(let s of [-1,1])box(steel,x+s*.73,.28,z,.17,.56,.5);
 }
 for(let x of [-4,4])for(let z=-5;z<37;z+=6){
  tube(steel,x,1.3,z,.055,2.6,.055);
  tube(ivory,x,2.7,z,.22,.22,.22);
 }
 const rotors=[];
 function turbine(x,z,h){
  tube(ivory,x,h/2,z,.35,h,.35);
  tube(0xc1c8bf,x,.29,z,1.1,.55,1.1);
  box(ivory,x,h,z,.95,.86,2);
  const g=new T.Group();scene.add(g);g.position.set(x,h,z+1.1);
  const mat=new T.MeshStandardMaterial({color:0xffffff});
  for(let i=0;i<3;i++){
    const blade=new T.Mesh(new T.ConeGeometry(.36,h*.48,6).translate(0,h*.24,0),mat);
    blade.rotation.z=i*Math.PI*2/3;g.add(blade);
  }
  g.add(new T.Mesh(new T.SphereGeometry(.57,12,8),mat));
  g.rotation.z=random();rotors.push(g);
 }
 turbine(46,-18,17);turbine(47,6,14);turbine(46,29,13);
 for(let i=0;i<28;i++){
   const x=random()>.5?random()*2-1:random()*23-12, z=Math.abs(x)>1?14+random()*1.5-1:random()*38-7;
   tube(0x364047,x,.38,z,.146,.76,.146);
   tube([0xc08046,0xf0ecdb,0x325263][i%3],x,1.04,z,.235,.69,.235);
   part(treeG,0x936342,x,1.58,z,.19,.225,.19);
 }
 for(const [geometry,items] of batches){
   const mesh=new T.InstancedMesh(geometry,new T.MeshStandardMaterial({roughness:.85}),items.length);
   items.forEach(([m,c],i)=>{mesh.setMatrixAt(i,m);mesh.setColorAt(i,c)});
   mesh.receiveShadow=mesh.castShadow=true;scene.add(mesh);
 }
 const van=new T.Group();scene.add(van);
 for(const [x,y,w,h,c] of [[0,.78,3.8,1.32,0xfff5dc],[1.4,1.06,1.2,.62,0x3f565b],[0,.27,3.2,.49,steel]]){
   const car=new T.Mesh(boxG,new T.MeshStandardMaterial({color:c}));car.scale.set(w,h,1.7);car.position.set(x,y,0);van.add(car);
 }
 const pins=all('.pin'), points=[[-22,9.2,2],[22,10.5,1],[24,4.4,21],[0,8,-15]].map(p=>new T.Vector3(...p));
 const views=[[0,-4,0,40,64,105],[-22,4,1,23,12,28],[22,4,1,-22,13,32],[24,1,21,18,14,19],[0,3,-15,6,11,36]];
 let flight, visible=true, current=0, rest=0, clock=0, last=0, dirty=true;
 function frame(i,instant=false){
  current=i;
  const [x,y,z,a,b,c]=views[i], end=new T.Vector3(x,y,z);
  const factor=i===0?Math.max(1.07,1.90/camera.aspect):Math.max(1,.84/camera.aspect);
  controls.maxDistance=Math.max(305,factor*160);
  const pos=new T.Vector3(a,b,c).multiplyScalar(factor).add(end);
  rest=performance.now()+1800;
  if(instant){camera.position.copy(pos);target.copy(end);controls.update();flight=null}
  else flight={start:performance.now(),pos,end,from:camera.position.clone(),initial:target.clone()};
  dirty=true;
 }
 show=i=>frame(i);
 controls.addEventListener('start',()=>{flight=null;rest=Infinity});
 controls.addEventListener('change',()=>dirty=true);
 controls.addEventListener('end',()=>{rest=performance.now()+8000});
 function resize(){
   let w=stage.clientWidth,h=stage.clientHeight;
   if(!w||!h)return;
   camera.aspect=w/h;camera.far=Math.max(600,420/camera.aspect);camera.updateProjectionMatrix();renderer.setSize(w,h);frame(current,true);
 }
 new ResizeObserver(resize).observe(stage);resize();
 new IntersectionObserver(([e])=>{visible=e.isIntersecting;dirty=true}).observe(viewer);
 function tick(now){
   requestAnimationFrame(tick);
   if(!visible||viewer.classList.contains('photo')||now-last<30)return;
   let dt=Math.min((now-last)/1000,.08);last=now;
   if(flight){
    let t=playing?Math.min(1,(now-flight.start)/950):1;
    const f=t*t*(3-2*t);
    camera.position.lerpVectors(flight.from,flight.pos,f);
    target.lerpVectors(flight.initial,flight.end,f);
    if(t===1)flight=null;
   }
   if(playing){
     clock+=dt;
     for(let r of rotors)r.rotation.z-=dt*1.03;
     van.position.set(((clock*4+72)%104)-52,.16,-26);

     if(!current&&now>rest&&!flight&&camera.aspect>1.2)camera.position.sub(target).applyAxisAngle(camera.up,dt*.035*Math.cos(clock*.095)).add(target);
     dirty=true;
   }
   controls.update();
   if(!dirty)return;
   renderer.render(scene,camera);
   const placed=[];
   points.forEach((point,i)=>{
     let p=point.clone().project(camera);
     pins[i].hidden=(current!==0&&current!==i+1)||Math.abs(p.x)>.91||Math.abs(p.y)>.84||p.z>1;
     if(pins[i].hidden)return;
     const x=p.x*stage.clientWidth/2;
     let y=p.y*stage.clientHeight/2;
     if(stage.clientWidth<370&&current===0){
       if(i===2)y-=10;
       if(i===3)y+=14;
     }
     if(placed.some(([a,b])=>Math.hypot(a-x,b-y)<36)){pins[i].hidden=true;return}
     placed.push([x,y]);
     pins[i].style.left=50+p.x*50+'%';pins[i].style.top=(stage.clientHeight/2-y)+'px';
   });
   dirty=false;
 }
 viewer.classList.remove('photo','simple');requestAnimationFrame(tick);
}
try{init()}catch(error){console.warn(error);fallback()}
