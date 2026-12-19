(()=>{'use strict';
const q=s=>document.querySelector(s),menu=q('.menu'),nav=q('#nav'),spot=q('.spotlight'),controls=q('.controls'),pause=q('#pause'),pic=q('#lead-img'),media=q('#media-link'),status=q('#slide-status'),motion=matchMedia('(prefers-reduced-motion: reduce)');
const sources={
'/israele-eisenkot-fiducia-58-voti-2026.html':'Medio Oriente',
'/israele-crimini-di-guerra-libano-rapporto-onu-2026.html':'Medio Oriente',
'/elezioni-israele-2026-eisenkot-netanyahu-governo.html':'Medio Oriente',
'/midterm-usa-2026-trump-congresso-iran-netanyahu.html':'Ordine mondiale'
};
const localAsset=href=>{try{const u=new URL(href,location.href);return u.origin===location.origin&&u.pathname.startsWith('/assets/')?u.pathname:null}catch{return null}};
const g20='/g20-miami-2026-prima-giornata.html';
const d=[...document.querySelectorAll('.vetrina-track .vetrina-slide')].map(slide=>{
 const a=slide.querySelector('.vetrina-card'),title=a.querySelector('h2').textContent.trim(),t=a.querySelector('time'),href=a.getAttribute('href');
 const asset=localAsset(a.querySelector('img')?.getAttribute('src'))||'/assets/img/home-atlante-720.jpg';
 const curated=Object.hasOwn(sources,href);
 return {href,title,date:t.textContent.trim(),iso:t.dateTime,topic:curated?sources[href]:href===g20?'Ordine mondiale':'Geopolitica',image:curated?'/assets/home-editoriale/'+href.slice(1,-5)+'.webp':asset,asset};
});
menu.hidden=false;document.body.classList.add('menu-enabled');
const close=()=>{nav.classList.remove('open');menu.setAttribute('aria-expanded','false')};
menu.onclick=()=>{let open=nav.classList.toggle('open');menu.setAttribute('aria-expanded',String(open))};
document.addEventListener('keydown',e=>{if(e.key==='Escape'&&nav.classList.contains('open')){close();menu.focus()}});
document.addEventListener('click',e=>{if(!nav.contains(e.target)&&!menu.contains(e.target))close()});nav.addEventListener('click',e=>{if(e.target.closest('a'))close()});
const dots=[...controls.querySelectorAll('[data-slide]')];
let index=0,stopped=motion.matches,timer,pointer=false,focus=false,visible=true,start=null;
const number=i=>String(i+1).padStart(2,'0');
function image(i){
 media.classList.remove('no-image');media.querySelector('.image-fallback')?.remove();pic.hidden=false;
 pic.dataset.fallback=d[i].asset;
 pic.src=d[i].image;
 pic.alt=d[i].href===g20?'La foto del vertice G20 a Miami':'Copertina: '+d[i].title;
}
pic.addEventListener('error',()=>{
 let fallback=pic.dataset.fallback;
 if(fallback&&pic.getAttribute('src')!==fallback){pic.src=fallback;return}
 pic.hidden=true;media.classList.add('no-image');
 if(!media.querySelector('.image-fallback')){let mark=document.createElement('span');mark.className='image-fallback';mark.textContent='EA';media.append(mark)}
});
function show(i,user=false){index=(i+d.length)%d.length;let s=d[index];q('#counter').textContent=number(index);q('#topic').textContent=s.topic;q('#article-date').textContent=s.date;q('#article-date').dateTime=s.iso;for(let el of [q('#title-link'),q('#read'),media])el.href=s.href;q('#title-link').textContent=s.title;q('#credit').hidden=s.href!==g20;dots.forEach((b,j)=>b.setAttribute('aria-current',String(j===index)));image(index);if(user)status.textContent='Dossier '+(index+1)+' di 5: '+s.title;schedule()}
function schedule(){clearTimeout(timer);if(!stopped&&!pointer&&!focus&&!document.hidden&&visible)timer=setTimeout(()=>show(index+1),9000)}
function updatePause(){pause.textContent=stopped?'▷':'Ⅱ';let l=stopped?'Avvia la rotazione':'Metti in pausa la rotazione';pause.title=l;pause.setAttribute('aria-label',l);schedule()}
q('#prev').onclick=()=>show(index-1,true);q('#next').onclick=()=>show(index+1,true);pause.onclick=()=>{stopped=!stopped;updatePause()};
dots.forEach((b,i)=>b.onclick=()=>show(i,true));spot.addEventListener('mouseenter',()=>{pointer=true;schedule()});spot.addEventListener('mouseleave',()=>{pointer=false;schedule()});
spot.addEventListener('focusin',()=>{focus=true;schedule()});spot.addEventListener('focusout',e=>{focus=spot.contains(e.relatedTarget);schedule()});
spot.addEventListener('keydown',e=>{if(e.key==='ArrowRight'||e.key==='ArrowLeft'){e.preventDefault();show(index+(e.key==='ArrowRight'?1:-1),true)}});
media.addEventListener('touchstart',e=>{start=e.touches[0].clientX},{passive:true});
media.addEventListener('touchend',e=>{if(start!==null){const dx=e.changedTouches[0].clientX-start;if(Math.abs(dx)>50)show(index+(dx<0?1:-1),true);start=null}},{passive:true});
document.addEventListener('visibilitychange',schedule);motion.addEventListener('change',()=>{stopped=motion.matches;updatePause()});if('IntersectionObserver' in window)new IntersectionObserver(([entry])=>{visible=entry.isIntersecting;schedule()}).observe(spot);
if(d.length===5){
 q('.vetrina-fallback').hidden=true;q('.lead').hidden=false;q('.counter').hidden=false;
 controls.hidden=false;show(0);updatePause();
}
const f=q('#search'),inp=q('#query'),res=q('#results'),sstat=q('#search-status');
const clean=x=>x.normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase().replace(/[^a-z0-9]+/g,' ').trim();

const catalog=new URL('/analisi.html',location.href);
let pending=null,queryId=0;
function loadArchive(){
 if(!pending) pending=fetch(catalog,{signal:AbortSignal.timeout(8000)}).then(r=>{
  if(!r.ok)throw Error('archive '+r.status);return r.text()
 }).then(markup=>{
  const doc=new DOMParser().parseFromString(markup,'text/html'),seen=new Set(),entries=[];
  for(const a of doc.querySelectorAll('#archive-results .archive-entry')){
   let u;try{u=new URL(a.getAttribute('href'),catalog)}catch{continue}
   const title=a.querySelector('h2')?.textContent.trim(),t=a.querySelector('time'),iso=t?.dateTime,
     timestamp=Date.parse(iso);
   if(u.origin!==catalog.origin||!/^\/[a-z0-9-]+\.html$/.test(u.pathname)||!title||!Number.isFinite(timestamp)||seen.has(u.pathname))continue;
   seen.add(u.pathname);
   entries.push({href:u.pathname,title,date:t.textContent.trim().split(' · ')[0],iso,timestamp,
     search:clean([title,u.pathname,a.dataset.search,a.dataset.area,a.querySelector('.entry-copy p')?.textContent].join(' '))});
  }
  if(!entries.length)throw Error('no archive entries');
  return entries.sort((a,b)=>b.timestamp-a.timestamp);
 }).catch(e=>{pending=null;throw e});
 return pending;
}
async function search(){
 const serial=++queryId,query=clean(inp.value);
 res.replaceChildren();if(!query){sstat.textContent='';return}
 sstat.textContent='Caricamento dell’archivio…';
 let rows;
 try{rows=await loadArchive()}catch{if(serial===queryId)sstat.textContent='La ricerca non si è caricata. Puoi aprire l’archivio completo dal collegamento qui sopra.';return}
 if(serial!==queryId)return;
 const found=rows.filter(x=>query.split(' ').every(k=>x.search.includes(k)));
 sstat.textContent=found.length===1?'1 dossier trovato.':found.length===0?'Nessun dossier corrisponde. Prova con altre parole.':found.length+' dossier trovati'+(found.length>10?', primi 10 mostrati.':'.');
 for(const x of found.slice(0,10)){const li=document.createElement('li'),a=document.createElement('a'),t=document.createElement('time');a.href=x.href;a.textContent=x.title;t.dateTime=x.iso;t.textContent=x.date;a.append(t);li.append(a);res.append(li)}
}
f.hidden=false;f.addEventListener('submit',e=>{e.preventDefault();search()});inp.addEventListener('input',search);
})();

;(() => {
  if (document.querySelector('script[src^="/assets/personale-v1/ritmo.js"]')) return;
  const node=document.createElement('script');
  node.src='/assets/personale-v1/ritmo.js?v=20261219';
  document.head.appendChild(node);
})();
