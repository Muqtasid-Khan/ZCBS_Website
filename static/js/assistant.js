(function(){
"use strict";
var $=function(s){return document.querySelector(s)},mascot=$("#zva-mascot"),btn=$("#zva-launch"),panel=$("#zva-panel"),cv=$("#zva-fx"),cx=cv.getContext("2d");
var rm=matchMedia("(prefers-reduced-motion: reduce)"),small=matchMedia("(max-width:575px)");
var W,H,dpr,open=false,busy=false,emit=false,raf=0,prev=0,parts=[],dir={x:0,y:-1};
var low=(navigator.hardwareConcurrency||8)<=4;
var root=$("#zva"),mounted=false;

/* The Zapier chatbot is loaded on first hover, touch, focus or click, never on page load, and then stays mounted so the conversation survives closing the panel. */
function mount(){
 if(mounted)return;mounted=true;
 var id=root&&root.getAttribute("data-chatbot-id"),host=$("#zva-mount");
 if(!id||!host)return;
 if(!customElements.get("zapier-interfaces-chatbot-embed")){
  var sc=document.createElement("script");sc.type="module";sc.async=true;
  sc.src="https://interfaces.zapier.com/assets/web-components/zapier-interfaces/zapier-interfaces.esm.js";document.head.appendChild(sc);
 }
 var el=document.createElement("zapier-interfaces-chatbot-embed");
 el.setAttribute("is-popup","false");el.setAttribute("chatbot-id",id);el.setAttribute("height","100%");el.setAttribute("width","100%");
 el.style.cssText="display:block;width:100%;height:100%";
 host.textContent="";host.classList.add("zva-live");host.appendChild(el);
}

function size(){dpr=Math.min(devicePixelRatio||1,2);W=innerWidth;H=innerHeight;cv.width=W*dpr;cv.height=H*dpr;cx.setTransform(dpr,0,0,dpr,0,0)}
size();addEventListener("resize",size);

/* one pre-rendered glow sprite keeps particles cheap */
var sp=document.createElement("canvas");sp.width=sp.height=32;
(function(){var c=sp.getContext("2d"),g=c.createRadialGradient(16,16,0,16,16,16);g.addColorStop(0,"rgba(255,246,208,1)");g.addColorStop(.35,"rgba(226,186,95,.7)");g.addColorStop(1,"rgba(201,162,75,0)");c.fillStyle=g;c.fillRect(0,0,32,32)})();

function kick(){if(!raf)raf=requestAnimationFrame(tick)}
/* particles leave from the robot's boots: the side opposite its direction of travel */
function spawn(){
 var r=mascot.getBoundingClientRect(),x=r.left+r.width/2-dir.x*50,y=r.top+r.height/2-dir.y*50;
 for(var i=0;i<(low?2:3);i++){if(parts.length>=70)break;
  var v=70+Math.random()*130;
  parts.push({x:x+(Math.random()-.5)*14,y:y+(Math.random()-.5)*14,vx:-dir.x*v+(Math.random()-.5)*70,vy:-dir.y*v+(Math.random()-.5)*70,s:1.6+Math.random()*3.4,l:0,L:550+Math.random()*450});}
}
function tick(t){
 raf=0;var dt=Math.min(.05,(t-(prev||t))/1e3);prev=t;
 cx.clearRect(0,0,W,H);cx.globalCompositeOperation="lighter";
 if(emit)spawn();
 for(var i=parts.length-1;i>=0;i--){
  var p=parts[i];p.l+=dt*1e3;if(p.l>p.L){parts.splice(i,1);continue}
  p.x+=p.vx*dt;p.y+=p.vy*dt;p.vx*=.985;p.vy*=.985;
  var a=1-p.l/p.L,r=p.s*(.6+a)*3;cx.globalAlpha=a;cx.drawImage(sp,p.x-r,p.y-r,r*2,r*2);
 }
 cx.globalAlpha=1;
 if(emit||parts.length)kick();else cx.clearRect(0,0,W,H);
}

function burst(x,y){
 var n=low?34:56;
 for(var i=0;i<n;i++){var a=Math.random()*6.283,v=150+Math.random()*320;
  parts.push({x:x,y:y,vx:Math.cos(a)*v,vy:Math.sin(a)*v,s:1.8+Math.random()*3.6,l:0,L:600+Math.random()*500});}
 kick();
 var ring=$("#zva-ring"),fl=$("#zva-flash");
 ring.style.left=x+"px";ring.style.top=y+"px";fl.style.setProperty("--fx",x+"px");fl.style.setProperty("--fy",y+"px");
 ring.animate([{transform:"scale(1)",opacity:.95},{transform:"scale(16)",opacity:0}],{duration:700,easing:"cubic-bezier(.1,.7,.3,1)"});
 fl.animate([{opacity:0},{opacity:1,offset:.25},{opacity:0}],{duration:460,easing:"ease-out"});
}

function openPanel(){
 if(open)return;open=true;panel.classList.add("on");btn.setAttribute("aria-expanded","true");btn.setAttribute("aria-label","Close ZCBS Virtual Assistant");
 mascot.classList.add("gone");panel.focus({preventScroll:true});         /* the robot leaves while the chat is open */
}
function closePanel(){
 if(!open)return;open=false;panel.classList.remove("on");btn.setAttribute("aria-expanded","false");btn.setAttribute("aria-label","Open ZCBS Virtual Assistant");
 mascot.classList.remove("gone");
 if(!rm.matches&&mascot.animate)mascot.animate([{transform:"scale(.2)",opacity:0},{transform:"scale(1.15)",opacity:1,offset:.6},{transform:"scale(1)",opacity:1}],{duration:420,easing:"cubic-bezier(.2,.9,.3,1.2)"});
 btn.focus({preventScroll:true});
}

/* squash, rocket up, shooting star down, hover, wind-up, lunge at the viewer, burst, chat opens, robot gone */
function toggle(){
 mount();
 if(busy)return;
 if(open){closePanel();return}
 if(rm.matches||!mascot.animate){openPanel();return}
 busy=true;
 var r=mascot.getBoundingClientRect(),x0=r.left+r.width/2,y0=r.top+r.height/2;
 var bx=W/2,by=H*(small.matches?.4:.42),tx=bx-x0,ty=by-y0;   /* hover point, centred in front of the visitor */
 var sx=tx+W*.3,sy=-140-y0;                                    /* the star enters above the screen, to the right */
 var vx=tx-sx,vy=ty-sy,vl=Math.hypot(vx,vy),th=Math.atan2(vy,vx)*180/Math.PI+90;
 var T=function(x,y,rot,a,b){return "translate("+x+"px,"+y+"px) rotate("+rot+"deg) scale("+a+","+b+")"};
 var all=[];
 function run(frames,o){var an=mascot.animate(frames,Object.assign({fill:"forwards"},o));all.push(an);return an.finished}
 function end(){mascot.classList.add("gone");all.forEach(function(an){an.cancel()});mascot.classList.remove("fly");emit=false;busy=false;openPanel()}
 var safety=setTimeout(end,3300);                              /* if animation stalls, the chat still opens */
 mascot.classList.add("fly");
 run([{transform:T(0,0,0,1,1)},{transform:T(0,6,0,1.1,.88)}],{duration:120,easing:"ease-out"})
 .then(function(){dir={x:0,y:-1};emit=true;kick();
  return run([{transform:T(0,6,0,1.1,.88)},{transform:T(0,-y0-150,0,.85,1.3)}],{duration:480,easing:"cubic-bezier(.55,0,1,.6)"})})
 .then(function(){dir={x:vx/vl,y:vy/vl};
  return run([{transform:T(sx,sy,th,.9,1.25),offset:0,easing:"cubic-bezier(.2,.5,.3,1)"},{transform:T(tx,ty,th,1,1.12),offset:.74,easing:"ease-out"},{transform:T(tx,ty,0,1.35,1.35),offset:1}],{duration:640})})
 .then(function(){emit=false;mascot.classList.remove("fly");
  return run([{transform:T(tx,ty,0,1.35,1.35)},{transform:T(tx,ty-10,0,1.4,1.4)},{transform:T(tx,ty,0,1.35,1.35)}],{duration:480,easing:"ease-in-out"})})
 .then(function(){return run([{transform:T(tx,ty,0,1.35,1.35)},{transform:T(tx,ty,0,1.18,1.18)}],{duration:140,easing:"ease-out"})})
 .then(function(){return run([{transform:T(tx,ty,0,1.18,1.18),opacity:1},{transform:T(tx,ty,0,3.8,3.8),opacity:0}],{duration:240,easing:"cubic-bezier(.6,0,1,.5)"})})
 .then(function(){burst(bx,by);clearTimeout(safety);end()},function(){clearTimeout(safety);end()});
}

["pointerenter","focus","touchstart"].forEach(function(ev){btn.addEventListener(ev,mount,{passive:true,once:true})});
btn.addEventListener("click",toggle);
$("#zva-close").addEventListener("click",closePanel);
addEventListener("keydown",function(e){if(e.key==="Escape")closePanel()});
})();
