const https=require('https');
function get(url){return new Promise((res,rej)=>{https.get(url,{headers:{'User-Agent':'node'}},r=>{if(r.statusCode>=300&&r.statusCode<400){return res(get(r.headers.location));}if(r.statusCode!==200){return rej(new Error(url+' -> '+r.statusCode));}const chunks=[];r.on('data',c=>chunks.push(c));r.on('end',()=>res(Buffer.concat(chunks)));}).on('error',rej);});}
(async()=>{
 for(const pkg of ['UnityPy','attrs','lz4','pyfmodex','texture2ddecoder','Pillow','etcpak','astc-encoder-py','brotli','fmod']){
  try{const j=JSON.parse((await get('https://pypi.org/pypi/'+pkg+'/json')).toString());const v=j.info.version;const files=(j.releases[v]||[]).map(f=>f.filename).filter(n=>/cp312|abi3|py3-none|none-any/i.test(n)).slice(0,4);console.log(pkg,v,'| deps:',(j.info.requires_dist||[]).join(' ; '),'| files:',files.join(', '));}catch(e){console.log(pkg,'ERR',e.message);}
 }
})();
