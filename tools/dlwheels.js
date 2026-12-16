const https=require('https'),fs=require('fs'),path=require('path');
function get(url){return new Promise((res,rej)=>{https.get(url,{headers:{'User-Agent':'node'}},r=>{if(r.statusCode>=300&&r.statusCode<400){return res(get(r.headers.location));}if(r.statusCode!==200){return rej(new Error(url+' -> '+r.statusCode));}const chunks=[];r.on('data',c=>chunks.push(c));r.on('end',()=>res(Buffer.concat(chunks)));}).on('error',rej);});}
const out='D:/DS Bot/worldbox-debug-cn/tools/wheels';fs.mkdirSync(out,{recursive:true});
const pkgs=['UnityPy','lz4','Pillow','texture2ddecoder','etcpak','astc-encoder-py','brotli','fmod_toolkit','fsspec','attrs','tpk_ar'];
(async()=>{
 for(const pkg of pkgs){
  try{
   const j=JSON.parse((await get('https://pypi.org/pypi/'+pkg+'/json')).toString());const v=j.info.version;
   const files=j.releases[v]||[];
   let cand=files.filter(f=>/cp312-cp312-win_amd64|cp312-abi3-win_amd64|abi3-win_amd64|py3-none-any|py2.py3-none-any/i.test(f.filename));
   if(!cand.length){cand=files.filter(f=>/win_amd64/i.test(f.filename));}
   if(!cand.length){console.log(pkg,v,'NO WIN WHEEL; files:',files.map(f=>f.filename).slice(0,6).join(', '));continue;}
   const f=cand[0];const b=await get(f.url);fs.writeFileSync(path.join(out,f.filename),b);console.log('OK',f.filename,b.length);
  }catch(e){console.log(pkg,'ERR',e.message);}
 }
})();
