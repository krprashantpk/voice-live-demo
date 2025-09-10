const connectBtn = document.getElementById("connectBtn");
const disconnectBtn = document.getElementById("disconnectBtn");
const statusEl = document.getElementById("status");
const transcriptEl = document.getElementById("transcript");

let ws = null;
let mediaStream = null;
let audioContext = null;
let processor = null;
let source = null;

const SAMPLE_RATE = 24000;

// Audio playback queue
const playbackQueue = [];
let isPlaying = false;

connectBtn.onclick = async () => {
  ws = new WebSocket("ws://localhost:7071/ws/voice");

  ws.onopen = async () => {
    statusEl.textContent = "✅ Connected";
    connectBtn.disabled = true;
    disconnectBtn.disabled = false;

    // Start microphone
    mediaStream = await navigator.mediaDevices.getUserMedia({ audio: true });
    audioContext = new (window.AudioContext || window.webkitAudioContext)({
      sampleRate: SAMPLE_RATE,
    });

    source = audioContext.createMediaStreamSource(mediaStream);

    await audioContext.audioWorklet.addModule("mic-processor.js");
    processor = new AudioWorkletNode(audioContext, "mic-processor");
    source.connect(processor);

    processor.port.onmessage = (event) => {
      if (!ws || ws.readyState !== WebSocket.OPEN) return;

      const input = event.data;
      const buf = new Int16Array(input.length);
      for (let i = 0; i < input.length; i++) {
        buf[i] = Math.max(-1, Math.min(1, input[i])) * 32767;
      }

      const audioB64 = btoa(String.fromCharCode(...new Uint8Array(buf.buffer)));

      ws.send(
        JSON.stringify({
          type: "input_audio_buffer.append",
          audio: audioB64,
        })
      );
    };
  };

  ws.onmessage = (event) => {
    try {
      const data = JSON.parse(event.data);

      if (data.type === "response.audio.delta" && data.delta) {
        queueAudioChunk(data.delta);
      } else if (data.type === "response.text.delta") {
        transcriptEl.textContent += data.delta;
      } else if (data.type === "response.done") {
        transcriptEl.textContent += "\n";
      }
    } catch (err) {
      console.error("Error parsing message:", event.data);
    }
  };

  ws.onclose = () => {
    statusEl.textContent = "❌ Disconnected";
    connectBtn.disabled = false;
    disconnectBtn.disabled = true;
    stopMic();
  };
};

disconnectBtn.onclick = () => {
  if (ws) ws.close();
};

// ⏯️ Audio Playback Queuing (smoother playback)
function queueAudioChunk(base64Data) {
  playbackQueue.push(base64Data);
  if (!isPlaying) {
    playNextAudioChunk();
  }
}

function playNextAudioChunk() {
  if (!audioContext || playbackQueue.length === 0) {
    isPlaying = false;
    return;
  }

  isPlaying = true;

  const base64Data = playbackQueue.shift();
  const binary = atob(base64Data);
  const buffer = new ArrayBuffer(binary.length);
  const view = new Uint8Array(buffer);
  for (let i = 0; i < binary.length; i++) view[i] = binary.charCodeAt(i);

  const int16 = new Int16Array(buffer);
  const float32 = new Float32Array(int16.length);
  for (let i = 0; i < int16.length; i++) {
    float32[i] = int16[i] / 32768;
  }

  const audioBuffer = audioContext.createBuffer(1, float32.length, SAMPLE_RATE);
  audioBuffer.copyToChannel(float32, 0);

  const player = audioContext.createBufferSource();
  player.buffer = audioBuffer;
  player.connect(audioContext.destination);

  player.onended = () => {
    setTimeout(playNextAudioChunk, 10); // Small delay helps avoid audio gaps
  };

  player.start();
}

function stopMic() {
  if (processor) processor.disconnect();
  if (source) source.disconnect();
  if (mediaStream) mediaStream.getTracks().forEach((t) => t.stop());
  if (audioContext) audioContext.close();

  processor = null;
  source = null;
  mediaStream = null;
  audioContext = null;
}
