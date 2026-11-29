import React, { useState, useEffect, useRef } from 'react'

const API = '' // proxied

interface Session { session_id: string; simple_mode: boolean; assistance_level: string }
interface Task { task_id: string; workflow: string; status: string; entities: any; steps: any[]; receipt?: any }

export default function App() {
  const [session, setSession] = useState<Session | null>(null)
  const [transcript, setTranscript] = useState('')
  const [language, setLanguage] = useState('en')
  const [intent, setIntent] = useState<any>(null)
  const [task, setTask] = useState<Task | null>(null)
  const [candidates, setCandidates] = useState<string[]>([])
  const [statusMsg, setStatusMsg] = useState('')
  const [simpleMode, setSimpleMode] = useState(true)
  const [recording, setRecording] = useState(false)
  const mediaRef = useRef<MediaRecorder | null>(null)
  const chunksRef = useRef<Blob[]>([])

  useEffect(() => {
    (async () => {
      const r = await fetch(`${API}/api/session/create`, {
        method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ preferred_input_language: 'en', preferred_reply_language: 'en', assistance_level: 'beginner', simple_mode: true })
      })
      const s = await r.json()
      setSession(s)
    })()
  }, [])

  const speak = (text: string) => {
    try {
      const u = new SpeechSynthesisUtterance(text)
      u.lang = language === 'hi' ? 'hi-IN' : language === 'ta' ? 'ta-IN' : 'en-US'
      window.speechSynthesis.speak(u)
    } catch {}
  }

  const startRecording = async () => {
    if (!navigator.mediaDevices) { setStatusMsg('Microphone not available; use text input.'); return }
    const stream = await navigator.mediaDevices.getUserMedia({ audio: true })
    const mr = new MediaRecorder(stream)
    chunksRef.current = []
    mr.ondataavailable = (e) => { if (e.data.size > 0) chunksRef.current.push(e.data) }
    mr.onstop = async () => {
      const blob = new Blob(chunksRef.current, { type: 'audio/webm' })
      const buf = await blob.arrayBuffer()
      const b64 = btoa(String.fromCharCode(...new Uint8Array(buf)))
      const r = await fetch(`${API}/api/audio/transcribe`, {
        method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ session_id: session!.session_id, audio_base64: b64, language_hint: language })
      })
      const d = await r.json()
      setTranscript(d.transcript || '')
      if (d.transcript) setStatusMsg(`Heard: ${d.transcript}`)
      stream.getTracks().forEach(t => t.stop())
    }
    mr.start()
    mediaRef.current = mr
    setRecording(true)
  }

  const stopRecording = () => {
    mediaRef.current?.stop()
    setRecording(false)
  }

  const parseIntent = async () => {
    if (!session || !transcript.trim()) return
    const r = await fetch(`${API}/api/intent/parse`, {
      method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ session_id: session.session_id, transcript, language })
    })
    const d = await r.json()
    setIntent(d)
    if (d.needs_clarification) {
      setStatusMsg(d.clarification_question)
      speak(d.clarification_question)
      return
    }
    // create task
    const tr = await fetch(`${API}/api/task/create`, {
      method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ session_id: session.session_id, intent: d.intent, entities: d.entities, outcome_text: transcript })
    })
    const t = await tr.json()
    setTask(t)
    if (t.workflow === 'document_to_email') {
      // fetch candidates
      const dr = await fetch(`${API}/api/task/${t.task_id}/documents`)
      const dd = await dr.json()
      setCandidates(dd.candidates.map((c: any) => c.name))
      if (dd.candidates.length === 1) {
        // auto select
        await fetch(`${API}/api/task/${t.task_id}/select-document?filename=${encodeURIComponent(dd.candidates[0].name)}`, { method: 'POST' })
      } else if (dd.candidates.length > 1) {
        setStatusMsg('I found multiple documents. Please select one.')
      }
    }
  }

  const selectDoc = async (name: string) => {
    if (!task) return
    await fetch(`${API}/api/task/${task.task_id}/select-document?filename=${encodeURIComponent(name)}`, { method: 'POST' })
    setCandidates([])
    setStatusMsg(`Selected ${name}`)
  }

  const runTask = async () => {
    if (!task) return
    setStatusMsg('Running...')
    const r = await fetch(`${API}/api/task/${task.task_id}/run`, {
      method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({})
    })
    const d = await r.json()
    if (d.needs_selection) {
      setCandidates(d.candidates)
      setStatusMsg('Please select a document.')
      return
    }
    if (d.needs_confirmation) {
      setStatusMsg(d.summary + ' — confirm?')
      // auto-confirm for demo (business mod requires explicit; here we just show)
      return
    }
    // refresh task
    const tr = await fetch(`${API}/api/task/${task.task_id}`)
    const t = await tr.json()
    setTask(t)
    if (t.status === 'completed') {
      setStatusMsg('Done. Email draft prepared, not sent.')
      speak('Your email draft is prepared and not sent.')
    } else if (t.status === 'clarifying') {
      setStatusMsg('Please select a document.')
    } else {
      setStatusMsg(t.status)
    }
  }

  const confirmTask = async () => {
    if (!task) return
    await fetch(`${API}/api/task/${task.task_id}/confirm`, {
      method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ task_id: task.task_id, approved: true, current_arguments: task.entities })
    })
    await runTask()
  }

  const resetSession = async () => {
    if (!session) return
    await fetch(`${API}/api/reset-session-data/${session.session_id}`, { method: 'POST' })
    setTask(null); setIntent(null); setTranscript(''); setCandidates([]); setStatusMsg('Session reset.')
  }

  const downloadArtifact = (name: string) => {
    if (!session || !task) return
    window.open(`${API}/api/artifact/${session.session_id}/${task.task_id === task.task_id ? 'outputs/' + name : name}`, '_blank')
  }

  return (
    <div style={{ fontFamily: 'system-ui, sans-serif', maxWidth: 720, margin: '0 auto', padding: 16 }}>
      <header style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <h1>VoiceBridge AI</h1>
        <div>
          <button onClick={() => setSimpleMode(!simpleMode)}>{simpleMode ? 'Detailed mode' : 'Simple mode'}</button>
          <button onClick={resetSession} style={{ marginLeft: 8 }}>Reset session</button>
        </div>
      </header>
      <p style={{ color: '#555' }}>Speak your language. Let technology do the rest.</p>

      <section style={{ margin: '12px 0' }}>
        <label>Input language: </label>
        <select value={language} onChange={e => setLanguage(e.target.value)}>
          <option value="en">English</option>
          <option value="hi">Hindi</option>
          <option value="ta">Tamil</option>
          <option value="te">Telugu</option>
        </select>
      </section>

      <section style={{ margin: '12px 0' }}>
        <button onClick={recording ? stopRecording : startRecording} style={{ padding: '10px 16px', fontSize: 16 }}>
          {recording ? 'Stop recording' : 'Press to speak'}
        </button>
        <span style={{ marginLeft: 12, color: '#888' }}>{recording ? 'Recording…' : ''}</span>
      </section>

      <section style={{ margin: '12px 0' }}>
        <textarea value={transcript} onChange={e => setTranscript(e.target.value)}
          placeholder="Or type your goal here (e.g. Help me apply for an internship at Zoho using my latest resume)"
          style={{ width: '100%', minHeight: 80 }} />
        <button onClick={parseIntent} style={{ marginTop: 8 }}>Understand</button>
      </section>

      {statusMsg && <div style={{ padding: 8, background: '#f0f4ff', borderRadius: 6, margin: '8px 0' }}>{statusMsg}</div>}

      {candidates.length > 0 && (
        <section style={{ margin: '12px 0' }}>
          <p>Select a document:</p>
          {candidates.map((c, i) => (
            <button key={c} onClick={() => selectDoc(c)} style={{ marginRight: 8, marginBottom: 8 }}>{c}</button>
          ))}
        </section>
      )}

      {task && (
        <section style={{ margin: '12px 0', border: '1px solid #ddd', padding: 12, borderRadius: 8 }}>
          <h3>Task: {task.workflow} — {task.status}</h3>
          {simpleMode ? (
            <p>{task.status === 'completed' ? 'Your request is complete.' : 'Working on your request…'}</p>
          ) : (
            <ul>
              {task.steps.map((s: any, i: number) => (
                <li key={i}>{s.action}: <strong>{s.status}</strong> {s.detail ? `— ${s.detail}` : ''}</li>
              ))}
            </ul>
          )}
          {task.status === 'awaiting_confirmation' && (
            <button onClick={confirmTask}>Confirm</button>
          )}
          {task.status !== 'completed' && task.status !== 'clarifying' && task.status !== 'awaiting_confirmation' && (
            <button onClick={runTask} style={{ marginLeft: 8 }}>Run</button>
          )}
          {task.status === 'completed' && (
            <div style={{ marginTop: 8 }}>
              <button onClick={() => {
                const art = task.entities?.pdf_name
                if (art) window.open(`/api/artifact/${session!.session_id}/outputs/${art}`, '_blank')
              }}>Download PDF</button>
              <button onClick={() => {
                const art = task.entities?.email_name
                if (art) window.open(`/api/artifact/${session!.session_id}/outputs/${art}`, '_blank')
              }} style={{ marginLeft: 8 }}>Download .eml</button>
              <button onClick={async () => {
                const r = await fetch(`/api/task/${task.task_id}/receipt`); const d = await r.json()
                alert(JSON.stringify(d, null, 2))
              }} style={{ marginLeft: 8 }}>View receipt</button>
            </div>
          )}
        </section>
      )}

      {!simpleMode && (
        <footer style={{ marginTop: 24, fontSize: 12, color: '#888' }}>
          Session: {session?.session_id} | Key-free baseline | Verified Action Protocol
        </footer>
      )}
    </div>
  )
}
