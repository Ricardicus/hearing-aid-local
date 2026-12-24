const $ = selector => document.querySelector(selector)
const main = $('main'), toggle = $('#toggle'), statusLine = $('#status')
const draft = $('#draft'), meter = $('meter')
let size = Number(localStorage.captionSize) || (innerWidth < 650 ? 34 : 52)
function resize(delta) {
  size = Math.min(110,Math.max(22,size+delta))
  localStorage.captionSize = size
  main.style.setProperty('--size',size+'px')
  follow()
}
function follow() {
  main.scrollTop = main.scrollHeight
}
$('#minus').onclick = () => resize(-6)
$('#plus').onclick = () => resize(6)
resize(0)

const retention = $('#retention'), pause = $('#pause'), previous = $('#previous')
let hideTimer, phraseOpen = false
function clearCaptions() {
  clearTimeout(hideTimer)
  previous.replaceChildren()
  draft.textContent = ''
  phraseOpen = false
}
function applyRetention() {
  clearTimeout(hideTimer)
  const mode = retention.value
  $('#pause-setting').hidden = mode !== 'silence'
  // The live phrase counts towards the limit. Only visible text is retained.
  const limit = mode === 'auto' ? 1 : Number(mode) || Infinity
  while (previous.childElementCount >= limit) previous.firstElementChild.remove()
  if (mode === 'auto' && draft.textContent) hideTimer = setTimeout(clearCaptions, 3000)
}
function show(words) {
  const atBottom = main.scrollHeight - main.clientHeight - main.scrollTop < 24
  if (!phraseOpen && draft.textContent && !['auto','1'].includes(retention.value)) {
    const line = document.createElement('p')
    line.textContent = draft.textContent
    previous.append(line)
  }
  phraseOpen = true
  draft.textContent = words
  applyRetention()
  if (atBottom || !previous.childElementCount) follow()
}
for (const select of [retention, pause]) {
  const key = 'caption.' + select.id
  const saved = localStorage.getItem(key)
  if (Array.from(select.options).some(option => option.value === saved)) select.value = saved
  select.onchange = () => {
    localStorage.setItem(key, select.value)
    applyRetention()
    follow()
  }
}
applyRetention()

const gain = $('#gain'), device = $('#device')
gain.value = localStorage.micGain || '100'
gain.oninput = () => {
  localStorage.micGain = gain.value
  $('#level').textContent = gain.value+' %'
}
gain.oninput()
async function devices() {
  const inputs = (await navigator.mediaDevices.enumerateDevices()).filter(d => d.kind==='audioinput' && d.deviceId)
  const selected = device.value
  device.replaceChildren(new Option('Systemets val',''))
  inputs.forEach((d,i)=>device.add(new Option(d.label || 'Mikrofon '+(i+1),d.deviceId)))
  if (inputs.some(d=>d.deviceId===selected)) device.value = selected
}
navigator.mediaDevices.ondevicechange = devices
devices().catch(()=>{})
let context, stream, node, running = false, pending = false
let blocks = [], added = 0, generation = 0
let bufferStart = 0, lastSpeechEnd = 0
function reset() {
  generation++
  blocks = []
  added = 0
  bufferStart = lastSpeechEnd = 0
  clearCaptions()
}
$('#clear').onclick = reset
function release() {
  running = false
  device.disabled = false
  if (node) node.port.onmessage = null
  stream?.getTracks().forEach(track => track.stop())
  context?.close().catch(()=>{})
  node = stream = context = null
  meter.value = 0
  toggle.className = ''
  toggle.textContent = 'Starta'
}
function fail(message) {
  release()
  reset()
  toggle.disabled = false
  statusLine.textContent = message
}
// Re-decode the current phrase so Whisper can revise incomplete words.
// Only one request runs at a time. Audio arriving meanwhile stays queued.
async function update() {
  if (pending) return
  if (!blocks.length) {
    if (!running) {
      statusLine.textContent = 'Mikrofon av'
      toggle.disabled = false
    }
    return
  }
  if (running && added < 8) return
  const id = generation
  pending = true
  added = 0
  const count = Math.min(90,blocks.length)
  const pcm = new Float32Array(count*1600)
  for (let i=0;i<count;i++) pcm.set(blocks[i],i*1600)
  try {
    const res = await fetch('/caption',{
      method:'POST',headers:{'Content-Type':'application/octet-stream'},
      body:pcm,signal:AbortSignal.timeout(20000)
    })
    if (!res.ok) throw Error()
    const {text,end} = await res.json()
    if (id !== generation) return
    if (text) show(text)
    // Silero reports the last speech sample relative to this overlapping
    // buffer. Measure silence on the audio timeline, independent of CPU lag.
    if (end) lastSpeechEnd = bufferStart + end
    const quietSamples = bufferStart + pcm.length - lastSpeechEnd
    if (retention.value === 'silence' && quietSamples >= Number(pause.value)*16000) {
      clearCaptions()
    }
    let consumed = 0
    if (!end) {
      consumed = running ? Math.max(0,count-4) : count
    } else if ((!running && count === blocks.length) || count === 90 || quietSamples >= 8000) {
      consumed = count
    }
    if (consumed) {
      phraseOpen = false
      blocks.splice(0,consumed)
      bufferStart += consumed * 1600
    }
  } catch {
    if (id===generation) fail('Kan inte nå talmotorn. Starta om Direkttext.')
  } finally {
    pending = false
    if (blocks.length || toggle.disabled && !running) update()
  }
}
toggle.onclick = async () => {
  toggle.disabled = true
  if (running) {
    release()
    statusLine.textContent = 'Avslutar textningen …'
    update()
    return
  }
  device.disabled = true
  statusLine.textContent = 'Väntar på mikrofonen …'
  try {
    context = new AudioContext()
    await context.resume()
    stream = await navigator.mediaDevices.getUserMedia({audio:{
      channelCount:1,noiseSuppression:true,autoGainControl:false,
      ...(device.value ? {deviceId:{exact:device.value}} : {})
    }})
    devices().catch(()=>{})
    await context.audioWorklet.addModule('/mic.js')
    node = new AudioWorkletNode(context,'microphone')
    context.createMediaStreamSource(stream).connect(node).connect(context.destination)
    stream.getAudioTracks()[0].onended = () => fail('Mikrofonen kopplades från.')
    node.onprocessorerror = () => fail('Ljudfel. Starta igen.')
    bufferStart = lastSpeechEnd = 0
    running = true
    $('#hint').hidden = true
    toggle.className = 'on'
    toggle.textContent = 'Stoppa'
    toggle.disabled = false
    statusLine.textContent = 'Lyssnar · Stoppa för att byta mikrofon'
    node.port.onmessage = ({data}) => {
      if (!running) return
      const factor = Number(gain.value)/100
      let peak = 0
      for (let i=0;i<data.length;i++) {
        data[i] = Math.max(-1,Math.min(1,data[i]*factor))
        peak = Math.max(peak,Math.abs(data[i]))
      }
      meter.value = Math.sqrt(peak)
      meter.style.accentColor = peak>=0.99 ? '#ff947e' : '#80efd0' 
      blocks.push(data)
      added++
      if (blocks.length>300) return fail('Textningen hann inte med. Starta igen.')
      update()
    }
  } catch (error) {
    console.error(error)
    fail(error.name==='NotAllowedError' ? 'Tillåt mikrofonen i webbläsaren och i Systeminställningar → Integritet och säkerhet → Mikrofon.' : 'Kontrollera mikrofonen och försök igen i Chrome.')
  }
}
window.addEventListener('pagehide',()=>{ release(); reset() })
