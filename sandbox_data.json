// Larvi Frontend Client Application with Adaptive Multi-Theme, Speech & Google Connect

let currentSessionId = 'larvi_session_' + Math.random().toString(36).substring(2, 9);
let currentPendingConfirmation = null;
let recognition = null;
let isRecording = false;
let conversationTranscript = [];

document.addEventListener('DOMContentLoaded', () => {
  if (window.marked) {
    marked.setOptions({
      breaks: true,
      gfm: true
    });
  }
  if (window.lucide) {
    lucide.createIcons();
  }
  applyPersistedTheme();
  checkOAuthStatus();
  loadSandboxData();
  initSpeechRecognition();

  // Check URL params for OAuth triggers
  const params = new URLSearchParams(window.location.search);
  if (params.get('oauth_connect') === 'demo') {
    connectDemoAccount();
  }
});

// Theme Management (Rose Light vs Midnight Dark with LocalStorage Persistence)
function applyPersistedTheme() {
  const savedTheme = localStorage.getItem('larvi-theme') || 'dark';
  const html = document.documentElement;
  const icon = document.getElementById('themeIcon');

  if (savedTheme === 'rose-light') {
    html.classList.remove('dark');
    html.classList.add('theme-rose-light');
    if (icon) icon.setAttribute('data-lucide', 'moon');
  } else {
    html.classList.remove('theme-rose-light');
    html.classList.add('dark');
    if (icon) icon.setAttribute('data-lucide', 'palette');
  }
  if (window.lucide) lucide.createIcons();
}

function toggleTheme() {
  const html = document.documentElement;
  const isLight = html.classList.contains('theme-rose-light');

  if (isLight) {
    html.classList.remove('theme-rose-light');
    html.classList.add('dark');
    localStorage.setItem('larvi-theme', 'dark');
  } else {
    html.classList.remove('dark');
    html.classList.add('theme-rose-light');
    localStorage.setItem('larvi-theme', 'rose-light');
  }
  applyPersistedTheme();
}

// Google Auth Modal & Flow Handling
function openGoogleAuthModal() {
  const modal = document.getElementById('googleAuthModal');
  if (modal) modal.classList.remove('hidden');
  if (window.lucide) lucide.createIcons();
}

function closeGoogleAuthModal() {
  const modal = document.getElementById('googleAuthModal');
  if (modal) modal.classList.add('hidden');
}

function toggleCredentialsSetup() {
  const box = document.getElementById('credentialsSetupBox');
  const label = document.getElementById('credsToggleText');
  if (!box) return;
  if (box.classList.contains('hidden')) {
    box.classList.remove('hidden');
    if (label) label.innerText = 'Hide Credentials Setup';
  } else {
    box.classList.add('hidden');
    if (label) label.innerText = 'Configure Google OAuth Credentials (Client ID / JSON)';
  }
  if (window.lucide) lucide.createIcons();
}

async function handleCredsFileUpload(event) {
  const file = event.target.files[0];
  if (!file) return;

  const btnLabel = document.getElementById('uploadBtnLabel');
  if (btnLabel) btnLabel.innerText = 'Uploading ' + file.name + '...';

  try {
    const text = await file.text();
    const res = await fetch('/api/oauth/save-credentials', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ credentials_json: text })
    });
    const data = await res.json();
    if (data.success) {
      if (btnLabel) btnLabel.innerText = '✅ ' + file.name + ' Configured';
      if (data.auth_url && data.auth_url.startsWith('http')) {
        window.location.href = data.auth_url;
      } else {
        alert('Google Credentials configured! Click "Sign In with Google" to authorize.');
      }
    } else {
      alert(data.detail || data.error || 'Failed to save credentials file');
      if (btnLabel) btnLabel.innerText = 'Choose credentials.json';
    }
  } catch (err) {
    alert('Error uploading credentials: ' + err.message);
    if (btnLabel) btnLabel.innerText = 'Choose credentials.json';
  }
}

async function saveManualOAuthCredentials() {
  const clientId = document.getElementById('oauthClientIdInput')?.value.trim();
  const clientSecret = document.getElementById('oauthClientSecretInput')?.value.trim();

  if (!clientId || !clientSecret) {
    alert('Please enter both your Google Client ID and Client Secret.');
    return;
  }

  try {
    const res = await fetch('/api/oauth/save-credentials', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ client_id: clientId, client_secret: clientSecret })
    });
    const data = await res.json();
    if (data.success) {
      if (data.auth_url && data.auth_url.startsWith('http')) {
        window.location.href = data.auth_url;
      } else {
        alert('Google credentials saved! Redirecting to Google Sign-In...');
        triggerLiveGoogleLogin();
      }
    } else {
      alert(data.detail || data.error || 'Failed to save credentials.');
    }
  } catch (err) {
    alert('Error saving credentials: ' + err.message);
  }
}

async function triggerLiveGoogleLogin() {
  try {
    const res = await fetch('/api/oauth/login');
    const data = await res.json();
    if (data.has_credentials && data.auth_url && data.auth_url.startsWith('http')) {
      window.location.href = data.auth_url;
    } else {
      // Open modal and show credentials setup box
      openGoogleAuthModal();
      const box = document.getElementById('credentialsSetupBox');
      if (box && box.classList.contains('hidden')) {
        toggleCredentialsSetup();
      }
    }
  } catch (err) {
    openGoogleAuthModal();
    toggleCredentialsSetup();
  }
}

async function submitCustomEmailFromChat() {
  const input = document.getElementById('chatUserEmailInput');
  const email = input ? input.value.trim() : '';
  if (!email || !email.includes('@')) {
    alert('Please enter a valid Gmail or Workspace email address (e.g. name@gmail.com).');
    return;
  }
  await connectUserEmail(email);
}

async function connectUserEmail(email) {
  try {
    const res = await fetch('/api/oauth/connect', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ email })
    });
    const data = await res.json();
    closeGoogleAuthModal();
    checkOAuthStatus();
    loadSandboxData(true);
    if (data.success) {
      appendAIMessage(`✅ **Account Workspace Set:** \`${email}\`\n\nTo view live messages directly from your Gmail inbox, click **Google Auth** &rarr; **Sign In with Google** to authorize.`, []);
    } else {
      appendAIMessage(`⚠️ **Connection Failed:** ${data.error || 'Invalid email address.'}`, []);
    }
  } catch (err) {
    closeGoogleAuthModal();
    appendAIMessage(`⚠️ **Connection Error:** ${err.message}`, []);
  }
}

async function disconnectGoogleAccount() {
  try {
    await fetch('/api/oauth/disconnect', { method: 'POST' });
    closeGoogleAuthModal();
    checkOAuthStatus();
    appendAIMessage('🔄 Switched back to **Sandbox Mode (Mock Data)**. You can connect another Gmail account anytime.', []);
  } catch (err) {
    console.error('Failed to disconnect:', err);
  }
}

// Check OAuth Status
async function checkOAuthStatus() {
  try {
    const res = await fetch('/api/oauth/status');
    const data = await res.json();
    const badge = document.getElementById('authStatusBadge');
    const text = document.getElementById('authStatusText');
    const btn = document.getElementById('connectGoogleBtn');

    if (data.is_authenticated) {
      badge.className = 'flex items-center space-x-2 px-3 py-1.5 rounded-xl bg-emerald-500/15 border border-emerald-500/40 text-xs shadow-sm';
      text.className = 'text-emerald-500 font-semibold';
      text.innerText = 'Connected: ' + (data.user_email || 'Google Workspace');
      btn.innerHTML = '<i data-lucide="check-circle" class="w-3.5 h-3.5 text-emerald-400"></i><span>Connected</span>';
      btn.className = 'flex items-center space-x-1.5 px-3.5 py-1.5 rounded-xl bg-emerald-600/20 border border-emerald-500/40 text-emerald-400 text-xs font-bold transition';
    } else {
      badge.className = 'flex items-center space-x-2 px-3 py-1.5 rounded-xl theme-card theme-border text-xs shadow-sm';
      text.className = 'theme-text-secondary font-medium';
      text.innerText = 'Sandbox Mode (Mock Data)';
      btn.innerHTML = '<i data-lucide="link-2" class="w-3.5 h-3.5"></i><span>Google Auth</span>';
      btn.className = 'flex items-center space-x-1.5 px-3.5 py-1.5 rounded-xl bg-gradient-to-r from-pink-600 to-rose-600 hover:from-pink-500 hover:to-rose-500 text-white text-xs font-bold shadow-md shadow-pink-500/25 transition';
    }
    if (window.lucide) lucide.createIcons();
  } catch (err) {
    console.error('Failed to check OAuth status:', err);
  }
}

// Speech Recognition (Voice Input)
function initSpeechRecognition() {
  const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
  if (!SpeechRecognition) return;

  recognition = new SpeechRecognition();
  recognition.continuous = false;
  recognition.interimResults = false;
  recognition.lang = 'en-US';

  recognition.onstart = () => {
    isRecording = true;
    updateMicButtonState(true);
  };

  recognition.onresult = (event) => {
    const transcript = event.results[0][0].transcript;
    const input = document.getElementById('chatInput');
    input.value = transcript;
    updateMicButtonState(false);
    handleChatSubmit(new Event('submit'));
  };

  recognition.onerror = (event) => {
    console.warn('Speech recognition error:', event.error);
    updateMicButtonState(false);
  };

  recognition.onend = () => {
    isRecording = false;
    updateMicButtonState(false);
  };
}

function toggleVoiceRecognition() {
  if (!recognition) {
    alert('Voice input is not supported in this browser. Please use Google Chrome or Microsoft Edge.');
    return;
  }
  if (isRecording) {
    recognition.stop();
  } else {
    try {
      recognition.start();
    } catch (e) {
      console.warn('Mic start error:', e);
    }
  }
}

function updateMicButtonState(recording) {
  const btn = document.getElementById('micBtn');
  if (recording) {
    btn.classList.add('bg-pink-600', 'text-white', 'animate-pulse');
    btn.classList.remove('theme-card', 'theme-text-secondary');
  } else {
    btn.classList.remove('bg-pink-600', 'text-white', 'animate-pulse');
    btn.classList.add('theme-card', 'theme-text-secondary');
  }
}

// Text-to-Speech (Audio Output)
function speakText(text) {
  if (!window.speechSynthesis) return;
  window.speechSynthesis.cancel();

  const cleanText = text
    .replace(/[#*_`>~-]/g, '')
    .replace(/\[([^\]]+)\]\([^)]+\)/g, '$1')
    .replace(/\n+/g, '. ');

  const utterance = new SpeechSynthesisUtterance(cleanText);
  utterance.rate = 1.05;
  utterance.pitch = 1.0;
  window.speechSynthesis.speak(utterance);
}

// Export Conversation Transcript as Markdown File
function exportConversationTranscript() {
  if (conversationTranscript.length === 0) {
    alert('No conversation messages to export yet.');
    return;
  }

  let mdContent = `# Larvi AI Agent — Conversation Transcript\n\n`;
  mdContent += `**Date:** ${new Date().toLocaleString()}\n`;
  mdContent += `**Session ID:** \`${currentSessionId}\`\n\n---\n\n`;

  conversationTranscript.forEach((turn, idx) => {
    mdContent += `### Turn ${idx + 1}: ${turn.role} (${turn.time})\n\n`;
    mdContent += `${turn.content}\n\n---\n\n`;
  });

  const blob = new Blob([mdContent], { type: 'text/markdown' });
  const url = URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = url;
  a.download = `larvi_transcript_${Date.now()}.md`;
  a.click();
  URL.revokeObjectURL(url);
}

// Load Sandbox / Live Data with Refresh Loading Animation
let cachedEmailsMap = {};

async function loadSandboxData(isRefresh = false) {
  const emailRefreshBtn = document.querySelector('#tabEmails button i[data-lucide="refresh-cw"]');
  const calRefreshBtn = document.querySelector('#tabCalendar button i[data-lucide="refresh-cw"]');

  if (isRefresh) {
    if (emailRefreshBtn) emailRefreshBtn.classList.add('animate-spin');
    if (calRefreshBtn) calRefreshBtn.classList.add('animate-spin');
  }

  try {
    const [mailboxRes, calendarRes] = await Promise.all([
      fetch('/api/mailbox/emails').then(r => r.json()),
      fetch('/api/calendar/events').then(r => r.json())
    ]);

    // Store in cache for instant detail viewing
    cachedEmailsMap = {};
    const emails = mailboxRes.emails || [];
    emails.forEach(e => { cachedEmailsMap[e.id] = e; });

    renderEmails(emails, mailboxRes.mode, mailboxRes.error);
    renderEvents(calendarRes.events || [], calendarRes.mode, calendarRes.error);

    const emailCount = emails.length;
    const eventCount = (calendarRes.events || []).length;

    const emailCountEl = document.getElementById('emailCount');
    const eventCountEl = document.getElementById('eventCount');
    if (emailCountEl) emailCountEl.innerText = emailCount;
    if (eventCountEl) eventCountEl.innerText = eventCount;

    const heroEmail = document.getElementById('heroEmailCount');
    const heroEvent = document.getElementById('heroEventCount');
    if (heroEmail) heroEmail.innerText = emailCount;
    if (heroEvent) heroEvent.innerText = eventCount;

  } catch (err) {
    console.error('Failed to load data:', err);
    renderEmails([], 'error', err.message);
  } finally {
    if (isRefresh) {
      setTimeout(() => {
        if (emailRefreshBtn) emailRefreshBtn.classList.remove('animate-spin');
        if (calRefreshBtn) calRefreshBtn.classList.remove('animate-spin');
      }, 500);
    }
  }
}

// Reset Sandbox Store
async function resetSandboxData() {
  if (!confirm('Reset all sandbox emails, drafts, and events back to default seed data?')) return;
  try {
    await fetch('/api/sandbox/reset', { method: 'POST' });
    await loadSandboxData(true);
    appendAIMessage('🔄 Sandbox database has been reset to default state.', []);
  } catch (err) {
    alert('Failed to reset sandbox: ' + err.message);
  }
}

// Switch Right Column Tabs
function switchTab(tabName) {
  const tabEmails = document.getElementById('tabEmails');
  const tabCalendar = document.getElementById('tabCalendar');
  const tabArch = document.getElementById('tabArch');

  const btnEmails = document.getElementById('tabBtnEmails');
  const btnCalendar = document.getElementById('tabBtnCalendar');
  const btnArch = document.getElementById('tabBtnArch');

  tabEmails.classList.add('hidden');
  tabCalendar.classList.add('hidden');
  tabArch.classList.add('hidden');

  btnEmails.className = 'flex-1 py-3.5 px-3 text-center border-b-2 border-transparent theme-text-muted hover:theme-text-primary flex items-center justify-center space-x-1.5';
  btnCalendar.className = 'flex-1 py-3.5 px-3 text-center border-b-2 border-transparent theme-text-muted hover:theme-text-primary flex items-center justify-center space-x-1.5';
  btnArch.className = 'flex-1 py-3.5 px-3 text-center border-b-2 border-transparent theme-text-muted hover:theme-text-primary flex items-center justify-center space-x-1.5';

  if (tabName === 'emails') {
    tabEmails.classList.remove('hidden');
    btnEmails.className = 'flex-1 py-3.5 px-3 text-center border-b-2 border-pink-500 text-pink-500 font-bold flex items-center justify-center space-x-1.5';
  } else if (tabName === 'calendar') {
    tabCalendar.classList.remove('hidden');
    btnCalendar.className = 'flex-1 py-3.5 px-3 text-center border-b-2 border-purple-500 text-purple-500 font-bold flex items-center justify-center space-x-1.5';
  } else if (tabName === 'arch') {
    tabArch.classList.remove('hidden');
    btnArch.className = 'flex-1 py-3.5 px-3 text-center border-b-2 border-rose-500 text-rose-500 font-bold flex items-center justify-center space-x-1.5';
  }
  if (window.lucide) lucide.createIcons();
}

// Render Mailbox Cards
function renderEmails(emails, mode = 'sandbox', error = null) {
  const container = document.getElementById('emailListContainer');

  if (mode === 'needs_oauth') {
    container.innerHTML = `
      <div class="p-5 rounded-2xl theme-card border theme-border space-y-3.5 glow-card">
        <div class="flex items-center space-x-3">
          <div class="w-9 h-9 rounded-xl bg-gradient-to-tr from-pink-600 to-rose-600 flex items-center justify-center text-white shadow-md">
            <i data-lucide="shield-alert" class="w-4 h-4"></i>
          </div>
          <div>
            <div class="font-bold text-xs theme-text-primary">Google Authorization Needed</div>
            <div class="text-[11px] text-pink-500 font-medium">${escapeHtml(error || 'Live Inbox Sync')}</div>
          </div>
        </div>
        <p class="text-xs theme-text-secondary leading-relaxed">
          Google security requires OAuth 2.0 consent to read messages from your live Gmail inbox.
        </p>
        <button onclick="triggerLiveGoogleLogin()" class="w-full py-2.5 rounded-xl bg-gradient-to-r from-pink-600 to-rose-600 hover:from-pink-500 hover:to-rose-500 text-white font-bold text-xs shadow-md transition flex items-center justify-center space-x-2">
          <i data-lucide="log-in" class="w-3.5 h-3.5"></i>
          <span>Sign In with Google (OAuth)</span>
        </button>
      </div>
    `;
    if (window.lucide) lucide.createIcons();
    return;
  }

  if (error) {
    container.innerHTML = `
      <div class="p-4 rounded-2xl bg-rose-500/10 border border-rose-500/30 text-rose-500 text-xs space-y-2">
        <div class="flex items-center space-x-2 font-bold">
          <i data-lucide="alert-circle" class="w-4 h-4"></i>
          <span>Gmail Access Notice</span>
        </div>
        <p class="leading-relaxed theme-text-secondary">${escapeHtml(error)}</p>
        <button onclick="openGoogleAuthModal()" class="px-3 py-1.5 rounded-xl bg-pink-600 hover:bg-pink-500 text-white font-bold text-[11px] shadow-sm transition">
          Reconnect Google Account
        </button>
      </div>
    `;
    if (window.lucide) lucide.createIcons();
    return;
  }

  if (!emails || emails.length === 0) {
    container.innerHTML = `
      <div class="p-6 text-center space-y-2 theme-card rounded-2xl theme-border">
        <p class="text-xs theme-text-muted italic">No emails found in this mailbox.</p>
        <button onclick="loadSandboxData(true)" class="text-xs text-pink-500 hover:underline font-semibold">
          🔄 Refresh Inbox
        </button>
      </div>
    `;
    return;
  }

  container.innerHTML = emails.map(e => {
    const labelsHtml = (e.labels || [])
      .filter(l => !['UNREAD', 'INBOX', 'CATEGORY_PERSONAL'].includes(l))
      .slice(0, 2)
      .map(l => `<span class="px-1.5 py-0.5 rounded text-[9px] font-semibold bg-slate-500/10 theme-text-muted border theme-border">${escapeHtml(l)}</span>`)
      .join(' ');

    return `
      <div onclick="openEmailDetailModal('${escapeHtml(e.id)}')" class="p-3.5 rounded-2xl theme-card theme-border text-xs space-y-1.5 glow-card cursor-pointer hover:border-pink-500/60 transition group">
        <div class="flex items-center justify-between">
          <div class="flex items-center space-x-1.5 truncate max-w-[210px]">
            <span class="font-bold theme-text-primary group-hover:text-pink-500 transition">${escapeHtml(e.from_name || e.from)}</span>
            ${labelsHtml}
          </div>
          ${e.is_unread ? '<span class="px-2 py-0.5 rounded-full text-[10px] font-bold bg-pink-500/20 text-pink-500 border border-pink-500/40 shrink-0">UNREAD</span>' : '<span class="text-[10px] theme-text-muted shrink-0">Read</span>'}
        </div>
        <div class="theme-text-primary font-semibold truncate">${escapeHtml(e.subject)}</div>
        <div class="theme-text-muted line-clamp-2 text-[11px] leading-relaxed">${escapeHtml(e.snippet || e.body || '')}</div>
        <div class="flex items-center justify-between pt-2 border-t theme-border text-[10px] theme-text-muted">
          <span>${escapeHtml(e.date || '')}</span>
          <div class="flex items-center space-x-1.5" onclick="event.stopPropagation()">
            <button onclick="sendQuickPrompt('Draft a reply to ${escapeHtml(e.from_name || e.from)} regarding: ${escapeHtml(e.subject)}')" class="px-2 py-1 rounded-lg bg-pink-500/15 hover:bg-pink-500/30 border border-pink-500/40 text-pink-500 transition font-semibold">
              Draft Reply
            </button>
            <button onclick="sendQuickPrompt('Find email from ${escapeHtml(e.from_name || e.from)} and add that meeting to my calendar')" class="px-2 py-1 rounded-lg bg-purple-500/15 hover:bg-purple-500/30 border border-purple-500/40 text-purple-500 transition font-semibold">
              Add Meeting
            </button>
          </div>
        </div>
      </div>
    `;
  }).join('');
  if (window.lucide) lucide.createIcons();
}

// Open Full Email Details Modal
async function openEmailDetailModal(emailId) {
  const modal = document.getElementById('emailDetailModal');
  if (!modal) return;

  // Check cached email first for fast display
  let email = cachedEmailsMap[emailId];

  if (!email) {
    try {
      const res = await fetch(`/api/mailbox/email/${emailId}`);
      const data = await res.json();
      if (data.success) {
        email = data.email;
      }
    } catch (e) {
      console.warn('Failed to fetch full email:', e);
    }
  }

  if (!email) {
    alert('Could not load email details.');
    return;
  }

  document.getElementById('modalEmailSubject').innerText = email.subject || '(No Subject)';
  document.getElementById('modalEmailFrom').innerText = email.from || 'Unknown';
  document.getElementById('modalEmailTo').innerText = email.to || 'Me';
  document.getElementById('modalEmailDate').innerText = email.date || '';
  document.getElementById('modalEmailBody').innerText = email.body || email.snippet || '(No content available)';

  const unreadBadge = document.getElementById('modalEmailUnreadBadge');
  if (unreadBadge) {
    if (email.is_unread) {
      unreadBadge.className = 'px-2.5 py-0.5 rounded-full text-[10px] font-bold bg-pink-500/20 text-pink-500 border border-pink-500/40';
      unreadBadge.innerText = 'UNREAD';
    } else {
      unreadBadge.className = 'px-2.5 py-0.5 rounded-full text-[10px] font-medium theme-card theme-border theme-text-muted';
      unreadBadge.innerText = 'READ';
    }
  }

  const labelsContainer = document.getElementById('modalEmailLabels');
  if (labelsContainer) {
    labelsContainer.innerHTML = (email.labels || [])
      .filter(l => !['UNREAD', 'INBOX'].includes(l))
      .map(l => `<span class="px-2 py-0.5 rounded-md text-[10px] font-semibold bg-slate-500/15 theme-text-secondary border theme-border">${escapeHtml(l)}</span>`)
      .join(' ');
  }

  // Configure action buttons
  const replyBtn = document.getElementById('modalReplyBtn');
  const calBtn = document.getElementById('modalCalendarBtn');

  if (replyBtn) {
    replyBtn.onclick = () => {
      closeEmailDetailModal();
      sendQuickPrompt(`Draft a polite reply to ${email.from_name || email.from} regarding their email '${email.subject}'.`);
    };
  }

  if (calBtn) {
    calBtn.onclick = () => {
      closeEmailDetailModal();
      sendQuickPrompt(`Find the email from ${email.from_name || email.from} about '${email.subject}' and schedule that meeting on my calendar.`);
    };
  }

  modal.classList.remove('hidden');
  if (window.lucide) lucide.createIcons();
}

function closeEmailDetailModal() {
  const modal = document.getElementById('emailDetailModal');
  if (modal) modal.classList.add('hidden');
}

// Render Calendar Agenda Cards
function renderEvents(events, mode = 'sandbox', error = null) {
  const container = document.getElementById('eventListContainer');

  if (mode === 'needs_oauth') {
    container.innerHTML = `
      <div class="p-5 rounded-2xl theme-card border theme-border space-y-3.5 glow-card">
        <div class="flex items-center space-x-3">
          <div class="w-9 h-9 rounded-xl bg-gradient-to-tr from-purple-600 to-pink-600 flex items-center justify-center text-white shadow-md">
            <i data-lucide="calendar" class="w-4 h-4"></i>
          </div>
          <div>
            <div class="font-bold text-xs theme-text-primary">Google Calendar Authorization</div>
            <div class="text-[11px] text-purple-500 font-medium">${escapeHtml(error || 'Live Calendar Sync')}</div>
          </div>
        </div>
        <p class="text-xs theme-text-secondary leading-relaxed">
          Sign in with your Google account to view and sync your live Google Calendar agenda.
        </p>
        <button onclick="triggerLiveGoogleLogin()" class="w-full py-2.5 rounded-xl bg-gradient-to-r from-purple-600 to-pink-600 hover:from-purple-500 hover:to-pink-500 text-white font-bold text-xs shadow-md transition flex items-center justify-center space-x-2">
          <i data-lucide="log-in" class="w-3.5 h-3.5"></i>
          <span>Authorize Google Calendar</span>
        </button>
      </div>
    `;
    if (window.lucide) lucide.createIcons();
    return;
  }

  if (error) {
    container.innerHTML = `
      <div class="p-4 rounded-2xl bg-purple-500/10 border border-purple-500/30 text-purple-500 text-xs space-y-2">
        <div class="flex items-center space-x-2 font-bold">
          <i data-lucide="alert-circle" class="w-4 h-4"></i>
          <span>Calendar Access Notice</span>
        </div>
        <p class="leading-relaxed theme-text-secondary">${escapeHtml(error)}</p>
      </div>
    `;
    if (window.lucide) lucide.createIcons();
    return;
  }

  if (!events || events.length === 0) {
    container.innerHTML = `
      <div class="p-6 text-center space-y-2 theme-card rounded-2xl theme-border">
        <p class="text-xs theme-text-muted italic">No upcoming events scheduled.</p>
        <button onclick="loadSandboxData(true)" class="text-xs text-purple-500 hover:underline font-semibold">
          🔄 Refresh Calendar
        </button>
      </div>
    `;
    return;
  }

  container.innerHTML = events.map(ev => {
    let timeLabel = `${ev.start} – ${ev.end}`;
    try {
      const st = new Date(ev.start);
      const et = new Date(ev.end);
      if (!isNaN(st.getTime())) {
        timeLabel = `${st.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })} – ${et.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })} (${st.toLocaleDateString([], { month: 'short', day: 'numeric' })})`;
      }
    } catch (e) {}

    return `
      <div class="p-3.5 rounded-2xl theme-card theme-border text-xs space-y-1.5 glow-card">
        <div class="flex items-center justify-between">
          <span class="font-bold theme-text-primary truncate max-w-[210px]">${escapeHtml(ev.summary || 'Untitled Event')}</span>
          <span class="px-2 py-0.5 rounded-full text-[10px] font-bold bg-purple-500/20 text-purple-500 border border-purple-500/40">Confirmed</span>
        </div>
        <div class="text-pink-500 font-semibold flex items-center space-x-1">
          <i data-lucide="clock" class="w-3.5 h-3.5 inline"></i>
          <span>${escapeHtml(timeLabel)}</span>
        </div>
        ${ev.location ? `<div class="theme-text-muted flex items-center space-x-1"><i data-lucide="map-pin" class="w-3 h-3 text-pink-500"></i><span>${escapeHtml(ev.location)}</span></div>` : ''}
        ${ev.attendees && ev.attendees.length > 0 ? `<div class="theme-text-muted text-[11px]">👥 ${escapeHtml(ev.attendees.join(', '))}</div>` : ''}
        <div class="flex items-center justify-end space-x-1.5 pt-2 border-t theme-border">
          <button onclick="sendQuickPrompt('Move the meeting \'${escapeHtml(ev.summary)}\' to 5 PM')" class="px-2 py-1 rounded-lg theme-card theme-border hover:border-pink-500 theme-text-secondary hover:theme-text-primary transition font-medium">
            Reschedule to 5 PM
          </button>
          <button onclick="sendQuickPrompt('Cancel the meeting \'${escapeHtml(ev.summary)}\'')" class="px-2 py-1 rounded-lg bg-rose-500/15 hover:bg-rose-500/30 border border-rose-500/40 text-rose-500 transition font-medium">
            Cancel
          </button>
        </div>
      </div>
    `;
  }).join('');
  if (window.lucide) lucide.createIcons();
}

// Chat Submission Handler
async function handleChatSubmit(e) {
  if (e) e.preventDefault();
  const input = document.getElementById('chatInput');
  const message = input.value.trim();
  if (!message) return;

  input.value = '';
  appendUserMessage(message);
  conversationTranscript.push({ role: 'User', content: message, time: new Date().toLocaleTimeString() });

  const loadingId = appendLoadingIndicator();

  try {
    const res = await fetch('/api/chat', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        message: message,
        session_id: currentSessionId
      })
    });

    const data = await res.json();
    removeLoadingIndicator(loadingId);

    if (data.requires_confirmation) {
      showConfirmationBanner(data.confirmation_id, data.action_description || data.response);
    }

    appendAIMessage(data.response, data.traces || [], data);
    conversationTranscript.push({ role: 'Larvi AI', content: data.response, time: new Date().toLocaleTimeString() });

    loadSandboxData();

  } catch (err) {
    removeLoadingIndicator(loadingId);
    appendAIMessage(`⚠️ **Connection Error:** Could not reach backend server (${err.message}).`, []);
  }
}

function sendQuickPrompt(promptText) {
  const input = document.getElementById('chatInput');
  input.value = promptText;
  handleChatSubmit(new Event('submit'));
}

// Safety Confirmation Controls
function showConfirmationBanner(confirmationId, description) {
  currentPendingConfirmation = confirmationId;
  const banner = document.getElementById('confirmationBanner');
  const title = document.getElementById('confirmTitle');
  const desc = document.getElementById('confirmDescription');

  title.innerText = 'Action Verification Required';
  desc.innerText = description;
  banner.classList.remove('hidden');
  if (window.lucide) lucide.createIcons();
}

function hideConfirmationBanner() {
  currentPendingConfirmation = null;
  const banner = document.getElementById('confirmationBanner');
  banner.classList.add('hidden');
}

async function respondConfirmation(approved) {
  if (!currentPendingConfirmation) return;
  const confId = currentPendingConfirmation;
  hideConfirmationBanner();

  const loadingId = appendLoadingIndicator();

  try {
    const res = await fetch('/api/confirm', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        session_id: currentSessionId,
        confirmation_id: confId,
        approved: approved
      })
    });
    const data = await res.json();
    removeLoadingIndicator(loadingId);

    appendAIMessage(data.message, data.traces || [], data);
    conversationTranscript.push({ role: 'Larvi AI', content: data.message, time: new Date().toLocaleTimeString() });
    loadSandboxData();
  } catch (err) {
    removeLoadingIndicator(loadingId);
    appendAIMessage(`⚠️ Confirmation failed: ${err.message}`, []);
  }
}

// Render Messages & Traces
function appendUserMessage(text) {
  const container = document.getElementById('chatMessages');
  const div = document.createElement('div');
  div.className = 'flex justify-end';
  div.innerHTML = `
    <div class="chat-bubble-user px-4 py-3 max-w-xl text-sm leading-relaxed shadow-lg">
      ${escapeHtml(text)}
    </div>
  `;
  container.appendChild(div);
  scrollToBottom();
}

function appendAIMessage(markdownText, traces = [], meta = {}) {
  const container = document.getElementById('chatMessages');
  const div = document.createElement('div');
  div.className = 'flex items-start space-x-3.5';

  let tracesHtml = '';
  if (traces && traces.length > 0) {
    const traceItems = traces.map((t, idx) => `
      <div class="trace-step p-2.5 rounded-xl theme-card theme-border text-[11px] font-mono space-y-1 mb-1.5">
        <div class="flex items-center justify-between text-pink-500 font-bold">
          <span>Step ${idx + 1}: ${t.agent || 'MasterAgent'} &rarr; ${t.action || t.phase || 'Reasoning'}</span>
        </div>
        ${t.thought ? `<div class="theme-text-primary">💡 <em>${escapeHtml(t.thought)}</em></div>` : ''}
        ${t.input ? `<div class="theme-text-muted">Input: <code>${escapeHtml(JSON.stringify(t.input))}</code></div>` : ''}
        ${t.output ? `<div class="theme-text-muted">Result: <code>${escapeHtml(typeof t.output === 'object' ? JSON.stringify(t.output) : String(t.output))}</code></div>` : ''}
      </div>
    `).join('');

    tracesHtml = `
      <details class="mt-3.5 pt-2.5 border-t theme-border text-xs">
        <summary class="cursor-pointer text-pink-500 hover:text-pink-600 font-bold flex items-center space-x-1.5 select-none">
          <span>🔍 View Multi-Agent Reasoning Trace (${traces.length} steps)</span>
        </summary>
        <div class="mt-3 space-y-1">
          ${traceItems}
        </div>
      </details>
    `;
  }

  // Confidence & Intent Badge
  let confidenceHtml = '';
  if (meta && meta.intent_label) {
    const confScore = Math.round((meta.confidence || 0.95) * 100);
    confidenceHtml = `
      <div class="flex items-center space-x-2 mb-2 pb-1.5 border-b theme-border text-[11px]">
        <span class="px-2.5 py-0.5 rounded-full font-bold bg-pink-500/15 text-pink-500 border border-pink-500/30">
          🎯 ${escapeHtml(meta.intent_label)}
        </span>
        <span class="theme-text-muted font-medium">Confidence: <strong class="text-emerald-500">${confScore}%</strong></span>
      </div>
    `;
  }

  const parsedContent = window.marked ? marked.parse(markdownText) : markdownText;
  const msgId = 'msg_' + Date.now();

  div.innerHTML = `
    <div class="w-8 h-8 rounded-xl bg-gradient-to-tr from-pink-600 to-purple-600 flex items-center justify-center shrink-0 mt-1 shadow-md shadow-pink-500/20">
      <i data-lucide="sparkles" class="w-4 h-4 text-white"></i>
    </div>
    <div class="chat-bubble-ai p-4 max-w-2xl text-sm leading-relaxed w-full relative group">
      <div class="flex items-center justify-between pb-1 mb-1">
        <span class="text-[11px] font-bold text-pink-500">Larvi Assistant</span>
        <button onclick="speakText(document.getElementById('${msgId}').dataset.raw)" title="Read aloud" class="p-1 rounded-lg theme-card theme-border hover:border-pink-500 theme-text-muted hover:text-pink-500 transition">
          <i data-lucide="volume-2" class="w-3.5 h-3.5"></i>
        </button>
      </div>
      ${confidenceHtml}
      <div id="${msgId}" data-raw="${escapeHtml(markdownText)}" class="prose prose-sm max-w-none">
        ${parsedContent}
      </div>
      ${tracesHtml}
    </div>
  `;

  container.appendChild(div);
  if (window.lucide) lucide.createIcons();
  scrollToBottom();
}

function appendLoadingIndicator() {
  const container = document.getElementById('chatMessages');
  const id = 'loading_' + Date.now();
  const div = document.createElement('div');
  div.id = id;
  div.className = 'flex items-start space-x-3.5';
  div.innerHTML = `
    <div class="w-8 h-8 rounded-xl bg-pink-500/20 border border-pink-500/40 flex items-center justify-center shrink-0 mt-1 animate-pulse">
      <i data-lucide="sparkles" class="w-4 h-4 text-pink-500"></i>
    </div>
    <div class="chat-bubble-ai px-4 py-3 text-xs text-pink-500 flex items-center space-x-2">
      <div class="w-2 h-2 rounded-full bg-pink-500 animate-bounce"></div>
      <div class="w-2 h-2 rounded-full bg-pink-400 animate-bounce" style="animation-delay: 0.2s"></div>
      <div class="w-2 h-2 rounded-full bg-purple-400 animate-bounce" style="animation-delay: 0.4s"></div>
      <span class="ml-2 font-semibold">Larvi is planning & orchestrating subagents...</span>
    </div>
  `;
  container.appendChild(div);
  if (window.lucide) lucide.createIcons();
  scrollToBottom();
  return id;
}

function removeLoadingIndicator(id) {
  const el = document.getElementById(id);
  if (el) el.remove();
}

function scrollToBottom() {
  const container = document.getElementById('chatMessages');
  container.scrollTop = container.scrollHeight;
}

function escapeHtml(text) {
  if (!text) return '';
  return String(text)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#039;');
}
