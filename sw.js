const C="ph-v2",SHELL=["./","index.html","data.js","data_extra.js","manifest.webmanifest","icon.svg"];
self.addEventListener("install",e=>{e.waitUntil(caches.open(C).then(c=>c.addAll(SHELL)).then(()=>self.skipWaiting()))});
self.addEventListener("activate",e=>{e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x!=C).map(x=>caches.delete(x)))).then(()=>self.clients.claim()))});
self.addEventListener("fetch",e=>{
 if(e.request.method!="GET")return;
 const u=new URL(e.request.url),same=u.origin==location.origin,img=u.hostname=="upload.wikimedia.org";
 if(!same&&!img)return;
 e.respondWith(img?caches.match(e.request).then(m=>m||fetch(e.request).then(r=>{caches.open(C).then(c=>c.put(e.request,r.clone()));return r}))
  :fetch(e.request).then(r=>{if(r.ok)caches.open(C).then(c=>c.put(e.request,r.clone()));return r}).catch(()=>caches.match(e.request,{ignoreSearch:true})));
});
