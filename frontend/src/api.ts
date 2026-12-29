export async function api<T>(path:string,body?:unknown):Promise<T>{
 const r=await fetch('/api/v1'+path,body===undefined?undefined:{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)});
 if(!r.ok){const e=await r.json().catch(()=>({detail:r.statusText}));throw new Error(typeof e.detail==='string'?e.detail:'Request could not be completed');}
 return r.json() as Promise<T>;
}
export function percent(n:number|null|undefined){return n==null?'—':n.toFixed(1)+'%';}
