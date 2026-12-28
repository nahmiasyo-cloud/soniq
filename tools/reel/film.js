import * as T from 'three';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';
import {EffectComposer} from 'three/addons/postprocessing/EffectComposer.js';
import {RenderPass} from 'three/addons/postprocessing/RenderPass.js';
import {UnrealBloomPass} from 'three/addons/postprocessing/UnrealBloomPass.js';
import {OutputPass} from 'three/addons/postprocessing/OutputPass.js';
const W=1080,H=1920,score=await (await fetch('score.json')).json(),B=60/score.bpm,dots=(await (await fetch('tex/dots.json')).json()).filter(d=>d[4].startsWith('dot'));
const R=new T.WebGLRenderer({antialias:false,preserveDrawingBuffer:true}); R.setSize(W,H); R.toneMapping=T.ACESFilmicToneMapping; R.toneMappingExposure=1.05; document.getElementById('gl').appendChild(R.domElement);
const S=new T.Scene(); S.background=new T.Color(0x07040c); S.fog=new T.FogExp2(0x0b0614,.035);
S.environment=new T.PMREMGenerator(R).fromScene(new RoomEnvironment(),.04).texture; S.environmentIntensity=.35;
const cam=new T.PerspectiveCamera(34,W/H,.1,120);
const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),L=(a,b,u)=>a+(b-a)*u,ss=(a,b,x)=>{x=cl((x-a)/(b-a));return x*x*(3-2*x)},eo=x=>1-(1-cl(x))**4,eio=x=>{x=cl(x);return x<.5?8*x**4:1-8*(1-x)**4},back=x=>{x=cl(x)-1;return 1+2.2*x**3+1.2*x*x};
const TL=new T.TextureLoader(),tx=u=>new Promise(r=>TL.load(u,t=>{t.colorSpace=T.SRGBColorSpace;t.anisotropy=8;r(t)}));
const [mapT,jamT,drT,btT,kyT,elT,icoT]=await Promise.all(['tex/map.jpg','tex/jam.jpg','tex/drums.jpg','tex/beats.jpg','tex/keys.jpg','tex/electro.jpg','kliv/app/assets/icon-only.png'].map(tx));
const tun=await Promise.all([...Array(46)].map((_,i)=>tx(`tex/tun${String(i).padStart(2,'0')}.jpg`)));
const stN='blues funk jazz reggae rock hiphop latin house soul metal gospel ankara flamenco country ska afrobeat techno greek dub pop'.split(' ');
const stT=await Promise.all(stN.map(n=>tx(`kliv/brand/styles/${n}.webp`)));
// lights
const k1=new T.PointLight(0x9c6bff,60,30); k1.position.set(-4,3,3); const k2=new T.PointLight(0xff8a3c,34,30); k2.position.set(4,-.5,3.5); const k3=new T.DirectionalLight(0xffffff,.35); k3.position.set(1,4,6); S.add(k1,k2,k3);
// ---- floor: grid + mirror
const FY=-2.55, mirT=new T.WebGLRenderTarget(W/2,H/2), mc=new T.PerspectiveCamera(34,W/H,.1,120);
const fl=new T.Mesh(new T.PlaneGeometry(90,90),new T.ShaderMaterial({transparent:true,uniforms:{m:{value:mirT.texture},p:{value:0},s:{value:0}},
 vertexShader:`varying vec3 w;varying vec4 c;void main(){vec4 q=modelMatrix*vec4(position,1.);w=q.xyz;c=projectionMatrix*viewMatrix*q;gl_Position=c;}`,
 fragmentShader:`uniform sampler2D m;uniform float p,s;varying vec3 w;varying vec4 c;
 float g(float x){float d=fwidth(x),a=abs(fract(x-.5)-.5);return (1.-smoothstep(0.,1.4,a/d))*clamp(.55/(d*9.+.4),0.,1.);}
 void main(){vec2 u=c.xy/c.w*.5+.5;u.y=1.-u.y;vec3 r=vec3(0.);float d=length(w.xz-vec2(0.,0.));
 float bl=.0025+.004*clamp(d*.12,0.,1.);for(int i=-2;i<=2;i++)for(int j=-2;j<=2;j++)r+=texture2D(m,vec2(1.-u.x,u.y)*vec2(-1.,1.)+vec2(1.,0.)+vec2(float(i),float(j)*2.)*bl).rgb;r/=25.;
 float l=max(g(w.x*.9),g((w.z+s)*.9));float fz=exp(-d*.075);
 vec3 col=vec3(.018,.010,.034)+r*.42*exp(-d*.10)+vec3(.36,.18,.85)*l*fz*(.55+.5*p);
 col=mix(col,vec3(.10,.05,.2),smoothstep(10.,40.,d)*.55);gl_FragColor=vec4(col,1.);
 #include <tonemapping_fragment>
 #include <colorspace_fragment>
 }`}));
fl.rotation.x=-Math.PI/2; fl.position.y=FY; S.add(fl);
// horizon + sky glow
const glowTex=(()=>{const c=document.createElement('canvas');c.width=c.height=256;const x=c.getContext('2d'),g=x.createRadialGradient(128,128,0,128,128,128);g.addColorStop(0,'rgba(255,255,255,1)');g.addColorStop(.35,'rgba(255,255,255,.35)');g.addColorStop(1,'rgba(255,255,255,0)');x.fillStyle=g;x.fillRect(0,0,256,256);return new T.CanvasTexture(c)})();
const add=(w,h,col,op)=>{const m=new T.Mesh(new T.PlaneGeometry(w,h),new T.MeshBasicMaterial({map:glowTex,color:col,transparent:true,opacity:op,blending:T.AdditiveBlending,depthWrite:false,fog:false}));return m};
const sky=add(64,26,0x5a2fc0,.30); sky.position.set(0,1.5,-30); S.add(sky);
const hz=new T.Mesh(new T.PlaneGeometry(90,.09),new T.MeshBasicMaterial({color:new T.Color(1.0,.62,1.9),fog:false})); hz.position.set(0,FY+.9,-29); S.add(hz);
// dust
const N=520,pp=new Float32Array(N*3),sd=[];let seed=7;const rnd=()=>(seed=(seed*16807)%2147483647)/2147483647;
for(let i=0;i<N;i++){pp[i*3]=(rnd()-.5)*18;pp[i*3+1]=FY+rnd()*10;pp[i*3+2]=(rnd()-.5)*18-2;sd.push(rnd()*6.28)}
const pg=new T.BufferGeometry();pg.setAttribute('position',new T.BufferAttribute(pp.slice(),3));const dust=new T.Points(pg,new T.PointsMaterial({map:glowTex,size:.07,color:0xc9a6ff,transparent:true,opacity:.7,blending:T.AdditiveBlending,depthWrite:false}));S.add(dust);
// ---- phone
const PH=4,s=PH/956,PW=440*s,rr=(w,h,r)=>{const q=new T.Shape(),x=-w/2,y=-h/2;q.moveTo(x+r,y);q.lineTo(x+w-r,y);q.absarc(x+w-r,y+r,r,-Math.PI/2,0);q.lineTo(x+w,y+h-r);q.absarc(x+w-r,y+h-r,r,0,Math.PI/2);q.lineTo(x+r,y+h);q.absarc(x+r,y+h-r,r,Math.PI/2,Math.PI);q.lineTo(x,y+r);q.absarc(x+r,y+r,r,Math.PI,1.5*Math.PI);return q};
const spin=new T.Group(),roll=new T.Group(),ph=new T.Group();S.add(spin);spin.add(roll);roll.add(ph);
const bz=.055,dep=.15,body=new T.Mesh(new T.ExtrudeGeometry(rr(PW+bz*2,PH+bz*2,.27),{depth:dep,bevelEnabled:true,bevelSize:.035,bevelThickness:.035,bevelSegments:6,curveSegments:24}),new T.MeshPhysicalMaterial({color:0x2a2036,metalness:1,roughness:.42,clearcoat:.35,clearcoatRoughness:.3,envMapIntensity:1.8}));body.position.z=-dep;ph.add(body);
const front=new T.Mesh(new T.ShapeGeometry(rr(PW+bz*2,PH+bz*2,.27),24),new T.MeshBasicMaterial({color:0x040207}));front.position.z=.037;ph.add(front);
const rim=(par,w,h)=>{const q=rr(w,h,.27);q.holes.push(rr(w-.036,h-.036,.255));const m=new T.Mesh(new T.ShapeGeometry(q,24),new T.MeshStandardMaterial({color:0xcdb9f2,metalness:1,roughness:.38,envMapIntensity:1.7,emissive:0x7a5ac0,emissiveIntensity:.42}));m.position.z=.0385;par.add(m)};rim(ph,PW+bz*2,PH+bz*2);
const uvs=(g,w,h)=>{const p=g.attributes.position,u=g.attributes.uv;for(let i=0;i<p.count;i++)u.setXY(i,p.getX(i)/w+.5,p.getY(i)/h+.5);return g};
const scr=(w,h)=>new T.Mesh(uvs(new T.ShapeGeometry(rr(w,h,.215),24),w,h),new T.MeshBasicMaterial({toneMapped:false}));
const ZS=.041,sP=scr(PW,PH),sL=scr(PH,PW);sP.position.z=sL.position.z=ZS;ph.add(sP);const land=new T.Group();land.rotation.z=-Math.PI/2;ph.add(land);land.add(sL);
const glass=new T.Mesh(new T.ShapeGeometry(rr(PW,PH,.215),24),new T.MeshPhysicalMaterial({color:0,roughness:.12,metalness:0,transparent:true,opacity:.06,envMapIntensity:4,clearcoat:1}));glass.position.z=ZS+.003;ph.add(glass);
// back: logo tile and lenses
const ico=new T.Mesh(uvs(new T.ShapeGeometry(rr(.9,.9,.2),12),.9,.9),new T.MeshBasicMaterial({map:icoT}));ico.rotation.y=Math.PI;ico.position.set(0,-.1,-dep-.04);ph.add(ico);
for(const [x,y] of [[.5,1.55],[.5,1.05],[.08,1.3]]){const l=new T.Mesh(new T.CylinderGeometry(.19,.19,.07,32),new T.MeshPhysicalMaterial({color:0x0a0710,metalness:.9,roughness:.1,clearcoat:1}));l.rotation.x=Math.PI/2;l.position.set(x,y,-dep-.05);ph.add(l)}
// second phone, sideways, under the first
const p2=new T.Group();S.add(p2);{const b2=new T.Mesh(new T.ExtrudeGeometry(rr(PH+bz*2,PW+bz*2,.27),{depth:dep,bevelEnabled:true,bevelSize:.035,bevelThickness:.035,bevelSegments:5,curveSegments:20}),body.material);b2.position.z=-dep;const f2=new T.Mesh(new T.ShapeGeometry(rr(PH+bz*2,PW+bz*2,.27),20),front.material);f2.position.z=.037;p2.add(b2,f2);rim(p2,PH+bz*2,PW+bz*2)}
const s2=scr(PH,PW);s2.position.z=ZS;p2.add(s2);
const halo=add(9,9,0x8a4dff,.5);halo.position.z=-1.3;S.add(halo);
// ---- tuner ring
const tr=[0,1,2].map(i=>{const m=new T.Mesh(new T.RingGeometry(.97,1,96),new T.MeshBasicMaterial({color:new T.Color(.35,2.2,1.9),transparent:true,side:2,blending:T.AdditiveBlending,depthWrite:false}));m.position.set(0,(478-300)*s,ZS+.02);ph.add(m);return m});
// ---- map dots that leave the screen
const dg=new T.Group();ph.add(dg);const dTex=(txt,root)=>{const c=document.createElement('canvas');c.width=c.height=128;const x=c.getContext('2d');x.fillStyle=root?'#FF8A33':'#FBEFDF';x.beginPath();x.arc(64,64,60,0,7);x.fill();x.fillStyle='#1b0f12';x.font='700 '+(txt.length>1?58:66)+'px O';x.textAlign='center';x.textBaseline='middle';x.fillText(txt,64,68);const t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;t.anisotropy=8;return t};
await document.fonts.load('700 60px O');const cache={};
const DD=dots.map(d=>{const root=d[4]==='dot r',key=d[0]+root;cache[key]??=dTex(d[0],root);const r=d[3]/2*s*1.06,g=new T.Group();
 const c=new T.Mesh(new T.CylinderGeometry(r,r,.05,36),new T.MeshStandardMaterial({color:root?0xe06a12:0xd9c8b0,roughness:.35,metalness:.1,emissive:root?0xff6a00:0x4a3a2a,emissiveIntensity:root?.5:.15}));c.rotation.x=Math.PI/2;g.add(c);
 const f=new T.Mesh(new T.CircleGeometry(r,36),new T.MeshBasicMaterial({map:cache[key],transparent:true,toneMapped:false}));f.position.z=.027;g.add(f);
 g.position.set((d[1]-220)*s,(478-d[2])*s,ZS);g.userData={x:d[1],y:d[2],root};dg.add(g);return g});
// ---- drums: light on every hit
const PAD={hhc:[152,274,137],hho:[135,116,112],crash:[273,98,153],tomh:[417,107,121],tomm:[557,108,131],ride:[748,119,185],snare:[309,280,144],kick:[488,331,195],toml:[723,296,171]};
const hg=new T.Group();land.add(hg);const HIT=score.D.filter(d=>d[0]>=12&&d[0]<16).map(([b,n,v])=>{const [x,y,w]=PAD[n],cym=/hh|crash|ride/.test(n),col=cym?new T.Color(2.2,1.45,.5):new T.Color(2.4,.5,.55),X=(x-478)*s,Y=(220-y)*s,r=w/2*s;
 const g=new T.Group();g.position.set(X,Y,ZS+.01);const gl=new T.Mesh(new T.PlaneGeometry(r*3,r*3),new T.MeshBasicMaterial({map:glowTex,color:col,transparent:true,blending:T.AdditiveBlending,depthWrite:false}));g.add(gl);
 const rs=[0,1,2].map(()=>{const q=new T.Mesh(new T.RingGeometry(r*.94,r,72),new T.MeshBasicMaterial({color:col,transparent:true,side:2,blending:T.AdditiveBlending,depthWrite:false}));g.add(q);return q});hg.add(g);return{b,v,g,gl,rs,z:cym?.35:1}});
const SN=340,sp=new Float32Array(SN*3),sv=[];for(let i=0;i<SN;i++){const h=HIT[i%HIT.length];sv.push({h,a:rnd()*6.28,e:.4+rnd()*1.9,z:.8+rnd()*2.4})}
const sg=new T.BufferGeometry();sg.setAttribute('position',new T.BufferAttribute(sp,3));const spk=new T.Points(sg,new T.PointsMaterial({map:glowTex,size:.075,color:new T.Color(2.6,.9,.6),transparent:true,blending:T.AdditiveBlending,depthWrite:false}));land.add(spk);
// ---- beat machine: lit steps rise as blocks
const bg=new T.Group();land.add(bg);const ROW=[[135,187,[0,7,10],[.95,.2,.02]],[242,293,[4,12],[.95,.45,.01]],[348,400,[0,2,4,6,8,10,12,14],[.01,.5,.44]]],XS=[112,188,264,340,416,492,568,644];
const CU=[];ROW.forEach(([y1,y2,on,c],ri)=>on.forEach(q=>{const x=XS[q%8],y=q<8?y1:y2,m=new T.Mesh(new T.BoxGeometry(72*s,48*s,1),new T.MeshStandardMaterial({color:new T.Color(...c).multiplyScalar(.8),roughness:.5,metalness:0,envMapIntensity:.5,emissive:new T.Color(...c),emissiveIntensity:.05}));m.position.set((x-478)*s,(220-y)*s,ZS);bg.add(m);CU.push({m,q,ri})}));
const head=new T.Mesh(new T.PlaneGeometry(76*s,270*s),new T.MeshBasicMaterial({color:new T.Color(1,.9,.7),transparent:true,opacity:.13,blending:T.AdditiveBlending,depthWrite:false}));head.position.set(0,(220-268)*s,ZS+.01);bg.add(head);
// ---- styles gallery
const gal=new T.Group();S.add(gal);const GC=[];[[0,10,2.05,3.0,1],[1,10,-1.35,3.0,-1]].forEach(([k,n,y,r,dir])=>{for(let i=0;i<n;i++){const g=new T.Group(),t=stT[(k*10+i)%20];const f=new T.Mesh(uvs(new T.ShapeGeometry(rr(1.8,1.22,.15),10),1.8,1.8),new T.MeshBasicMaterial({map:t,color:new T.Color(2.3,2.3,2.3),side:2}));const e=new T.Mesh(new T.ShapeGeometry(rr(1.86,1.28,.17),10),new T.MeshBasicMaterial({color:new T.Color(.55,.36,1.0),side:2}));e.position.z=-.012;g.add(e,f);gal.add(g);GC.push({g,i,n,y,r,dir,k})}});
// ---- post
const rt=new T.WebGLRenderTarget(W,H,{type:T.HalfFloatType,samples:4}),comp=new EffectComposer(R,rt);comp.addPass(new RenderPass(S,cam));const bloom=new UnrealBloomPass(new T.Vector2(W/2,H/2),.42,.55,.86);comp.addPass(bloom);comp.addPass(new OutputPass());
// ---- words
const txt=[...document.querySelectorAll('.t')];txt.forEach(e=>{const wrap=n=>{[...n.childNodes].forEach(c=>{if(c.nodeType===3){const f=document.createDocumentFragment();c.data.split(/(\s+)/).forEach(w=>{if(/\S/.test(w)){const q=document.createElement('span');q.className='w';q.textContent=w;f.append(q)}else f.append(w)});c.replaceWith(f)}else wrap(c)})};wrap(e)});
const cta=document.getElementById('cta');
// camera keys: beat, pos, look
const K=[[0,[.9,.3,10.4],[0,.72,0]],[3.6,[.35,.35,9.3],[0,.72,0]],[4.6,[-.6,1.1,7.1],[0,.95,0]],[7.4,[.2,1.15,6.4],[0,1.0,0]],[8.5,[1.5,.6,9.8],[0,.75,0]],[9.6,[3.1,.9,9.0],[.1,.75,.3]],[11.5,[4.7,1.2,8.2],[.2,.78,.5]],
[12.4,[.5,1.4,8.4],[0,.75,0]],[13.3,[-.4,1.25,9.2],[0,.75,0]],[14.4,[.2,1.2,12.2],[0,.42,0]],[15.6,[.9,1.4,11.9],[0,.42,0]],[16.4,[-1.6,2.0,9.4],[0,.85,0]],[17.0,[-1.5,2.1,9.6],[0,.85,0]],[18.0,[-.8,1.9,12.2],[0,.42,0]],[19.6,[1.3,1.6,11.9],[0,.42,0]],[20.6,[0,.5,11.6],[0,.72,0]],[23.6,[0,.6,10.6],[0,.72,0]],[24.8,[0,.8,12],[0,.4,0]],[36,[0,.8,11],[0,.4,0]]];
const cr=(a,b,c,d,u)=>.5*((2*b)+(-a+c)*u+(2*a-5*b+4*c-d)*u*u+(-a+3*b-3*c+d)*u**3);
const camAt=b=>{let i=0;while(i<K.length-2&&b>=K[i+1][0])i++;const u=ss(0,1,(b-K[i][0])/(K[i+1][0]-K[i][0])),g=(j,w,q)=>K[cl(j,0,K.length-1)][w][q];return[1,2].map(w=>[0,1,2].map(q=>L(g(i,w,q),g(i+1,w,q),u)))};
const turn=(b,at)=>eio((b-at+.55)/1.1); // one full spin centred on the bar line
window.draw=b=>{ const t=b*B;
 // pulse from the kick
 let pu=0;for(const [q,n,v] of score.D)if(n==='kick'&&b>=q)pu=Math.max(pu,v*Math.exp(-(b-q)*3.2));for(const [q,n,v] of score.H)if(n==='kick'&&b>=q)pu=Math.max(pu,v*Math.exp(-(b-q)*3.2));
 fl.material.uniforms.p.value=pu;fl.material.uniforms.s.value=t*.55;
 const spins=[8,12,16,20].reduce((a,q)=>a+turn(b,q),0);spin.rotation.y=spins*2*Math.PI+Math.sin(t*.7)*.05+(b<4?L(-.42,-.2,ss(0,4,b)):0);
 const r=turn(b,12)-turn(b,20);roll.rotation.z=r*Math.PI/2+(1-r)*Math.sin(t*.9)*.015;
 const sec=b<8?0:b<12?1:b<16?2:b<20?3:4;
 spin.position.set(0,L(-.28,L(.35,1.02,Math.max(ss(13.6,14.5,b)*(1-ss(15.6,16.2,b)),ss(17.0,17.9,b))),r)+Math.sin(t*1.3)*.03,0);spin.rotation.x=L(0,-.30,r)*(1);
 spin.scale.setScalar(L(1,1.02,r)*(1+.008*pu));
 {const a=ss(13.7,14.7,b)*(1-ss(15.5,16,b)),c=ss(17.1,18.1,b)*(1-ss(19.5,20,b)),u=Math.max(a,c);p2.visible=u>.001;s2.material.map=b<16.2?kyT:elT;if(!s2.userData.ok){s2.material.needsUpdate=true;s2.userData.ok=1}p2.position.set((b<16.2?1:-1)*(1-eo(u))*6,-1.22+Math.sin(t*1.1+1)*.03,.25);p2.rotation.set(-.22,(b<16.2?-1:1)*(1-eo(u))*1.2+Math.sin(t*.8)*.05,0)}
 const cE=ss(24,25.2,b);spin.position.y-=cE*.2;spin.rotation.y+=cE*.35*Math.sin(t*.5);
 sP.visible=glass.visible=sec<2||sec===4;land.visible=!sP.visible;
 if(sec===0){const i=cl(Math.floor((b-4.4)/2.5*28),0,45);sP.material.map=tun[i]}else if(sec===1)sP.material.map=mapT;else if(sec===4)sP.material.map=jamT;sL.material.map=sec===2?drT:btT;sP.material.color.setScalar(sec===1?1-.62*ss(8.7,9.3,b)*(1-ss(11.4,11.8,b)):1);sP.material.needsUpdate=!sP.userData.ok;sP.userData.ok=true;sL.material.needsUpdate=!sL.userData.ok;sL.userData.ok=true;
 tr.forEach((m,i)=>{const u=(b-6.9-i*.22)/1.3;m.visible=sec===0&&u>0&&u<1;m.scale.setScalar(.25+eo(u)*1.25);m.material.opacity=(1-u)*.8;m.position.z=ZS+.02+eo(u)*.7*i});
 dg.visible=sec===1;DD.forEach(g=>{const o=g.userData,dl=8.55+o.x/440*.55+o.y/900*.35,u=back((b-dl)/.8)*(1-ss(11.35,11.75,b));let z=u*(o.root?.95:.5);z+=u*Math.sin(t*2.4+o.x*.02+o.y*.01)*.05;g.position.z=ZS+.012+z;g.scale.setScalar(1+.12*u+(o.root?.1*pu*u:0))});
 hg.visible=spk.visible=sec===2;HIT.forEach(h=>{const a=b-h.b;h.g.visible=a>=0&&a<1.5;if(!h.g.visible)return;h.gl.material.opacity=.55*h.v*Math.exp(-a*3.4);h.rs.forEach((q,i)=>{const u=cl(a/(.8+i*.3));q.position.z=eo(u)*(.35+i*.45)*h.z;q.scale.setScalar(1+eo(u)*.28);q.material.opacity=(1-u)*.6*h.v})});
 if(spk.visible){const p=sg.attributes.position;sv.forEach((o,i)=>{const a=(b-o.h.b)*B,u=a/1.1;if(u<0||u>1){p.setXYZ(i,0,0,-9);return}const q=o.h.g.position,f=1-Math.exp(-a*3);p.setXYZ(i,q.x+Math.cos(o.a)*o.e*f*.9,q.y+Math.sin(o.a)*o.e*f*.9-a*a*.9,ZS+o.z*f)});p.needsUpdate=true;spk.material.opacity=.9}
 bg.visible=sec===3;if(bg.visible){const st=(b-16)*4,c=Math.floor(st);CU.forEach(({m,q})=>{const born=back((b-16.35-q*.02)/.5),a=st-q,hit=a>=0?Math.exp(-a*.55):0,h=.02+born*(.18+.95*hit);m.scale.z=h;m.position.z=ZS+h/2;m.material.emissiveIntensity=.06+.42*hit});head.position.x=(XS[((c%8)+8)%8]-478)*s;}
 const gi=ss(19.9,21.2,b);gal.visible=b>19.7;GC.forEach(({g,i,n,y,r,dir,k})=>{const a=i/n*Math.PI*2+dir*(t-11)*.42+k*.3+(1-gi)*dir*1.8,rad=L(9,r,gi);g.position.set(Math.sin(a)*rad,y+Math.sin(t*1.2+i)*.05+(1-gi)*(k?-3:3),Math.cos(a)*rad*1.0-1.3);g.lookAt(0,g.position.y*.6,1.5);g.visible=Math.cos(a)<.62});
 const p=pg.attributes.position;for(let i=0;i<N;i++){p.setXYZ(i,pp[i*3]+Math.sin(t*.4+sd[i])*.3,FY+((pp[i*3+1]-FY+t*.16)%10),pp[i*3+2])}p.needsUpdate=true;
 halo.position.y=spin.position.y;halo.material.opacity=.36+.16*pu;
 const [cp,ck]=camAt(b);cam.position.set(...cp);cam.lookAt(...ck);
 // mirror pass
 fl.visible=false;halo.visible=false;mc.position.set(cp[0],2*FY-cp[1],cp[2]);mc.up.set(0,1,0);mc.lookAt(ck[0],2*FY-ck[1],ck[2]);mc.updateMatrixWorld();R.setRenderTarget(mirT);R.toneMapping=T.NoToneMapping;R.render(S,mc);R.setRenderTarget(null);R.toneMapping=T.ACESFilmicToneMapping;fl.visible=true;halo.visible=true;
 comp.render();
 txt.forEach(e=>{const a=+e.dataset.a,z=+e.dataset.b,on=b>=a&&b<z+.4;e.style.opacity=on?1:0;if(!on)return;[...e.querySelectorAll('.w')].forEach((w,i)=>{const u=eo((b-a-i*.13)/.75),x=ss(z,z+.35,b);w.style.opacity=Math.min(cl((b-a-i*.13)/.3),1-x);w.style.transform=`translateY(${(1-u)*70-x*50}px) scale(${.9+.1*u})`})});
 cta.style.opacity=ss(24,24.7,b);const pop=(id,d)=>{const e=document.querySelector(id),u=back((b-d)/.8);e.style.opacity=cl((b-d)/.35);e.style.transform=`translateY(${(1-u)*90}px)`};if(b>23.9){pop('#cta img',24);pop('#cta h2',24.4);pop('#ch',28);pop('#ft',28.5);[['#m1',25.5],['#m2',27]].forEach(([q,d])=>{const e=document.querySelector(q),u=back((b-d)/.7);e.style.opacity=cl((b-d)/.2);e.style.transform=`scale(${.3+.7*u})`})}
};
R.compile(S,cam);window.ready=true;
