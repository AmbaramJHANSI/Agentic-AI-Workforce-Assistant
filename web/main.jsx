import React,{useEffect,useState} from 'react'
import {createRoot} from 'react-dom/client'
import './style.css'

async function api(path, method='GET', body){
  const res=await fetch('/api/'+path,{method,headers:{'Content-Type':'application/json'},body:JSON.stringify(body)})
  if(!res.ok) throw Error('Request failed ('+res.status+'). Please retry.')
  return res.json()
}

function App(){
  const [data,set]=useState(), [role,target]=useState('AI Engineer')
  const [q,type]=useState(''), [result,show]=useState(null)
  const [busy,wait]=useState(false), [error,report]=useState('')
  useEffect(()=>{api('context').then(set).catch(e=>report(e.message))},[])
  async function run(task){
    wait(true);report('')
    try{await task()}catch(e){report(e.message)}finally{wait(false)}
  }
  function ask(question){
    if(!question.trim()||busy)return
    run(async()=>{
      const answer=await api('ask','POST',{question,role})
      target(answer.role);show(answer);type('')
    })
  }
  if(!data)return <main>{error||'Opening Grove…'}</main>
  function course(id){
    const [title,skill,hours]=data.courses[id], saved=data.saved.includes(id)
    return <div className="course" key={id}><strong>{title}</strong><small>{skill} · {hours} hours</small>
      <button disabled={busy} onClick={()=>run(async()=>{
        const list=await api('plan/'+id,saved?'DELETE':'PUT')
        set({...data,saved:list})
      })}>{saved?'Remove from plan':'+ Add to plan'}</button></div>
  }
  const prompts=[['HR policy','When can I work from home?'],['Career','Which skills am I missing?'],['Learning','Recommend courses and explain the learning budget.']]
  return <>
    <header><b>✳ Grove</b><span>Workforce assistant</span><small>● {data.mode}</small></header>
    <div className="layout"><main>
      <label>EMPLOYEE WORKSPACE</label>
      <h1>Welcome, {data.person.name.split(' ')[0]}.</h1>
      <p>Explore the handbook or plan your next career move.</p>
      <form onSubmit={e=>{e.preventDefault();ask(q)}}>
        <textarea aria-label="Question" maxLength={800} placeholder="Ask about leave, skills or training…" value={q} onChange={e=>type(e.target.value)}
          onKeyDown={e=>{if(e.key==='Enter'&&!e.shiftKey&&!e.nativeEvent.isComposing){e.preventDefault();ask(q)}}}/>
        <div className="row"><small>Uses fictional company data</small><button disabled={busy||!q.trim()}>Ask Grove ↗</button></div>
      </form>
      <div className="cards">{prompts.map(([name,text])=><button key={name} disabled={busy} onClick={()=>ask(text)}><label>{name}</label>{text}</button>)}</div>
      {error&&<p role="alert">{error}</p>}
      <section aria-live="polite">{busy?<p>Working…</p>:result&&<article>
        <small>Planner → {result.route.join(' → ')} → Answer</small>
        <h2>{result.question}</h2><div className="answer">{result.answer}</div>
        {result.notes.map(n=><small key={n}>{n}</small>)}
        {result.sources?.map(([id,title,body])=><details key={id}><summary>{id} · {title}</summary>{body}</details>)}
        {result.courses?.map(course)}
      </article>}</section>
    </main>
    <aside><label>DEMO PROFILE</label><h2>{data.person.name}</h2>{data.person.role}
      <p>{data.person.skills.map(s=><span key={s}>{s}</span>)}</p>
      <label htmlFor="role">TARGET ROLE</label>
      <select id="role" disabled={busy} value={role} onChange={e=>{target(e.target.value);show(null)}}>{Object.keys(data.roles).map(r=><option key={r}>{r}</option>)}</select>
      <h2>My plan · {data.saved.length}</h2>
      {data.saved.length?data.saved.map(course):<p>Ask for courses, then add one to start your plan.</p>}
      <small>Saved locally · No external enrollment</small>
    </aside></div></>
}
createRoot(document.getElementById('root')).render(<App/>)
