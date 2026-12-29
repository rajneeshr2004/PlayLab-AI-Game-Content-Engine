import React,{useEffect,useRef,useState} from 'react';
import {createRoot} from 'react-dom/client';
import {api,percent} from './api';
import {Icon} from './icons';
import {HeroArt} from './hero-art';
import {ContentEditor} from './content-editor';
import type {Brief,Content,Game,Metrics} from './types';
import './style.css';
import './editor.css';

const nav=[['feed','Game feed','feed'],['overview','Overview','chart'],['generate','Game generator','spark'],['library','Game library','library'],['review','Human review','check'],['failures','Failure analysis','pulse'],['analytics','Player analytics','chart'],['prompts','Prompt versions','layers'],['experiments','Experiments','flask'],['settings','Settings','settings']];
const topics=['Science','Technology','Nature','Language','Logic','History','General knowledge'];
const initial:Brief={topic:'Science',audience:'general',difficulty:'medium',format:'trivia',duration:120,prompt_version:'v2'};
type SessionInfo={id:string};
type Result={correct:boolean;explanation:string;answer:string};
function App(){
 const [page,setPage]=useState('feed'),[provider,setProvider]=useState('loading'),[error,setError]=useState(''),[busy,setBusy]=useState(false),[menu,setMenu]=useState(false);
 const [games,setGames]=useState<Game[]>([]),[feed,setFeed]=useState<Game[]>([]),[index,setIndex]=useState(0),[interests,setInterests]=useState<string[]>([]),[difficulty,setDifficulty]=useState('');
 const [player]=useState(()=>{let id=localStorage.getItem('playlab-player');if(!id){id=crypto.randomUUID();localStorage.setItem('playlab-player',id)}return id});
 const [session,setSession]=useState(''),[phase,setPhase]=useState<'card'|'play'|'done'>('card'),[step,setStep]=useState(0),[answer,setAnswer]=useState(''),[result,setResult]=useState<Result|null>(null),[points,setPoints]=useState(0),[rating,setRating]=useState(5),[report,setReport]=useState(''),[sent,setSent]=useState(false);
 const started=useRef(0),played=useRef(false),sessionRef=useRef(''),replay=useRef(false);
 const completedIds=useRef<Set<string>>(new Set(JSON.parse(localStorage.getItem('playlab-completed')||'[]') as string[]));
 const [brief,setBrief]=useState<Brief>(initial),[selected,setSelected]=useState<Game|null>(null),[notes,setNotes]=useState(''),[checked,setChecked]=useState(false),[edit,setEdit]=useState(''),[comparison,setComparison]=useState<Game|null>(null),[metric,setMetric]=useState<Metrics|null>(null),[demo,setDemo]=useState(false),[failures,setFailures]=useState<Record<string,string>[]>([]),[prompts,setPrompts]=useState<Record<string,string>>({}),[experiments,setExperiments]=useState<{id:string;name:string;results:unknown[]}[]>([]);
 const touch=useRef<number|null>(null);
 const current=feed[index];
 async function run(fn:()=>Promise<void>){setBusy(true);setError('');try{await fn()}catch(e){setError(e instanceof Error?e.message:'Something went wrong')}finally{setBusy(false)}}
 async function refreshGames(){setGames(await api<Game[]>('/games'))}
 async function loadFeed(){const q=new URLSearchParams({interests:interests.join(','),difficulty,player_id:player});setFeed(await api<Game[]>('/feed?'+q));setIndex(0)}
 async function navigate(p:string){if(phase==='play'&&sessionRef.current) await api('/sessions/'+sessionRef.current+'/events',{type:'GAME_ABANDONED'}).catch(()=>{});setPhase('card');setPage(p);setMenu(false);setSelected(null);setError('');setSession('');sessionRef.current='';played.current=false}
 useEffect(()=>{api<{provider:string}>('/status').then(x=>setProvider(x.provider)).catch(e=>setError(e.message))},[]);
 useEffect(()=>{if(page==='feed')run(loadFeed);else if(['overview','analytics'].includes(page))run(async()=>setMetric(await api<Metrics>('/analytics/overview?demo='+demo)));else if(['library','review'].includes(page))run(refreshGames);else if(page==='failures')run(async()=>setFailures(await api('/analytics/failures')));else if(page==='prompts')run(async()=>setPrompts(await api('/prompts')));else if(page==='experiments')run(async()=>setExperiments(await api('/experiments')))},[page,demo]);
 useEffect(()=>{if(page!=='feed')return;run(loadFeed)},[interests,difficulty]);
 useEffect(()=>{if(page!=='feed'||!current||phase!=='card')return;
  let live=true;setSession('');sessionRef.current='';played.current=false;
  api<SessionInfo>('/sessions',{game_id:current.id,player_id:player}).then(async x=>{await api('/sessions/'+x.id+'/events',{type:'GAME_IMPRESSION'});if(live){setSession(x.id);sessionRef.current=x.id}}).catch(e=>{if(live)setError(e.message)});
  return ()=>{live=false};
 },[page,current?.id,phase]);
 function move(delta:number){if(!feed.length)return;run(async()=>{if(sessionRef.current&&!played.current)await api('/sessions/'+sessionRef.current+'/events',{type:'GAME_SKIPPED'});setIndex(i=>(i+delta+feed.length)%feed.length)})}
 function start(){if(!session)return;run(async()=>{replay.current=completedIds.current.has(current.id);await api('/sessions/'+session+'/events',{type:'GAME_STARTED',replay:replay.current});played.current=true;started.current=Date.now();setStep(0);setPoints(0);setAnswer('');setResult(null);setSent(false);setReport('');setRating(5);setPhase('play')})}
 async function submitAnswer(){if(!answer||!session)return;run(async()=>{const r=await api<Result>('/sessions/'+session+'/answer',{index:step,answer});setResult(r);if(r.correct)setPoints(p=>p+1)})}
 function advance(){const n=current.brief.format==='trivia'?current.content.questions.length:current.content.words.length;
  if(step+1<n){setStep(step+1);setAnswer('');setResult(null)}else run(async()=>{await api('/sessions/'+session+'/complete',{duration:(Date.now()-started.current)/1000,replay:replay.current});completedIds.current.add(current.id);localStorage.setItem('playlab-completed',JSON.stringify([...completedIds.current]));setPhase('done')})}
 function toggleInterest(t:string){setInterests(old=>old.includes(t)?old.filter(x=>x!==t):[...old,t])}
 function openGame(g:Game){setComparison(null);setSelected(g);setNotes('');setChecked(false);setEdit(JSON.stringify(g.content,null,2))}
 async function action(kind:string){if(!selected)return;await run(async()=>{let g:Game;
  if(kind==='edit')g=await api<Game>('/games/'+selected.id+'/edit',{content:JSON.parse(edit) as Content,reason:notes||'Human content revision'});
  else if(kind==='publish'||kind==='evaluate')g=await api<Game>('/games/'+selected.id+'/'+kind,{});
  else g=await api<Game>('/games/'+selected.id+'/'+kind,{notes:notes||'Reviewed by administrator',fact_checked:checked});
  setComparison(null);setSelected(g);setEdit(JSON.stringify(g.content,null,2));await refreshGames();setNotes('');setChecked(false)
 })}
 const title=nav.find(n=>n[0]===page)?.[1]||'Game feed';
 const metricCards=(m:Metrics|null)=><div className="metric-grid">{[['Sessions',m?.sessions??0],['Completion',percent(m?.completion_rate)],['Start rate',percent(m?.start_rate)],['Accuracy',percent(m?.accuracy)],['Satisfaction',m?.satisfaction?.toFixed(1)??'—'],['Abandonment',percent(m?.abandonment_rate)]].map(([k,v])=><div className="stat" key={k}><span>{k}</span><strong>{v}</strong></div>)}</div>;
 return <div className="shell">
 <aside className={'sidebar '+(menu?'open':'')}>
  <div className="brand"><div className="brand-mark"><Icon name="spark" size={25}/></div><div><b>PlayLab</b><small>CONTENT ENGINE</small></div></div>
  <div className="nav-label">WORKSPACE</div>
  <button className={'nav '+(page==='feed'?'active':'')} onClick={()=>navigate('feed')}><Icon name="feed"/>Game feed</button>
  <div className="nav-label studio-label">STUDIO</div>
  {nav.slice(1).map(([id,label,icon])=><button className={'nav '+(page===id?'active':'')} key={id} onClick={()=>navigate(id)}><Icon name={icon}/>{label}</button>)}
  <div className="sidebar-bottom"><div className="avatar">PL</div><div><b>Local workspace</b><small>Portfolio edition</small></div></div>
 </aside>
 <main><header className="topbar"><button className="mobile-menu" onClick={()=>setMenu(!menu)}>☰</button><div className="crumb">Workspace <span>/</span> <b>{title}</b></div><div className="mode"><i/>{provider==='demo'?'Demo mode':provider==='openai'?'Live provider':'Connecting'}</div></header>
 <div className="workspace">
 {error&&<div className="alert" role="alert">{error}<button onClick={()=>setError('')}>×</button></div>}
 {page==='feed'&&<>
  <div className="eyebrow"><span className="line"/> PLAYER EXPERIENCE</div>
  <div className="page-head"><div><h1>Game feed</h1><p>Discover bite-sized challenges tailored to your interests.</p></div></div>
  {phase==='card'&&<>
   <div className="section-heading"><h2>Featured challenge</h2><span className="muted">{feed.length?index+1:0} / {feed.length}</span></div>
   {current?<div className="feature" onTouchStart={e=>touch.current=e.touches[0].clientY} onTouchEnd={e=>{if(touch.current!==null){const dy=touch.current-e.changedTouches[0].clientY;if(Math.abs(dy)>65)move(dy>0?1:-1);touch.current=null}}}>
     <div className="feature-copy"><div className="tag"><Icon name="bolt" size={14}/> FEATURED GAME</div>
      <h2>{current.content.title}</h2><p>{current.content.description}</p>
      <div className="meta"><span><Icon name="layers" size={16}/>{current.brief.format==='trivia'?'Trivia':'Word challenge'}</span><span><Icon name="clock" size={16}/>{Math.ceil(current.brief.duration/60)} min</span><span className="difficulty">{current.brief.difficulty}</span></div>
      <button className="primary" disabled={!session||busy} onClick={start}><Icon name="play" size={18}/> Start playing <Icon name="arrow" size={18}/></button>
     </div><HeroArt/>
    </div>:<div className="panel"> {busy?'Loading games…':'No published games available.'}</div>}
   <div className="feed-controls"><span>Swipe or browse challenges</span><div><button className="square" aria-label="Previous game" onClick={()=>move(-1)}>‹</button><button className="square" aria-label="Next game" onClick={()=>move(1)}>›</button></div></div>
   <div className="section-heading"><h2>Explore interests</h2><span className="muted">Personalize your feed</span></div>
   <div className="panel preferences"><div className="chips">{topics.map(t=><button className={interests.includes(t)?'chip chosen':'chip'} onClick={()=>toggleInterest(t)} key={t}>{interests.includes(t)&&'✓ '}{t}</button>)}</div>
   <label className="inline-label">Difficulty <select value={difficulty} onChange={e=>setDifficulty(e.target.value)}><option value="">Any level</option><option>easy</option><option>medium</option><option>hard</option></select></label></div>
   <div className="section-heading"><h2>More challenges</h2><span className="muted">Browse the collection</span></div>
   <div className="cards">{feed.filter((_,i)=>i!==index).slice(0,3).map((g,i)=><button className={'mini-card tone'+i} key={g.id} onClick={()=>{const n=feed.findIndex(x=>x.id===g.id);run(async()=>{if(sessionRef.current)await api('/sessions/'+sessionRef.current+'/events',{type:'GAME_SKIPPED'});setIndex(n)})}}>
    <div className="mini-icon"><Icon name={i===0?'flask':i===1?'book':'spark'} size={22}/></div><span className="mini-topic">{g.brief.topic}</span><b>{g.content.title}</b><small>{g.brief.format==='trivia'?'Trivia':'Word challenge'} · {g.brief.difficulty}</small></button>)}</div>
  </>}
  {phase==='play'&&current&&<div className="panel play-panel"><div className="eyebrow">{current.content.title}</div>
   <div className="progress"><i style={{width:((step+1)/(current.brief.format==='trivia'?current.content.questions.length:current.content.words.length)*100)+'%'}}/></div>
   <p className="muted">Challenge {step+1} of {current.brief.format==='trivia'?current.content.questions.length:current.content.words.length}</p>
   {current.brief.format==='trivia'?<><h2>{current.content.questions[step].text}</h2><div className="answers">{current.content.questions[step].options.map((o,i)=><button disabled={!!result} className={answer===String(i)?'answer selected':'answer'} key={i} onClick={()=>setAnswer(String(i))}>{String.fromCharCode(65+i)}. {o}</button>)}</div></>:<>
   <h2>{current.content.words[step].clue}</h2><div className="scramble">{current.content.words[step].scramble}</div><p>Hint · {current.content.words[step].hint}</p><input value={answer} disabled={!!result} onChange={e=>setAnswer(e.target.value)} placeholder="Type the word"/></>}
   {result&&<div className="result"><b>{result.correct?'Correct!':'Answer: '+result.answer}</b><p>{result.explanation}</p></div>}
   {result?<button className="primary" onClick={advance}>Continue <Icon name="arrow"/></button>:<button className="primary" disabled={!answer||busy} onClick={submitAnswer}>Check answer</button>}
  </div>}
  {phase==='done'&&current&&<div className="panel play-panel"><div className="mini-icon"><Icon name="check"/></div><h2>Challenge complete</h2><p>You scored {points} out of {current.brief.format==='trivia'?current.content.questions.length:current.content.words.length}.</p>
   {!sent&&<><label>Rate your experience<select value={rating} onChange={e=>setRating(Number(e.target.value))}>{[5,4,3,2,1].map(n=><option key={n} value={n}>{n} / 5</option>)}</select></label><label>Report a content issue (optional)<textarea value={report} onChange={e=>setReport(e.target.value)}/></label><button className="primary" onClick={()=>run(async()=>{await api('/feedback',{session_id:session,rating,report});setSent(true)})}>Submit feedback</button></>}
   {sent&&<p>Feedback saved.</p>} <button className="secondary" onClick={()=>{setPhase('card');setIndex(i=>(i+1)%feed.length)}}>Next challenge</button></div>}
 </>}
 {page!=='feed'&&<>
  <div className="eyebrow"><span className="line"/> CONTENT STUDIO</div><div className="page-head"><div><h1>{title}</h1><p>Manage the content lifecycle and inspect its results.</p></div></div>
  {['overview','analytics'].includes(page)&&<><div className="section-heading"><h2>Player activity</h2><label className="inline-label"><input type="checkbox" checked={demo} onChange={e=>setDemo(e.target.checked)}/> Demo data</label></div>{metricCards(metric)}
   <div className="panel"><h2>Event breakdown</h2>{metric&&Object.keys(metric.counts).length?Object.entries(metric.counts).map(([k,v])=><div className="bar-row" key={k}><span>{k.replaceAll('_',' ')}</span><i style={{width:Math.max(2,v/Math.max(...Object.values(metric.counts))*45)+'%'}}/><b>{v}</b></div>):<p>No {demo?'demo':'real'} events yet. Play a challenge to begin.</p>}</div>
   {page==='overview'&&<button className="primary" onClick={()=>navigate('generate')}>Generate a game <Icon name="arrow"/></button>}</>}
  {page==='generate'&&<form className="panel form-grid" onSubmit={e=>{e.preventDefault();run(async()=>{const g=await api<Game>('/games/generate',brief);setPage('library');openGame(g);setGames(old=>[g,...old])})}}>
   <label>Topic<input required maxLength={80} value={brief.topic} onChange={e=>setBrief({...brief,topic:e.target.value})}/></label>
   <label>Audience<input value={brief.audience} onChange={e=>setBrief({...brief,audience:e.target.value})}/></label>
   <label>Format<select value={brief.format} onChange={e=>setBrief({...brief,format:e.target.value as Brief['format']})}><option value="trivia">Trivia</option><option value="word">Word challenge</option></select></label>
   <label>Difficulty<select value={brief.difficulty} onChange={e=>setBrief({...brief,difficulty:e.target.value})}><option>easy</option><option>medium</option><option>hard</option></select></label>
   <label>Duration (seconds)<input type="number" min="30" max="600" value={brief.duration} onChange={e=>setBrief({...brief,duration:Number(e.target.value)})}/></label>
   <label>Prompt version<select value={brief.prompt_version} onChange={e=>setBrief({...brief,prompt_version:e.target.value as 'v1'|'v2'})}><option>v1</option><option>v2</option></select></label>
   <label className="full">Content constraints<textarea value={brief.constraints||''} onChange={e=>setBrief({...brief,constraints:e.target.value})}/></label>
   <button className="primary" disabled={busy}><Icon name="spark"/> Generate draft</button></form>}
  {['library','review'].includes(page)&&<>
   {selected?<div className="panel review-panel"><button className="secondary" onClick={()=>setSelected(null)}>← Back to list</button><h2>{selected.content.title}</h2><p>{selected.status} · version {selected.version} · {selected.brief.prompt_version}</p>
    <h3>Validation and evaluation</h3><p>Validation: {selected.validation?.passed?'Passed':'Failed'} · Judge score: {selected.evaluation?.score??'Not available (demo or edit)'}</p>
    <pre>{JSON.stringify({validation:selected.validation,evaluation:selected.evaluation},null,2)}</pre>
    {selected.parent_id&&<><button className="secondary" onClick={()=>run(async()=>setComparison(await api<Game>('/games/'+selected.parent_id)))}>Compare with previous version</button>
    {comparison&&<div className="compare-grid"><div><h3>Previous version {comparison.version}</h3><b>{comparison.content.title}</b><p>{comparison.content.description}</p><pre>{JSON.stringify(comparison.content,null,2)}</pre></div><div><h3>Current version {selected.version}</h3><b>{selected.content.title}</b><p>{selected.content.description}</p><pre>{JSON.stringify(selected.content,null,2)}</pre></div></div>}</>}
    <h3>Content editor</h3><ContentEditor value={edit} onChange={setEdit}/>
    <label>Review notes / revision reason<input value={notes} onChange={e=>setNotes(e.target.value)}/></label>
    <label className="inline-label"><input type="checkbox" checked={checked} onChange={e=>setChecked(e.target.checked)}/> I have fact-checked the content</label>
    <div className="actions">{['edit','evaluate','approve','reject','publish','iterate'].map(a=><button key={a} className={a==='approve'||a==='publish'?'primary':'secondary'} disabled={busy} onClick={()=>action(a)}>{a[0].toUpperCase()+a.slice(1)}</button>)}</div>
   </div>:<div className="panel"><h2>{page==='review'?'Drafts and approvals':'Game collection'}</h2>{games.filter(g=>page!=='review'||['draft','approved'].includes(g.status)).map(g=><button className="list-row" key={g.id} onClick={()=>openGame(g)}><span><b>{g.content.title}</b><small>{g.brief.format} · v{g.version}</small></span><span className="pill">{g.status}</span><Icon name="chevron"/></button>)}</div>}
  </>}
  {page==='failures'&&<div className="panel"><h2>Recorded failures</h2>{failures.length?failures.map((f,i)=><div className="list-row" key={i}><b>{f.category}</b><span>{f.explanation}</span></div>):<p>No failures recorded. Validation and judge findings appear here.</p>}</div>}
  {page==='prompts'&&<div className="cards">{Object.entries(prompts).map(([v,p])=><div className="panel" key={v}><div className="tag">PROMPT {v}</div><h2>{v==='v1'?'Baseline':'Structured'}</h2><p>{p}</p></div>)}</div>}
  {page==='experiments'&&<div className="panel"><h2>Prompt comparison</h2><p>Run both versions on the same brief. Live runs may incur API costs.</p><button className="primary" onClick={()=>run(async()=>{await api('/experiments',{name:'Science comparison',cases:[initial]});setExperiments(await api('/experiments'))})}>Run comparison</button>{experiments.map(x=><details key={x.id}><summary>{x.name}</summary><pre>{JSON.stringify(x.results,null,2)}</pre></details>)}</div>}
  {page==='settings'&&<div className="panel"><h2>System settings</h2><p>Current provider: <b>{provider}</b></p><p>Configure the provider and model in the backend environment, then restart the API. Demo mode uses curated content.</p></div>}
 </>}
 <footer>PlayLab <span>·</span> Independent portfolio workspace</footer>
 </div></main></div>
}
createRoot(document.getElementById('root')!).render(<App/>);
