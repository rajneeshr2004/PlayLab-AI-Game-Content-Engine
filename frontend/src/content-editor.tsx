import type {Content} from './types';

export function ContentEditor({value,onChange}:{value:string;onChange:(v:string)=>void}){
 let content:Content;
 try {content=JSON.parse(value) as Content;} catch {return <p>Invalid content snapshot.</p>}
 function save(c:Content){onChange(JSON.stringify(c,null,2))}
 function field(label:string,v:string,change:(v:string)=>void,multiline=false){
  return <label>{label}{multiline?<textarea value={v} onChange={e=>change(e.target.value)}/>:<input value={v} onChange={e=>change(e.target.value)}/>}</label>
 }
 function question(i:number,patch:Partial<Content['questions'][number]>){
  save({...content,questions:content.questions.map((q,n)=>n===i?{...q,...patch}:q)})
 }
 function word(i:number,patch:Partial<Content['words'][number]>){
  save({...content,words:content.words.map((w,n)=>n===i?{...w,...patch}:w)})
 }
 return <div className="editor">
  {field('Title',content.title,title=>save({...content,title}))}
  {field('Description',content.description,description=>save({...content,description}))}
  {field('Instructions',content.instructions,instructions=>save({...content,instructions}),true)}
  {content.questions.map((q,i)=><fieldset key={i}><legend>Question {i+1}</legend>
   {field('Question text',q.text,text=>question(i,{text}),true)}
   {q.options.map((o,j)=><div className="option-edit" key={j}><input aria-label={'Correct answer '+(j+1)} type="radio" name={'correct-'+i} checked={q.correct===j} onChange={()=>question(i,{correct:j})}/>
    <input aria-label={'Option '+(j+1)} value={o} onChange={e=>question(i,{options:q.options.map((x,k)=>k===j?e.target.value:x)})}/></div>)}
   {field('Explanation',q.explanation||'',explanation=>question(i,{explanation}),true)}
   {field('Verification note',q.source_note||'',source_note=>question(i,{source_note}))}
  </fieldset>)}
  {content.words.map((w,i)=><fieldset key={i}><legend>Word challenge {i+1}</legend>
   {field('Clue',w.clue,clue=>word(i,{clue}))}
   {field('Scramble',w.scramble,scramble=>word(i,{scramble}))}
   {field('Solution',w.solution||'',solution=>word(i,{solution}))}
   {field('Hint',w.hint,hint=>word(i,{hint}))}
   {field('Explanation',w.explanation||'',explanation=>word(i,{explanation}))}
  </fieldset>)}
 </div>
}
