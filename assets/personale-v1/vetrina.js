(() => {
 const root=document.querySelector('[data-vetrina]');
 if(!root)return;
 const slides=[...root.querySelectorAll('.vetrina-slide')];
 if(slides.length<2)return;
 const win=root.querySelector('.vetrina-window'), controls=root.querySelector('.vetrina-nav');
 const pause=root.querySelector('[data-vetrina-pause]'), counter=root.querySelector('.vetrina-counter');
 const less=matchMedia('(prefers-reduced-motion: reduce)');
 const pauseIcon=pause.querySelector('.pause-icon'), playIcon=pause.querySelector('.play-icon');
 let index=0, timer, stopped=less.matches,busy=false,hover=false,start=null,swipe=false,queued=0;
 const update=()=>{
  pause.setAttribute('aria-label',stopped?'Avvia la rotazione':'Metti in pausa');
  pauseIcon.hidden=stopped;playIcon.hidden=!stopped;
 };
 const schedule=()=>{
  clearTimeout(timer);
  if(!stopped&&!busy&&!hover&&!document.hidden)timer=setTimeout(()=>move(1),3000);
 };
 const move=async dir=>{
  if(busy)return;
  busy=true;clearTimeout(timer);
  const old=slides[index];index=(index+dir+slides.length)%slides.length;
  const next=slides[index];old.classList.replace('is-visible','is-exiting');old.inert=true;old.setAttribute('aria-hidden','true');
  next.classList.add('is-visible');next.inert=false;next.removeAttribute('aria-hidden');
  counter.textContent=(index+1)+' / '+slides.length;
  if(!less.matches){
   const opt={duration:360,easing:'cubic-bezier(.25,.7,.25,1)'};
   await Promise.allSettled([old.animate([{transform:'translateX(0)'},{transform:'translateX('+(-100*dir)+'%)'}],opt).finished,next.animate([{transform:'translateX('+(100*dir)+'%)'},{transform:'translateX(0)'}],opt).finished]);
  }
  old.classList.remove('is-exiting');busy=false;
  if(queued){const direction=queued;queued=0;void move(direction)}else schedule();
 };
 const stop=()=>{stopped=true;update();schedule()};
 const manual=dir=>{stop();if(busy)queued=dir;else void move(dir)};
 root.querySelector('[data-vetrina-prev]').addEventListener('click',()=>manual(-1));
 root.querySelector('[data-vetrina-next]').addEventListener('click',()=>manual(1));
 pause.addEventListener('click',()=>{stopped=!stopped;update();schedule()});
 root.addEventListener('focusin',event=>{if(!pause.contains(event.target)&&!root.contains(event.relatedTarget))stop()});
 root.addEventListener('keydown',e=>{if(e.key==='ArrowRight'||e.key==='ArrowLeft'){e.preventDefault();manual(e.key==='ArrowRight'?1:-1)}});
 win.addEventListener('mouseenter',()=>{hover=true;schedule()});win.addEventListener('mouseleave',()=>{hover=false;schedule()});
 win.addEventListener('pointerdown',e=>{if(e.pointerType==='touch'||e.pointerType==='pen'){start={x:e.clientX,y:e.clientY};swipe=false}});
 win.addEventListener('pointercancel',()=>{start=null;swipe=false});
 win.addEventListener('pointerup',e=>{if(!start)return;const dx=e.clientX-start.x,dy=e.clientY-start.y;start=null;if(Math.abs(dx)>45&&Math.abs(dx)>Math.abs(dy)*1.25){swipe=true;manual(dx<0?1:-1);setTimeout(()=>{swipe=false},400)}});
 win.addEventListener('click',e=>{if(swipe){e.preventDefault();swipe=false}},true);
 document.addEventListener('visibilitychange',schedule);
 less.addEventListener('change',()=>{if(less.matches)stop()});
 controls.hidden=false;update();schedule();
})();
