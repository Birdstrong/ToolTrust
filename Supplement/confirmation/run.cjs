const fs=require('fs'),path=require('path'),sem=require(process.env.TT_SEMVER || path.join(path.dirname(process.execPath),'node_modules/npm/node_modules/semver')),crypto=require('crypto')
const data=require('./sources.json'),old=new Set(require('./old.json')),groups={}
for(const [r,t,u,f,h] of data)if(f){
 const b=fs.readFileSync(f)
 if(crypto.createHash('sha256').update(b).digest('hex')!==h)throw Error(f)
 ;(groups[r]??=[]).push({t,m:JSON.parse(b).packages})
}
const repos=Object.keys(groups).filter(r=>groups[r].length>=2)
console.log(repos)
const out=[],plans=[]
for(const mode of ['flat','overlay'])for(const src of repos){
 const H=groups[src][0]
 for(const [p,m] of Object.entries(H.m)){
 if(!p.startsWith('node_modules/')||p.slice(13).includes('node_modules/'))continue
 const key=p.slice(13),req=Object.entries(m.dependencies||{}).filter(([k])=>!Object.hasOwn(m.optionalDependencies||{},k))
 if(!req.length||req.some(([k,s])=>!sem.validRange(s)))continue
 function check({m,t}){
 const x=req.map(([k])=>((mode==='overlay'&&m[p+'/node_modules/'+k])||m['node_modules/'+k])?.version??null)
 const fail=req.filter(([k,r],i)=>!sem.satisfies(x[i],r)).map(x=>x[0])
 const gold=+req.every(([k,r],i)=>x[i]!==null&&new sem.Range(r).test(x[i]))
 return {t,x,fail,gold}
 }
 if(check(H).fail.length)continue
 plans.push({mode,src,key,req})
 for(const dst of repos)if(src!==dst){
 const a=groups[dst].map(check)
 for(let j=1;j<a.length;j++){
 const l=a[j-1],r=a[j],v=+!l.fail.length,w=+!r.fail.length
 const C=v===w?v:-1,B=v&&w?1:l.fail.some(k=>r.fail.includes(k))?0:-1,R=JSON.stringify(l.x)===JSON.stringify(r.x)?v:-1,F=l.gold===r.gold?l.gold:-1
 if(C!==F||B>=0&&B!==F||R>=0&&R!==F)throw Error('inconsistent')
 out.push({mode,src,dst,key,old:old.has(key),a:l.t,b:r.t,C,B,R,F,left:l.fail,right:r.fail})
 }
 }
 }
}
fs.writeFileSync('cases.json',JSON.stringify(out))
fs.writeFileSync('plans.json',JSON.stringify(plans))
