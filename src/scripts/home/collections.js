// FR3/FR32 — owner decision G2 (Option A): collections are fetched from the public read
// service at runtime. The build-embedded seed is FALLBACK ONLY; the store stays authoritative
// and the seed is never written back. Nothing here runs before age confirmation.
const runtime=(()=>{try{return JSON.parse(document.getElementById('runtime').textContent)||{}}catch(e){return{}}})()
const API_BASE=String(runtime.api||'').replace(/\/+$/,'')
const SAME_ORIGIN=runtime.sameOrigin===true
const API_READY=!!API_BASE||SAME_ORIGIN
const endpoint=()=>(API_BASE||location.origin)+'/v1/content'
const COLLECTION_TIMEOUT=Number(runtime.timeout)||1200
const CACHE_KEY='makayla.public.content'
const EMPTY_STATE={sets:'no collections are published yet',links:'no links are published yet',services:'no services are published yet'}
const LABELS={sets:'Gallery',links:'Links',services:'Services'}
let collectionState={sets:'seed',links:'seed',services:'seed'}
let collectionReason=''

function readCache(){try{const raw=localStorage.getItem(CACHE_KEY);if(!raw)return null;const r=JSON.parse(raw);return r&&r.etag&&r.body?r:null}catch(e){return null}}
function writeCache(etag,body){if(!etag)return;try{localStorage.setItem(CACHE_KEY,JSON.stringify({etag:etag,body:body,at:Date.now()}))}catch(e){}}

async function fetchCollections(){
 const cached=readCache(),ctrl=new AbortController(),timer=setTimeout(()=>ctrl.abort(),COLLECTION_TIMEOUT)
 try{
  const headers={Accept:'application/json'}
  if(cached)headers['If-None-Match']=cached.etag
  const res=await fetch(endpoint(),{headers:headers,signal:ctrl.signal,credentials:'omit'})
  if(res.status===304&&cached)return{ok:true,body:cached.body}
  if(!res.ok)return{ok:false,reason:'the service answered '+res.status}
  const body=await res.json()
  writeCache(res.headers.get('ETag'),body)
  return{ok:true,body:body}
 }catch(err){
  return{ok:false,reason:err&&err.name==='AbortError'?'the service did not answer in time':'the service could not be reached'}
 }finally{clearTimeout(timer)}
}

// Links arrive as collection items; the public page reads a platform -> url map.
function applyLinks(list){
 if(!Array.isArray(list))return false
 const next=Object.create(null)
 for(const item of list){
  if(!item||typeof item!=='object')continue
  const name=typeof item.platform==='string'?item.platform.trim():''
  const url=typeof item.url==='string'?item.url.trim():''
  if(!name||!/^https?:\/\//i.test(url))continue // blank hides the link, as on the current site
  next[name]=url
 }
 if(list.length&&!Object.keys(next).length)return false
 for(const key of Object.keys(content.links))delete content.links[key]
 for(const [name,url] of Object.entries(next))Object.defineProperty(content.links,name,{value:url,enumerable:true,writable:true,configurable:true})
 return true
}

// Gallery items must carry a resolvable image URL; an item without one cannot be rendered.
function applyGallery(list){
 if(!Array.isArray(list))return false
 const items=list.filter(it=>it&&typeof it.src==='string'&&it.src.trim()).map((it,i)=>{
  const n=v=>Number.isFinite(Number(v))?Math.min(100,Math.max(0,Number(v))):null
  return{src:it.src.trim(),thumb:(typeof it.thumb==='string'&&it.thumb.trim())||it.src.trim(),
   alt:it.alt?String(it.alt):'',caption:it.caption?String(it.caption):'',
   x:n(it.focus_x)??50,y:n(it.focus_y)??50,
   order:Number.isFinite(Number(it.order))?Number(it.order):i}
 }).sort((a,b)=>a.order-b.order)
 if(!items.length){if(list.length)return false;sets.splice(0);return true}
 content.photos=content.photos||{}
 const ids=items.map((it,i)=>{const id='api-'+i;content.photos[id]={src:it.src,thumb:it.thumb,alt:it.alt,caption:it.caption,x:it.x,y:it.y};return id})
 sets.splice(0,sets.length,{title:'Published work',story:'',theme:sets[0]?sets[0].theme:'forest',visible:true,photos:ids})
 return true
}

async function loadCollections(){
 if(!API_READY){collectionState={sets:'seed',links:'seed',services:'seed'};return}
 const result=await fetchCollections()
 if(!result.ok){
  collectionReason=result.reason
  collectionState={sets:'unavailable',links:'unavailable',services:'unavailable'}
  return
 }
 const payload=result.body&&result.body.data!==undefined?result.body.data:result.body
 if(!payload||typeof payload!=='object'){
  collectionReason='the service returned an unexpected response'
  collectionState={sets:'unavailable',links:'unavailable',services:'unavailable'}
  return
 }
 const keys=[['sets','gallery',applyGallery],['links','links',applyLinks],['services','services',applyServices]]
 for(const [stateKey,payloadKey,apply] of keys){
  const list=payload[payloadKey]
  if(!Array.isArray(list)){collectionState[stateKey]='seed';continue}
  if(!list.length){apply(list);collectionState[stateKey]='empty';continue} // a real empty result is not a failure
  collectionState[stateKey]=apply(list)?'live':'seed'
 }
}

function renderCollectionState(){
 let node=document.getElementById('collectionState')
 if(!node&&$('#site')){
  node=document.createElement('p')
  node.id='collectionState'
  node.className='collectionState'
  node.setAttribute('role','status')
  $('#site').append(node)
 }
 if(!node)return
 const lines=[]
 for(const key of ['sets','links','services']){
  const state=collectionState[key]
  if(state==='empty')lines.push(LABELS[key]+': '+EMPTY_STATE[key]+'.')
  else if(state==='unavailable')lines.push(LABELS[key]+': showing the last published version'+(collectionReason?' — '+collectionReason:'')+'.')
 }
 node.hidden=!lines.length
 node.textContent=lines.join(' ')
}
