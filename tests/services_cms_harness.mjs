// Story 6.3 full-stack harness: the REAL built Worker in front of a deterministic
// PostgREST fixture, plus static serving of a build, on one loopback port.
// Nothing leaves the machine: every provider call the Worker makes is answered here.
//   node services_cms_harness.mjs <worker bundle> <dist dir> <port>
// Control route (local only): POST /__fixture/revoke marks every session revoked.
import {createServer} from 'node:http';
import {readFile} from 'node:fs/promises';
import {join,extname} from 'node:path';

const [bundle,dist,portArg]=process.argv.slice(2);
const port=Number(portArg);
const worker=(await import(new URL('file://'+bundle).href)).default;
const ENV={SUPABASE_URL:'https://fixture.invalid',SUPABASE_SERVICE_KEY:'local',BOOKING_TOKEN_SECRET:'local',
  NTFY_TOPIC:'local',NTFY_SECRET:'local',PUBLIC_API_BASE:'http://127.0.0.1:'+port,ENVIRONMENT:'local',
  STUDIO_OPERATOR_EMAILS:'owner@example.test'};

// Deterministic store: one current row per slug, sessions revocable, retired ids stay retired.
const collections={gallery:new Map(),links:new Map(),services:new Map()};
const keys=new Map(),sessions=new Map();
let revoked=false;
globalThis.fetch=async(input,init={})=>{
  const url=new URL(input),path=url.pathname;
  if(path==='/auth/v1/otp')return Response.json({});
  if(path==='/auth/v1/verify')return Response.json({access_token:'fixture-provider-token'});
  if(path==='/rest/v1/studio_session'){
    if(init.method==='POST'){
      const row=JSON.parse(init.body);
      sessions.set(row.token_hash,{email:row.email,expires_at:row.expires_at,revoked_at:null});
      return new Response(null,{status:201});
    }
    const wanted=String(url.searchParams.get('token_hash')||'').replace(/^eq\./,'');
    const rows=[...sessions.entries()].filter(([hash])=>hash===wanted&&!revoked);
    return Response.json(rows.map(([,s])=>({email:s.email,expires_at:s.expires_at,revoked_at:s.revoked_at})));
  }
  if(path==='/rest/v1/studio_user')return Response.json([]);
  const managed='managed-20202020-2020-4020-8020-202020202020';
  if(path==='/rest/v1/gallery_media')return Response.json([{ref:'fixture-photo',public_src:'https://media.fixture.invalid/photo.webp'},{ref:managed,public_src:''}]);
  if(path==='/storage/v1/object/authenticated/gallery-managed/'+managed+'.webp'){
    if(init.headers?.authorization!=='Bearer local')return new Response(null,{status:401});
    return new Response(Buffer.from('UklGRjIAAABXRUJQVlA4ICYAAABwAQCdASoQAAwAAUAmJaACdAFAAAD+8BuLHX/xDn9bf9ymsQAAAA==','base64'),{headers:{'content-type':'image/webp'}});
  }
  const current=path.match(/^\/rest\/v1\/(gallery|links|services)_current$/);
  if(current)return Response.json([...collections[current[1]].values()]);
  const write=path.match(/^\/rest\/v1\/rpc\/(gallery|links|services)_write$/);
  if(write){
    const kind=write[1],history=collections[kind];
    const p=JSON.parse(init.body),old=history.get(p.p_slug);
    const key=JSON.stringify([kind,p.p_principal,p.p_key]);
    const prior=keys.get(key);
    if(prior)return Response.json(prior.fingerprint===p.p_fingerprint?prior.result:{conflict:true});
    // Migration 007 contract: any slug with history (removed included) refuses a create.
    if(p.p_revision!==(old?.revision||0)||(p.p_action==='create'&&old))return Response.json({conflict:true});
    const fields=p.p_fields||old.fields;
    const row={slug:p.p_slug,revision:p.p_revision+1,fields,
      published_fields:p.p_action==='publish'?fields:p.p_action==='remove'?null:old?.published_fields||null,
      removed:p.p_action==='remove'};
    history.set(p.p_slug,row);
    keys.set(key,{fingerprint:p.p_fingerprint,result:row});
    return Response.json(row);
  }
  throw Error('Unexpected fixture route: '+path);
};

const MIME={'.html':'text/html; charset=utf-8','.js':'text/javascript','.css':'text/css',
  '.json':'application/json','.png':'image/png','.webp':'image/webp','.woff2':'font/woff2',
  '.svg':'image/svg+xml','.txt':'text/plain'};
const readBody=async req=>{
  const chunks=[];
  for await(const c of req)chunks.push(c);
  const b=Buffer.concat(chunks);
  return b.length?b.toString('utf8'):undefined;
};

createServer(async(req,res)=>{
  const url=new URL(req.url,'http://127.0.0.1');
  if(req.method==='POST'&&url.pathname==='/__fixture/revoke'){revoked=true;res.writeHead(204);res.end();return}
  if(url.pathname.startsWith('/v1/')){
    const headers={...req.headers};
    for(const k of ['host','connection','content-length','keep-alive'])delete headers[k];
    const body=['GET','HEAD'].includes(req.method)?undefined:await readBody(req);
    const response=await worker.fetch(new Request('http://127.0.0.1'+url.pathname+url.search,
      {method:req.method,headers,body}),ENV);
    res.writeHead(response.status,Object.fromEntries(response.headers));
    res.end(Buffer.from(await response.arrayBuffer()));
    return;
  }
  try{
    const file=join(dist,decodeURIComponent(url.pathname==='/'?'/index.html':url.pathname));
    if(!file.startsWith(dist)){res.writeHead(403);res.end();return}
    const body=await readFile(file);
    res.writeHead(200,{'content-type':MIME[extname(file)]||'application/octet-stream'});
    res.end(body);
  }catch{res.writeHead(404);res.end('not found')}
}).listen(port,'127.0.0.1',()=>console.log('harness ready on '+port));
