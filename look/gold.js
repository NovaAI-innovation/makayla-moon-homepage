// Build a rounded relief from vector outlines. All distances in design units.
function carve(source,n){
 const s=n/320
 const canvas=document.createElement('canvas')
 canvas.width=canvas.height=n
 const ctx=canvas.getContext('2d',{willReadFrequently:true})
 ctx.scale(s,s)
 const root=new DOMParser().parseFromString(source,'image/svg+xml')
 function draw(el){
  ctx.save()
  if(el.hasAttribute('transform'))ctx.transform(-1,0,0,1,320,0)
  switch(el.localName){
   case 'use':draw(root.getElementById(el.getAttribute('href').slice(1)));break
   case 'path':ctx.fill(new Path2D(el.getAttribute('d')),el.getAttribute('fill-rule')||'nonzero');break
   case 'circle':ctx.beginPath();ctx.arc(+el.getAttribute('cx'),+el.getAttribute('cy'),+el.getAttribute('r'),0,2*Math.PI);ctx.fill();break
   case 'g':case 'svg':for(const child of el.children)draw(child)
  }
  ctx.restore()
 }
 draw(root.documentElement)
 const pixels=ctx.getImageData(0,0,n,n),rgba=pixels.data
 const field=new Float32Array(n*n),tmp=new Float32Array(n*n)
 for(let i=0;i<field.length;i++)field[i]=rgba[i*4+3]>127?1e8:0
 const z=new Float64Array(n+1),v=new Int32Array(n)
 function pass(a,b){
  for(let y=0;y<n;y++){
   const o=y*n
   let k=0
   z[0]=-Infinity;z[1]=Infinity;v[0]=0
   for(let q=1;q<n;q++){
    let t
    while(true){
     const p=v[k]
     t=((a[o+q]+q*q)-(a[o+p]+p*p))/(2*(q-p))
     if(t>z[k])break
     k--
    }
    k++;v[k]=q;z[k]=t;z[k+1]=Infinity
   }
   k=0
   for(let q=0;q<n;q++){
    while(z[k+1]<q)k++
    const p=v[k]
    b[n*q+y]=(q-p)*(q-p)+a[o+p]
   }
  }
 }
 pass(field,tmp);pass(tmp,field)
 for(let i=0;i<field.length;i++){
  const d=Math.max(0,(Math.sqrt(field[i])-.38)/s)
  field[i]=d>0?1.5+1.6*(1-Math.exp(-d/1.15))+.3*Math.min(2.4,d)+3.9*(1-Math.exp(-d/9))+.12*Math.exp(-(((d-2.22)/.32)**2)):0
 }
 // Soft polishing along each tool path.
 function blur(a,b,r){
  for(let y=0;y<n;y++){
   const o=y*n
   let sum=0
   for(let q=-r;q<n;q++){
    if(q+r<n)sum+=a[o+q+r]
    if(q>r)sum-=a[o+q-r-1]
    if(q>=0)b[n*q+y]=sum/(2*r+1)
   }
  }
 }
 for(let i=0;i<4;i++){const r=Math.max(1,Math.round(.53*s));blur(field,tmp,r);blur(tmp,field,r)}
 let seed=1021
 function random(){seed=(Math.imul(1664525,seed)+1013904223)>>>0;return seed/4294967296}
 const gauss=t=>Math.exp(-t*t)
 const ramp=[[35,15,6],[82,40,12],[142,86,34],[181,125,60],[210,161,93],[233,191,122],[246,215,156],[255,234,190],[255,249,219],[255,255,249]]
 for(let y=2;y<n-2;y++)for(let x=2;x<n-2;x++){
  const i=y*n+x, j=i*4, h=field[i]
  const wall=Math.max(field[i-n],field[i-Math.round(2.35*s)*n],field[i-Math.round(1.25*s)*n])
  if(!rgba[j+3]&&!(wall>1.7))continue
  const u=x/n,w=y/n
  let a=(field[i-1]-field[i+1])*s/2
  let b=(field[i-n]-field[i+n])*s/2
  const grain=(random()+random()-1)
  a+=.005*grain;b+=.008*grain
  const inv=1/(a*a+b*b+1)
  const rx=2*a*inv,ry=2*b*inv,rz=2*inv-1
  const dx=rx+.56*(u-.5),dy=ry+.52*(w-.5)
  const q=dy+.47*dx+.12*Math.sin(5*dx+1)+.15*(1-rz)
  let light=.30+.11*rz-.115*ry-.08*rx
  light+=.5*gauss((q+.43)/.26)+.32*gauss((q-.43)/.15)
  light-=.24*gauss((q-.07)/.12)
  light+=.44*gauss((q-.21)/.048)+.24*gauss((q+.17)/.044)
  light+=.46*gauss((dx-.69+.2*dy)/.145)+.38*gauss((dx+.78-.3*dy)/.085)
  light+=.46*gauss((q-.99)/.12)+.57*gauss((q+1.11)/.11)
  light+=.17*gauss((dx-.10)/.15)+.04*Math.cos(17*dy+10*dx)+.034*grain
  light=1.1*light-.086
  if(rz<-.2)light+=.32*gauss((rz+.54)/.13)
  if(!rgba[j+3]){light=.17+.24*gauss((u-.27)/.12)+.06*Math.sin(u*36);rgba[j+3]=255}
  const val=Math.min(.999,Math.max(0,light))*9,t=val|0
  for(let c=0;c<3;c++)rgba[j+c]=ramp[t][c]+(ramp[t+1][c]-ramp[t][c])*(val-t)
 }
 ctx.putImageData(pixels,0,0)
 return canvas
}
