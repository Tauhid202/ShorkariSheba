const chatHistory = document.getElementById('chat-history');
const userInput = document.getElementById('user-input');
const sendBtn = document.getElementById('send-btn');
const traceContainer = document.getElementById('trace-container');
const intentBadge = document.getElementById('intent-badge');

function handleKeyPress(e) {
  if (e.key === 'Enter') {
    submitQuery();
  }
}

function sendQuery(text) {
  userInput.value = text;
  submitQuery();
}

function checkStatusQuick() {
  const statusVal = document.getElementById('status-input').value.trim();
  if (statusVal) {
    sendQuery(`Check application status for tracking ID ${statusVal}`);
  }
}

async function submitQuery() {
  const query = userInput.value.trim();
  if (!query) return;

  // Append user message
  appendMessage(query, 'user');
  userInput.value = '';
  sendBtn.disabled = true;

  // Render temporary loading indicator
  const loadingId = 'loading-' + Date.now();
  appendLoadingMessage(loadingId);

  try {
    const res = await fetch('/api/chat', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ query: query })
    });

    const data = await res.json();
    
    // Remove loading indicator
    removeLoadingMessage(loadingId);

    // Render agent answer
    appendMessage(data.final_response, 'agent', data.is_escalated);

    // Render trace steps
    renderTraceSteps(data.intent, data.trace_steps, data.confidence_score, data.is_escalated);

  } catch (err) {
    removeLoadingMessage(loadingId);
    appendMessage("⚠️ Error connecting to ShorkariSheba agent server. Please make sure backend FastAPI is running.", 'agent', true);
    console.error(err);
  } finally {
    sendBtn.disabled = false;
  }
}

function appendMessage(text, sender, isEscalated = false) {
  const msgDiv = document.createElement('div');
  msgDiv.className = `message-bubble message-${sender}`;
  if (isEscalated && sender === 'agent') {
    msgDiv.style.borderColor = 'var(--accent-amber)';
    msgDiv.style.background = 'rgba(30, 25, 15, 0.9)';
  }

  if (sender === 'agent') {
    msgDiv.innerHTML = marked.parse(text);
  } else {
    msgDiv.textContent = text;
  }

  chatHistory.appendChild(msgDiv);
  chatHistory.scrollTop = chatHistory.scrollHeight;
}

function appendLoadingMessage(id) {
  const msgDiv = document.createElement('div');
  msgDiv.className = 'message-bubble message-agent';
  msgDiv.id = id;
  msgDiv.innerHTML = `
    <div style="display:flex; align-items:center; gap:0.5rem; color:var(--text-muted); font-size:0.9rem;">
      <span class="spinner" style="border:2px solid var(--panel-border); border-top-color:var(--accent-primary); border-radius:50%; width:16px; height:16px; animation:spin 0.8s linear infinite;"></span>
      Orchestrating agent graph (Router -> Retriever -> MCP Tool -> Faithfulness)...
    </div>
    <style>@keyframes spin { 0% { transform: rotate(0deg); } 100% { transform: rotate(360deg); } }</style>
  `;
  chatHistory.appendChild(msgDiv);
  chatHistory.scrollTop = chatHistory.scrollHeight;
}

function removeLoadingMessage(id) {
  const elem = document.getElementById(id);
  if (elem) elem.remove();
}

function renderTraceSteps(intent, steps, confidenceScore, isEscalated) {
  if (!intentBadge || !traceContainer) return;

  intentBadge.style.display = 'inline-block';
  intentBadge.textContent = `Intent: ${intent}`;
  if (isEscalated) {
    intentBadge.style.background = 'rgba(245, 158, 11, 0.2)';
    intentBadge.style.color = 'var(--accent-amber)';
  } else {
    intentBadge.style.background = 'rgba(16, 185, 129, 0.2)';
    intentBadge.style.color = 'var(--accent-primary)';
  }

  traceContainer.innerHTML = '';

  if (!steps || steps.length === 0) return;

  steps.forEach(step => {
    const stepDiv = document.createElement('div');
    stepDiv.className = `trace-step ${isEscalated ? 'escalated' : ''}`;
    stepDiv.innerHTML = `
      <div class="trace-agent-name">${step.agent}</div>
      <div class="trace-output">${step.output}</div>
    `;
    traceContainer.appendChild(stepDiv);
  });
}

function openEvalModal() {
  document.getElementById('eval-modal').classList.add('active');
}

function closeEvalModal() {
  document.getElementById('eval-modal').classList.remove('active');
}
