'use client';
import {useEffect,useRef,useState} from 'react';
const starters = ['Help me debug a stubborn error','Build something from an idea','Explain a piece of code'];
export default function Chat() {
  const [messages,setMessages]=useState([]), [draft,setDraft]=useState(''), [busy,setBusy]=useState(false), [error,setError]=useState('');
  const abort=useRef(), bottom=useRef(), input=useRef();
  useEffect(()=>{bottom.current?.scrollIntoView({behavior:'smooth'});},[messages,busy,error]);
  async function send(event) {
    event.preventDefault();
    if (!draft.trim() || busy) return;
    const history=[...messages,{role:'user',content:draft.trim()}];
    setMessages(history); setDraft(''); setError(''); setBusy(true);
    const controller=new AbortController(); abort.current=controller;
    let reply='';
    try {
      const response=await fetch('/api/chat',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({messages:history}),signal:controller.signal});
      if (!response.ok) {const data=await response.json(); throw new Error(data.error || 'Could not send your message.');}
      const reader=response.body.getReader(), decoder=new TextDecoder();
      while (true) {const {value,done}=await reader.read(); if(done) break; reply+=decoder.decode(value,{stream:true}); setMessages([...history,{role:'assistant',content:reply}]);}
      reply+=decoder.decode();
      if(!reply) throw new Error('The model returned an empty reply. Please try again.');
      setMessages([...history,{role:'assistant',content:reply}]);
    } catch(e) {
      if(e.name!=='AbortError') setError(e.message);
      if(!reply) {setMessages(history.slice(0,-1));setDraft(history.at(-1).content);}
    } finally {setBusy(false);abort.current=null;input.current?.focus();}
  }
  return <div className="shell">
    <aside><a className="brand" href="/" aria-label="Serpent home"><span className="mark">s</span>serpent<span className="dot">.</span></a>
      <button className="new" onClick={()=>{abort.current?.abort();setMessages([]);setError('');setDraft('');}} disabled={busy}><span>＋</span> New conversation</button>
      <div className="side-label">YOUR WORKSPACE</div><div className="active"><span>◈</span> Serpent chat</div>
      <div className="side-bottom"><span className="gem">✳</span><div>Small spark. Big ideas.<small>Built on Gemma. Made for you.</small></div></div>
    </aside>
    <main><header><div><span className="online"/> Serpent <span className="model">Gemma 4</span></div><a href="https://github.com/TheWildKaden/Serpent" target="_blank" rel="noreferrer">View project ↗</a></header>
      <section className={'conversation '+(!messages.length?'empty':'')}>
        {!messages.length ? <div className="welcome"><div className="eyebrow">A LITTLE SHARPER. A LOT MORE POSSIBLE.</div><h1>What are we<br/><em>building today?</em></h1><p>A fresh idea, a tricky bug, or a question that won’t let go.<br/>Let’s work through it together.</p><div className="starters">{starters.map((s,i)=><button key={s} onClick={()=>{setDraft(s);input.current?.focus();}}><span>{['⌘','✧','⌁'][i]}</span>{s}<b>↗</b></button>)}</div></div> : <div className="messages">{messages.map((m,i)=><article key={i} className={m.role}><div className="speaker">{m.role==='user'?'You':'✳ Serpent'}</div><div className="text">{m.content}</div></article>)}{busy && messages.at(-1)?.role==='user' && <div className="thinking">Serpent is thinking<span>…</span></div>}</div>}
        {error && <div className="error" role="alert">{error}</div>}<div ref={bottom}/>
      </section>
      <div className="composer-area"><form onSubmit={send}><textarea ref={input} aria-label="Message Serpent" placeholder="Ask Serpent anything…" value={draft} maxLength={12000} onChange={e=>setDraft(e.target.value)} onKeyDown={e=>{if(e.key==='Enter'&&!e.shiftKey&&!e.nativeEvent.isComposing){e.preventDefault();send(e);}}} rows={2}/><div className="composer-bottom"><span>✳ Gemma 4 <span className="separator">/</span> Hosted on Vercel</span>{busy?<button type="button" className="send" aria-label="Stop response" onClick={()=>abort.current?.abort()}>■</button>:<button className="send" aria-label="Send message" disabled={!draft.trim()}>↑</button>}</div></form><p className="note">Serpent can make mistakes. Check important details. Chats stay in this tab and are sent to the model provider.</p></div>
    </main>
  </div>;
}
