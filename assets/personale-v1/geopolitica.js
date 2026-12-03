(() => {
 'use strict';
 const form = document.querySelector('#geo-search');
 if (!form) return;
 const input = document.querySelector('#geo-query');
 const buttons = [...form.querySelectorAll('[data-theme]')];
 const status = document.querySelector('#geo-status');
 const list = document.querySelector('#geo-results');
 const more = document.querySelector('#geo-more');
 const cards = document.querySelector('#geo-latest-cards');
 const size = 8;
 let rows, failed = false, theme = 'tutte', limit = size, timer;
 const clean = value => String(value ?? '').normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase().replace(/[^a-z0-9]+/g,' ').trim();
 const sameOrigin = (value, base) => {
  if (!value) return null;
  try {const url = new URL(value, base); return url.origin === location.origin && /^https?:$/.test(url.protocol) ? url : null;}
  catch {return null;}
 };
 const formatDate = new Intl.DateTimeFormat('it-IT',{dateStyle:'long',timeZone:'Europe/Rome'});
 const matchesTheme = (row, selected) => {
  const has = re => re.test(row.tags);
  switch(selected){
   case 'medio-oriente': return row.area === 'medio-oriente';
   case 'palestina': return has(/\b(palestin[a-z]*|gaza|israel[a-z]*|cisgiordania)\b/);
   case 'balcani': return row.area === 'balcani-macedonia' || has(/\b(balcan[a-z]*|macedoni[a-z]*|kosov[a-z]*|serbia|albania|bosnia|montenegro)\b/);
   case 'europa': return row.area === 'europa' || has(/\b(europa|nato|ue|unione europea)\b/);
   case 'ordine-mondiale': return row.area === 'ordine-mondiale';
   case 'energia': return has(/\b(energi[a-z]*|petroli[a-z]*|carburant[a-z]*|hormuz|mar rosso|suez|bab el mandeb|gasdott[a-z]*|rott[ae])\b/);
   case 'sanzioni': return has(/\b(sanzion[a-z]*|lawfare|diritto internazional[a-z]*|icj|cpi|ofac|corte penale)\b/);
   case 'diaspora': return row.area === 'diaspora-identita' || has(/\b(diaspora|identita|migrazion[a-z]*)\b/);
   default: return true;
  }
 };
 const element = (tag, text, className) => {
  const node = document.createElement(tag);
  if (text) node.textContent = text;
  if (className) node.className = className;
  return node;
 };
 const dateNode = row => {
  const node = element('time',formatDate.format(row.ms)); node.dateTime = row.iso;
  return node;
 };
 function render(){
  const tokens = clean(input.value).split(' ').filter(Boolean);
  list.replaceChildren(); list.hidden = true; more.hidden = true;
  if (failed){status.textContent = 'Non riesco a caricare la ricerca. Puoi aprire l’archivio completo qui sotto.'; return;}
  if (!rows){status.textContent = 'Caricamento dell’archivio…'; return;}
  if (theme === 'tutte' && tokens.length === 0){status.textContent = '';return;}
  const found = rows.filter(row => matchesTheme(row,theme) && tokens.every(term => row.search.includes(term)));
  status.textContent = found.length === 1 ? '1 dossier trovato.' : found.length ? found.length + ' dossier trovati, dal più recente.' : 'Nessun dossier corrisponde. Prova con altre parole o scegli Tutti.';
  for (const row of found.slice(0,limit)){
   const li = element('li');
   const a = element('a',row.title);
   a.href = row.url.pathname; a.append(dateNode(row)); li.append(a); list.append(li);
  }
  list.hidden = !found.length; more.hidden = found.length <= limit;
 }
 async function refreshLatest(){
  const latest = rows.slice(0,3);
  const old = [...cards.querySelectorAll('a')].map(a => new URL(a.href).pathname);
  if (latest.length !== 3 || latest.every((row,index) => row.url.pathname === old[index])) return;
  await Promise.all(latest.map(async row => {
   if (row.cover) return;
   if (row.url.pathname === '/elezioni-israele-2026-eisenkot-netanyahu-governo.html') {row.cover = new URL('/assets/personale-v1/israele.webp',location.href);return;}
   try{
    const response = await fetch(row.url,{signal:AbortSignal.timeout(5500)});
    if (!response.ok) return;
    const doc = new DOMParser().parseFromString(await response.text(),'text/html');
    row.cover = sameOrigin(doc.querySelector('meta[property="og:image"]')?.content,row.url);
   }catch{}
  }));
  cards.replaceChildren(...latest.map(row => {
   const article = element('article',null,'geo-card'), a = element('a'), img = element('img'), copy = element('div');
   a.href = row.url.pathname;
   img.src = row.cover?.pathname || '/assets/img/home-atlante-720.jpg';
   img.alt = ''; img.width = 360; img.height = 210; img.loading = 'lazy'; img.decoding = 'async';
   copy.append(dateNode(row),element('h3',row.title),element('span','Leggi il dossier →','geo-card-link'));
   a.append(img,copy); article.append(a); return article;
  }));
 }
 buttons.forEach(button => button.addEventListener('click',() => {
  theme = button.dataset.theme; limit = size;
  buttons.forEach(b => b.setAttribute('aria-pressed',String(b === button)));
  render();
 }));
 input.addEventListener('input',() => {clearTimeout(timer); timer = setTimeout(() => {limit = size; render();},120);});
 form.addEventListener('submit',event => {event.preventDefault();clearTimeout(timer);limit = size;render();});
 more.addEventListener('click',() => {const old = limit; limit += size; render(); list.children[old]?.querySelector('a')?.focus();});
 form.hidden = false; render();
 (async () => {
  try {
   const url = new URL('/analisi.html',location.href);
   const response = await fetch(url,{signal:AbortSignal.timeout(8000)});
   if (!response.ok) throw new Error('archive');
   const doc = new DOMParser().parseFromString(await response.text(),'text/html');
   const seen = new Set();
   rows = [...doc.querySelectorAll('#archive-results .archive-entry')].flatMap(a => {
    const link = sameOrigin(a.getAttribute('href'),url);
    const iso = a.querySelector('time')?.dateTime;
    const ms = Date.parse(iso);
    const title = a.querySelector('h2')?.textContent.trim();
    if (!link || seen.has(link.pathname) || !title || !Number.isFinite(ms)) return [];
    seen.add(link.pathname);
    const tags = clean([link.pathname,a.dataset.search,a.querySelector('.entry-meta span')?.textContent,title].join(' '));
    return [{url:link,iso,ms,title,area:a.dataset.area,tags,search:clean(tags+' '+(a.querySelector('.entry-copy p')?.textContent || '')),cover:sameOrigin(a.querySelector('img')?.getAttribute('src'),url)}];
   }).sort((a,b) => b.ms - a.ms);
   if (!rows.length) throw new Error('empty archive');
   render(); void refreshLatest();
  } catch {
   failed = true; input.disabled = true; buttons.forEach(button => {button.disabled = true;}); render();
  }
 })();
})();
