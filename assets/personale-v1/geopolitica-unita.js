(() => {
 'use strict';
 const form = document.querySelector('#geo-search');
 if (!form) return;
 const input = document.querySelector('#geo-query');
 const buttons = [...form.querySelectorAll('[data-theme]')];
 const status = document.querySelector('#geo-status');
 const list = document.querySelector('#geo-results');
 const more = document.querySelector('#geo-more');
 const clear = document.querySelector('#geo-clear');
 const size = 12;
 let theme = 'tutte', limit = size;
 const clean = value => String(value ?? '').normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase().replace(/[^a-z0-9]+/g,' ').trim();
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

 const rows = [...list.children].map(node => {
  const title = node.querySelector('span').textContent;
  const path = node.querySelector('a').getAttribute('href');
  const tags = clean([title,path,node.dataset.search,node.dataset.area].join(' '));
  return {node,area:node.dataset.area,tags,search:tags};
 });
 if (!rows.length) return;
 function render() {
  const tokens = clean(input.value).split(' ').filter(Boolean);
  const hits = rows.filter(row => matchesTheme(row,theme) && tokens.every(term => row.search.includes(term)));
  const visible = new Set(hits.slice(0,limit));
  rows.forEach(row => {row.node.hidden = !visible.has(row);});
  status.textContent = hits.length === 0 ? 'Nessun dossier corrisponde. Prova con altre parole o scegli Tutti.' :
   hits.length === 1 ? '1 dossier' : hits.length + ' dossier' + (hits.length > limit ? ' · mostrati ' + limit : '');
  more.hidden = hits.length <= limit;
  clear.hidden = theme === 'tutte' && !input.value;
  return hits;
 }
 function selectTheme(next) {
  theme = next;
  buttons.forEach(button => button.setAttribute('aria-pressed',String(button.dataset.theme === theme)));
  limit = size;
  render();
 }
 buttons.forEach(button => button.addEventListener('click',() => selectTheme(button.dataset.theme)));
 input.addEventListener('input',() => {limit = size; render();});
 form.addEventListener('submit',event => {event.preventDefault();limit = size;render();});
 clear.addEventListener('click',() => {input.value = ''; input.focus(); selectTheme('tutte');});
 more.addEventListener('click',() => {const old = limit; limit += size; render()[old]?.node.querySelector('a')?.focus();});
 form.hidden = false;
 render();
})();
