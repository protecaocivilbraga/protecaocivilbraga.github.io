/* Service worker "Braga Resiliente": guarda a casca da app para abrir depressa e funcionar sem rede.
   Avisos e previsão (IPMA, Open-Meteo) vão sempre à rede; a app guarda o último resultado no telemóvel. */
const V='braga-v49',CASCA=['./','./index.html','./manifest.webmanifest','./icon-192.png','./icon-512.png','./apple-touch-icon.png','./logos.png','./lang-pt.js','./lang-en.js','./lang-es.js','./lang-fr.js','./lang-de.js','./lang-hi.js','./lang-zh.js','./lang-ne.js','./lang-ur.js','./lang-uk.js','./privacidade.html','./privacidade-i18n.js','./ulpc.json','./bombeiros.json'];
self.addEventListener('install',e=>{e.waitUntil(caches.open(V).then(c=>c.addAll(CASCA)).then(()=>self.skipWaiting()))});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x.startsWith('braga-')&&x!==V).map(x=>caches.delete(x)))).then(()=>self.clients.claim()))});
self.addEventListener('fetch',e=>{
  const r=e.request;if(r.method!=='GET')return;const u=new URL(r.url);
  if(u.origin===location.origin){ // página, ícones e ficheiros de configuração: rede primeiro, cache se estiver offline
    e.respondWith(fetch(r).then(x=>{if(x.ok){const c=x.clone();caches.open(V).then(ch=>ch.put(r,c))}return x}).catch(()=>caches.match(r,{ignoreSearch:true}).then(m=>m||caches.match('./index.html'))))}
  // tudo o resto (IPMA, Open-Meteo): diretamente da rede
});
