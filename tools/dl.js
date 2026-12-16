const https=require('https'),fs=require('fs');
function get(url){return new Promise((res,rej)=>{https.get(url,r=>{if(r.statusCode>=300&&r.statusCode<400){return res(get(r.headers.location));}if(r.statusCode!==200){return rej(new Error(url+' -> '+r.statusCode));}const chunks=[];r.on('data',c=>chunks.push(c));r.on('end',()=>res(Buffer.concat(chunks)));}).on('error',rej);});}
(async()=>{
  const out='D:/DS Bot/worldbox-debug-cn/tools/pkgs';
  fs.mkdirSync(out,{recursive:true});
  for(const [name,url] of [
    ['mono.cecil.0.11.6.nupkg','https://api.nuget.org/v3-flatcontainer/mono.cecil/0.11.6/mono.cecil.0.11.6.nupkg'],
    ['dnlib.4.4.0.nupkg','https://api.nuget.org/v3-flatcontainer/dnlib/4.4.0/dnlib.4.4.0.nupkg'],
  ]){
    try{const b=await get(url);fs.writeFileSync(out+'/'+name,b);console.log(name,b.length);}catch(e){console.log('FAIL',name,e.message);}
  }
})();
