'use strict'
const content=JSON.parse(document.querySelector('#content').textContent)
const esc=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]))
const themes={
 auto:['From photograph',null],pine:['Evergreen · raspberry',160],
 rose:['Rose · sage',340],tide:['Petrol · copper',195],night:['Midnight · gold',221]
}
// Sample a small grid. Weight colourful pixels, and let neutral photographs fall back to pine.
const measurements=new WeakMap()
async function mini(photo,size=52){
 const [prefix,base64]=(photo.thumb||photo.src).split(',')
 const bytes=Uint8Array.from(atob(base64),c=>c.charCodeAt(0))
 const blob=new Blob([bytes],{type:prefix.slice(5,-7)})
 return createImageBitmap(blob,{resizeWidth:size,resizeHeight:size,resizeQuality:'low'})
}
async function sample(photo){
 if(measurements.has(photo))return measurements.get(photo)
 const task=(async()=>{
  try{
   const img=await mini(photo)
   const cn=document.createElement('canvas')
   cn.width=cn.height=52
   const ctx=cn.getContext('2d')
   ctx.drawImage(img,0,0,52,52)
   img.close()
   const a=ctx.getImageData(0,0,52,52).data,bins=Array(36).fill(0)
   let l=0
   for(let i=0;i<a.length;i+=4){
    const [r,g,b]=[a[i],a[i+1],a[i+2]],v=Math.max(r,g,b),d=v-Math.min(r,g,b)
    l+=(.213*r+.715*g+.072*b)/255
    if(d<20||v<38)continue
    const h=60*(v===r?(g-b)/d:v===g?2+(b-r)/d:4+(r-g)/d)
    bins[Math.round((h+360)/10)%36]+=d
   }
   const scores=bins.map((n,i)=>2*n+bins[(i+35)%36]+bins[(i+1)%36])
   const best=Math.max(...scores)
   return {h:best>1200?scores.indexOf(best)*10:null,l:l/(52*52)}
  }catch{return {h:null,l:.45}}
 })()
 measurements.set(photo,task)
 return task
}
function palette(theme,{h,l}){
 const hue=themes[theme][1]??(h===null?160:(h+180)%360)
 return {hue,opposite:(hue+180)%360,light:Math.round(9+l*9),glow:Math.round(26+l*28)}
}
