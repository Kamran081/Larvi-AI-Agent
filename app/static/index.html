<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Larvi — AI Agent Workspace</title>
  <!-- Tailwind CSS -->
  <script src="https://cdn.tailwindcss.com"></script>
  <!-- Lucide Icons -->
  <script src="https://unpkg.com/lucide@latest"></script>
  <!-- Marked.js for Markdown -->
  <script src="https://cdn.jsdelivr.net/npm/marked/marked.min.js"></script>
  <link rel="stylesheet" href="/static/css/style.css">
  <script>
    // Synchronous Theme Init before DOM render to prevent flashing
    (function() {
      const savedTheme = localStorage.getItem('larvi-theme') || 'dark';
      if (savedTheme === 'rose-light') {
        document.documentElement.classList.add('theme-rose-light');
      } else {
        document.documentElement.classList.add('dark');
      }
    })();
  </script>
</head>
<body class="h-screen flex flex-col overflow-hidden theme-bg-main theme-text-primary antialiased">

  <!-- Top Navigation Header -->
  <header class="h-16 border-b theme-border theme-glass px-6 flex items-center justify-between shrink-0 z-20 transition-all duration-300">
    <div class="flex items-center space-x-3.5">
      <!-- Back to Home / Welcome Link -->
      <a href="/" title="Back to Welcome Screen" class="p-2 rounded-xl theme-card theme-border hover:border-pink-500 text-pink-500 transition shadow-sm flex items-center justify-center">
        <i data-lucide="arrow-left" class="w-4 h-4"></i>
      </a>

      <div class="w-9 h-9 rounded-2xl bg-gradient-to-tr from-pink-500 via-rose-500 to-purple-600 flex items-center justify-center shadow-md shadow-pink-500/25">
        <i data-lucide="sparkles" class="w-4 h-4 text-white animate-pulse"></i>
      </div>
      <div>
        <div class="flex items-center space-x-2">
          <h1 class="font-extrabold text-base theme-text-primary tracking-tight">Larvi Workspace</h1>
          <span class="text-[10px] px-2 py-0.5 rounded-full bg-pink-500/15 text-pink-500 font-bold border border-pink-500/30">Autonomous AI</span>
        </div>
        <p class="text-[11px] theme-text-muted">Multi-Agent Email & Calendar Orchestrator</p>
      </div>
    </div>

    <!-- Right Header Controls -->
    <div class="flex items-center space-x-2.5">
      
      <!-- Live Status Badge -->
      <div id="authStatusBadge" class="flex items-center space-x-2 px-3 py-1.5 rounded-xl theme-card theme-border text-xs shadow-sm">
        <span class="w-2.5 h-2.5 rounded-full bg-pink-500 pulse-pink"></span>
        <span id="authStatusText" class="theme-text-secondary font-medium">Sandbox Mode (Mock Data)</span>
      </div>

      <!-- Theme Switcher -->
      <button onclick="toggleTheme()" title="Toggle Theme (Rose Light / Midnight Dark)" class="p-2 rounded-xl theme-card theme-border hover:border-pink-500 text-pink-500 transition shadow-sm">
        <i data-lucide="palette" id="themeIcon" class="w-4 h-4"></i>
      </button>

      <!-- Google Connect Button -->
      <button id="connectGoogleBtn" onclick="openGoogleAuthModal()" class="flex items-center space-x-1.5 px-3.5 py-1.5 rounded-xl bg-gradient-to-r from-pink-600 to-rose-600 hover:from-pink-500 hover:to-rose-500 text-white text-xs font-bold shadow-md shadow-pink-500/25 transition">
        <i data-lucide="link-2" class="w-3.5 h-3.5"></i>
        <span>Google Auth</span>
      </button>

      <!-- Export Conversation Transcript -->
      <button onclick="exportConversationTranscript()" title="Export conversation log" class="p-2 rounded-xl theme-card theme-border hover:border-pink-500 theme-text-muted hover:theme-text-primary transition">
        <i data-lucide="download" class="w-4 h-4"></i>
      </button>

      <!-- Reset Sandbox Database -->
      <button onclick="resetSandboxData()" title="Reset mock emails and events" class="p-2 rounded-xl theme-card theme-border hover:border-pink-500 theme-text-muted hover:theme-text-primary transition">
        <i data-lucide="rotate-ccw" class="w-4 h-4"></i>
      </button>
    </div>
  </header>

  <!-- Main Workspace -->
  <main class="flex-1 flex overflow-hidden">
    
    <!-- Left Column: Interactive Chat & Agent Flow -->
    <section class="flex-1 flex flex-col border-r theme-border relative theme-bg-main">
      
      <!-- Quick Prompt Pills Bar -->
      <div class="px-5 py-2.5 theme-glass border-b theme-border flex items-center space-x-2 overflow-x-auto text-xs shrink-0">
        <span class="text-pink-500 flex items-center font-bold pl-1 shrink-0">
          <i data-lucide="zap" class="w-3.5 h-3.5 mr-1 text-pink-500"></i> Workflows:
        </span>
        <button onclick="sendQuickPrompt('Find the email from Ahmed about the project meeting and add that meeting to my calendar.')" class="whitespace-nowrap px-3 py-1.5 rounded-xl theme-card theme-border hover:border-pink-500 theme-text-primary hover:text-pink-500 transition flex items-center space-x-1.5 shadow-sm">
          <span class="text-pink-500 font-bold">WF 1:</span>
          <span>Ahmed's Email &rarr; Calendar Event</span>
        </button>
        <button onclick="sendQuickPrompt('Check if Ali emailed me. Check my availability tomorrow and draft a polite reply.')" class="whitespace-nowrap px-3 py-1.5 rounded-xl theme-card theme-border hover:border-pink-500 theme-text-primary hover:text-pink-500 transition flex items-center space-x-1.5 shadow-sm">
          <span class="text-purple-500 font-bold">WF 2:</span>
          <span>Ali's Request &rarr; Draft Reply</span>
        </button>
        <button onclick="sendQuickPrompt('Give me an executive briefing of my unread emails and today\'s meetings.')" class="whitespace-nowrap px-3 py-1.5 rounded-xl theme-card theme-border hover:border-pink-500 theme-text-primary hover:text-pink-500 transition flex items-center space-x-1.5 shadow-sm">
          <span class="text-rose-500 font-bold">WF 3:</span>
          <span>Daily Executive Briefing</span>
        </button>
        <button onclick="sendQuickPrompt('tell me about my upcoming meetings')" class="whitespace-nowrap px-3 py-1.5 rounded-xl theme-card theme-border hover:border-pink-500 theme-text-secondary hover:theme-text-primary transition">
          📅 Upcoming Agenda
        </button>
        <button onclick="sendQuickPrompt('Show me my latest emails')" class="whitespace-nowrap px-3 py-1.5 rounded-xl theme-card theme-border hover:border-pink-500 theme-text-secondary hover:theme-text-primary transition">
          📬 Latest Emails
        </button>
      </div>

      <!-- Chat Messages Scrollable Box -->
      <div id="chatMessages" class="flex-1 overflow-y-auto p-6 space-y-6">
        
        <!-- Welcome Hero Card -->
        <div class="p-5 rounded-2xl theme-card theme-border shadow-lg max-w-3xl">
          <div class="flex items-start space-x-3.5">
            <div class="w-10 h-10 rounded-2xl bg-pink-500/20 border border-pink-500/40 flex items-center justify-center shrink-0 mt-0.5">
              <i data-lucide="sparkles" class="w-5 h-5 text-pink-500"></i>
            </div>
            <div>
              <h2 class="font-extrabold text-base theme-text-primary">Larvi AI Workspace is Ready 💖</h2>
              <p class="text-xs theme-text-muted mt-1 leading-relaxed">
                I am your autonomous Email & Google Calendar assistant. I can analyze natural language requests, search your mailbox, check schedule availability, resolve conflicts, and coordinate multi-agent workflows.
              </p>
              
              <!-- Quick Stats Grid -->
              <div class="grid grid-cols-2 md:grid-cols-4 gap-2.5 mt-4 text-xs font-medium">
                <div class="p-2.5 rounded-xl theme-card theme-border flex items-center space-x-2">
                  <span class="text-pink-500 text-base">📬</span>
                  <div>
                    <div class="text-[10px] theme-text-muted">Mailbox</div>
                    <div class="font-bold theme-text-primary"><span id="heroEmailCount">4</span> Messages</div>
                  </div>
                </div>
                <div class="p-2.5 rounded-xl theme-card theme-border flex items-center space-x-2">
                  <span class="text-purple-500 text-base">📅</span>
                  <div>
                    <div class="text-[10px] theme-text-muted">Calendar</div>
                    <div class="font-bold theme-text-primary"><span id="heroEventCount">4</span> Events</div>
                  </div>
                </div>
                <div class="p-2.5 rounded-xl theme-card theme-border flex items-center space-x-2">
                  <span class="text-rose-500 text-base">⚡</span>
                  <div>
                    <div class="text-[10px] theme-text-muted">Workflows</div>
                    <div class="font-bold theme-text-primary">3 Multi-Agent</div>
                  </div>
                </div>
                <div class="p-2.5 rounded-xl theme-card theme-border flex items-center space-x-2">
                  <span class="text-emerald-500 text-base">🛡️</span>
                  <div>
                    <div class="text-[10px] theme-text-muted">Guardrails</div>
                    <div class="font-bold text-emerald-500">Active & Safe</div>
                  </div>
                </div>
              </div>

            </div>
          </div>
        </div>

      </div>

      <!-- Confirmation Banner (Interactive Safety Modal) -->
      <div id="confirmationBanner" class="hidden mx-6 mb-3 p-4 rounded-2xl bg-amber-500/15 border border-amber-500/50 text-amber-900 dark:text-amber-100 flex flex-col md:flex-row md:items-center justify-between gap-3 shadow-2xl backdrop-blur-md">
        <div class="flex items-start space-x-3">
          <div class="w-8 h-8 rounded-xl bg-amber-500/20 border border-amber-500/40 flex items-center justify-center shrink-0 mt-0.5">
            <i data-lucide="shield-alert" class="w-4 h-4 text-amber-500"></i>
          </div>
          <div>
            <div class="font-bold text-sm text-amber-600 dark:text-amber-300 flex items-center space-x-2">
              <span id="confirmTitle">Action Verification Required</span>
              <span class="px-2 py-0.5 rounded text-[10px] font-bold bg-amber-500/20 text-amber-600 dark:text-amber-200 border border-amber-500/40">Safety Guardrail</span>
            </div>
            <p class="text-xs text-amber-700 dark:text-amber-200/90 mt-0.5" id="confirmDescription">Are you sure you want to execute this operation?</p>
          </div>
        </div>
        <div class="flex items-center space-x-2.5 shrink-0">
          <button onclick="respondConfirmation(false)" class="px-4 py-2 rounded-xl theme-card theme-border hover:border-pink-500 text-xs font-semibold theme-text-primary transition">
            Reject Action
          </button>
          <button onclick="respondConfirmation(true)" class="px-4 py-2 rounded-xl bg-gradient-to-r from-amber-500 to-orange-500 hover:from-amber-600 hover:to-orange-600 text-slate-950 text-xs font-extrabold shadow-lg shadow-amber-500/20 transition flex items-center space-x-1.5">
            <i data-lucide="check" class="w-4 h-4"></i>
            <span>Approve & Execute</span>
          </button>
        </div>
      </div>

      <!-- Input Bar -->
      <div class="p-4 theme-glass border-t theme-border shrink-0">
        <form id="chatForm" onsubmit="handleChatSubmit(event)" class="flex items-center space-x-3">
          <input
            id="chatInput"
            type="text"
            placeholder="Type an instruction (e.g. 'tell me about my upcoming meetings' or 'add Ahmed\'s meeting to calendar')..."
            class="flex-1 theme-card border theme-border rounded-2xl px-5 py-3.5 text-sm focus:outline-none focus:border-pink-500 theme-text-primary placeholder-slate-400 shadow-inner"
            autocomplete="off"
          />
          <button
            type="button"
            id="micBtn"
            onclick="toggleVoiceRecognition()"
            title="Speak your prompt"
            class="p-3.5 rounded-2xl theme-card theme-border hover:border-pink-500 theme-text-secondary hover:text-pink-500 transition flex items-center justify-center shrink-0 shadow-sm"
          >
            <i data-lucide="mic" id="micIcon" class="w-4 h-4"></i>
          </button>
          <button
            type="submit"
            id="sendBtn"
            class="px-6 py-3.5 rounded-2xl bg-gradient-to-r from-pink-600 to-rose-600 hover:from-pink-500 hover:to-rose-500 text-white text-sm font-bold shadow-lg shadow-pink-600/30 transition flex items-center space-x-2 shrink-0"
          >
            <span>Send</span>
            <i data-lucide="send" class="w-4 h-4"></i>
          </button>
        </form>
      </div>

    </section>

    <!-- Right Column: Live Data Inspector & Architecture Visualizer -->
    <aside class="w-[430px] flex flex-col theme-glass shrink-0">
      
      <!-- Tab Headers -->
      <div class="flex border-b theme-border text-xs font-semibold theme-glass">
        <button id="tabBtnEmails" onclick="switchTab('emails')" class="flex-1 py-3.5 px-3 text-center border-b-2 border-pink-500 text-pink-500 font-bold flex items-center justify-center space-x-1.5">
          <i data-lucide="mail" class="w-4 h-4"></i>
          <span>Mailbox (<span id="emailCount">0</span>)</span>
        </button>
        <button id="tabBtnCalendar" onclick="switchTab('calendar')" class="flex-1 py-3.5 px-3 text-center border-b-2 border-transparent theme-text-muted hover:theme-text-primary flex items-center justify-center space-x-1.5">
          <i data-lucide="calendar" class="w-4 h-4"></i>
          <span>Calendar (<span id="eventCount">0</span>)</span>
        </button>
        <button id="tabBtnArch" onclick="switchTab('arch')" class="flex-1 py-3.5 px-3 text-center border-b-2 border-transparent theme-text-muted hover:theme-text-primary flex items-center justify-center space-x-1.5">
          <i data-lucide="layers" class="w-4 h-4"></i>
          <span>Architecture</span>
        </button>
      </div>

      <!-- Tab Content: Mailbox -->
      <div id="tabEmails" class="flex-1 overflow-y-auto p-4 space-y-3">
        <div class="flex items-center justify-between mb-1">
          <span class="text-[11px] font-bold text-pink-500 uppercase tracking-wider">Mailbox Messages</span>
          <button onclick="loadSandboxData(true)" class="text-xs text-pink-500 hover:underline flex items-center space-x-1 font-medium">
            <i data-lucide="refresh-cw" class="w-3 h-3"></i>
            <span>Refresh</span>
          </button>
        </div>
        <div id="emailListContainer" class="space-y-2.5">
          <!-- Populated dynamically -->
        </div>
      </div>

      <!-- Tab Content: Calendar -->
      <div id="tabCalendar" class="hidden flex-1 overflow-y-auto p-4 space-y-3">
        <div class="flex items-center justify-between mb-1">
          <span class="text-[11px] font-bold text-purple-500 uppercase tracking-wider">Calendar Agenda</span>
          <button onclick="loadSandboxData(true)" class="text-xs text-purple-500 hover:underline flex items-center space-x-1 font-medium">
            <i data-lucide="refresh-cw" class="w-3 h-3"></i>
            <span>Refresh</span>
          </button>
        </div>
        <div id="eventListContainer" class="space-y-2.5">
          <!-- Populated dynamically -->
        </div>
      </div>

      <!-- Tab Content: Architecture & Concepts -->
      <div id="tabArch" class="hidden flex-1 overflow-y-auto p-5 text-xs theme-text-secondary space-y-4">
        <div class="p-4 rounded-2xl theme-card theme-border shadow-md">
          <div class="font-bold text-pink-500 text-sm mb-2 flex items-center space-x-1.5">
            <i data-lucide="git-merge" class="w-4 h-4"></i>
            <span>Larvi Core Architecture</span>
          </div>
          <p class="theme-text-muted leading-relaxed">
            <strong>User</strong> &rarr; <strong>Larvi Master Agent</strong> &rarr; <strong>Specialized Subagents (Email / Calendar)</strong> &rarr; <strong>Tool Calling</strong> &rarr; <strong>Result Synthesis</strong>.
          </p>
        </div>

        <div class="p-4 rounded-2xl theme-card theme-border space-y-2.5 shadow-md">
          <div class="font-bold text-purple-500 text-sm flex items-center space-x-1.5">
            <i data-lucide="cpu" class="w-4 h-4"></i>
            <span>Agent Capabilities</span>
          </div>
          <div class="space-y-1.5 theme-text-muted">
            <p>• <strong>Master Agent:</strong> Intent routing, multi-turn entity memory (<em>"it", "him", "that meeting"</em>), safety guardrails.</p>
            <p>• <strong>Email Agent:</strong> search_emails, read_email, get_recent_emails, create_draft, send_email, reply_email.</p>
            <p>• <strong>Calendar Agent:</strong> get_events, search_events, check_availability, create_event, update_event, delete_event.</p>
          </div>
        </div>

        <div class="p-4 rounded-2xl theme-card theme-border space-y-2 shadow-md">
          <div class="font-bold text-rose-500 text-sm flex items-center space-x-1.5">
            <i data-lucide="shield-check" class="w-4 h-4"></i>
            <span>Safety & Confirmation Lifecycle</span>
          </div>
          <p class="theme-text-muted leading-relaxed">
            High-impact actions (sending external emails, cancelling meetings) are automatically intercepted and staged until confirmed by the user.
          </p>
        </div>
      </div>

    </aside>

  </main>

  <!-- Google Auth Modal -->
  <div id="googleAuthModal" class="hidden fixed inset-0 z-50 bg-black/75 backdrop-blur-md flex items-center justify-center p-4">
    <div class="theme-card theme-border rounded-3xl p-7 max-w-lg w-full shadow-2xl relative space-y-5 max-h-[92vh] overflow-y-auto">
      <button onclick="closeGoogleAuthModal()" class="absolute top-4 right-4 p-2 rounded-xl theme-card hover:border-pink-500 theme-text-muted hover:theme-text-primary transition">
        <i data-lucide="x" class="w-4 h-4"></i>
      </button>

      <div class="flex items-center space-x-3.5">
        <div class="w-11 h-11 rounded-2xl bg-gradient-to-tr from-pink-600 to-rose-600 flex items-center justify-center text-white shadow-md shadow-pink-500/25">
          <i data-lucide="key" class="w-5 h-5"></i>
        </div>
        <div>
          <h3 class="font-extrabold text-base theme-text-primary">Connect Google Account</h3>
          <p class="text-xs theme-text-muted">Live Gmail & Calendar Synchronization</p>
        </div>
      </div>

      <p class="text-xs theme-text-secondary leading-relaxed">
        Authenticate with your real Google Account to replace sandbox demo emails with your live Gmail inbox messages and calendar agenda.
      </p>

      <!-- Primary Action: Direct Google Sign-In -->
      <div class="space-y-3">
        <button
          id="directGoogleLoginBtn"
          onclick="triggerLiveGoogleLogin()"
          class="w-full flex items-center justify-center space-x-2.5 px-5 py-3.5 rounded-2xl bg-gradient-to-r from-pink-600 to-rose-600 hover:from-pink-500 hover:to-rose-500 text-white font-extrabold text-xs shadow-lg shadow-pink-600/25 transition"
        >
          <i data-lucide="log-in" class="w-4 h-4"></i>
          <span>Sign In with Google (OAuth 2.0)</span>
        </button>

        <div class="text-center">
          <button onclick="toggleCredentialsSetup()" class="text-[11px] text-pink-500 hover:underline font-semibold flex items-center justify-center mx-auto space-x-1">
            <i data-lucide="settings" class="w-3.5 h-3.5"></i>
            <span id="credsToggleText">Configure Google OAuth Credentials (Client ID / JSON)</span>
          </button>
        </div>
      </div>

      <!-- Expandable Google OAuth Credentials Setup -->
      <div id="credentialsSetupBox" class="hidden p-4 rounded-2xl theme-card border theme-border space-y-3.5 text-xs">
        <div class="font-bold text-pink-500 text-[11px] uppercase tracking-wider flex items-center justify-between">
          <span>OAuth 2.0 Client Setup</span>
          <span class="text-[10px] theme-text-muted font-normal">Google Cloud Console</span>
        </div>

        <!-- File Upload Method -->
        <div class="space-y-1.5">
          <label class="theme-text-muted block text-[11px]">Option A: Upload <code>credentials.json</code> file:</label>
          <div class="flex items-center space-x-2">
            <input type="file" id="credsFileInput" accept=".json" class="hidden" onchange="handleCredsFileUpload(event)" />
            <button onclick="document.getElementById('credsFileInput').click()" class="flex-1 px-4 py-2.5 rounded-xl theme-card theme-border hover:border-pink-500 theme-text-primary text-xs font-semibold flex items-center justify-center space-x-2 transition shadow-sm">
              <i data-lucide="upload" class="w-4 h-4 text-pink-500"></i>
              <span id="uploadBtnLabel">Choose credentials.json</span>
            </button>
          </div>
        </div>

        <div class="text-center text-[10px] theme-text-muted font-bold">— OR —</div>

        <!-- Manual Client ID & Secret Method -->
        <div class="space-y-2">
          <label class="theme-text-muted block text-[11px]">Option B: Enter Client ID & Client Secret:</label>
          <input
            id="oauthClientIdInput"
            type="text"
            placeholder="Google Client ID (e.g. 123456...apps.googleusercontent.com)"
            class="w-full theme-card border theme-border rounded-xl px-3.5 py-2.5 text-xs focus:outline-none focus:border-pink-500 theme-text-primary"
          />
          <input
            id="oauthClientSecretInput"
            type="password"
            placeholder="Google Client Secret (e.g. GOCSPX-...)"
            class="w-full theme-card border theme-border rounded-xl px-3.5 py-2.5 text-xs focus:outline-none focus:border-pink-500 theme-text-primary"
          />
          <button
            onclick="saveManualOAuthCredentials()"
            class="w-full py-2.5 rounded-xl bg-pink-600 hover:bg-pink-500 text-white font-bold text-xs transition shadow-sm"
          >
            Save & Start Google Sign-In
          </button>
        </div>

        <div class="text-[10px] theme-text-muted p-2.5 rounded-xl bg-slate-500/10 border theme-border leading-relaxed">
          💡 <strong>Redirect URI:</strong> Set <code>http://localhost:8000/api/auth/google/callback</code> in your Google Cloud Console Web Client credentials.
        </div>
      </div>

      <!-- Divider -->
      <div class="flex items-center space-x-3 my-1">
        <div class="flex-1 h-px theme-border border-t"></div>
        <span class="text-[10px] font-bold uppercase tracking-wider text-slate-500">OR</span>
        <div class="flex-1 h-px theme-border border-t"></div>
      </div>

      <!-- Manual Email Address Session Binding -->
      <div class="space-y-2">
        <label class="text-[11px] font-bold uppercase tracking-wider text-pink-500 block">Set Account Email:</label>
        <div class="flex items-center space-x-2">
          <input
            id="chatUserEmailInput"
            type="email"
            placeholder="e.g. yourname@gmail.com"
            class="flex-1 theme-card border theme-border rounded-2xl px-4 py-3 text-xs focus:outline-none focus:border-pink-500 theme-text-primary placeholder-slate-400 shadow-inner"
          />
          <button
            onclick="submitCustomEmailFromChat()"
            class="px-4 py-3 rounded-2xl bg-gradient-to-r from-pink-600 to-rose-600 hover:from-pink-500 hover:to-rose-500 text-white font-bold text-xs shadow-md transition shrink-0"
          >
            Set Account
          </button>
        </div>
      </div>

      <div class="pt-2 border-t theme-border flex items-center justify-between text-[11px] theme-text-muted">
        <span>🔒 Secure Session Auth</span>
        <button onclick="disconnectGoogleAccount()" class="text-rose-500 hover:underline font-semibold">Switch to Sandbox Mode</button>
      </div>
    </div>
  </div>

  <!-- Full Email Detail Viewer Modal -->
  <div id="emailDetailModal" class="hidden fixed inset-0 z-50 bg-black/75 backdrop-blur-md flex items-center justify-center p-4">
    <div class="theme-card theme-border rounded-3xl p-6 md:p-8 max-w-2xl w-full shadow-2xl relative space-y-4 max-h-[88vh] flex flex-col glow-card">
      <button onclick="closeEmailDetailModal()" class="absolute top-4 right-4 p-2 rounded-xl theme-card hover:border-pink-500 theme-text-muted hover:theme-text-primary transition">
        <i data-lucide="x" class="w-4 h-4"></i>
      </button>

      <!-- Email Header -->
      <div class="border-b theme-border pb-4 space-y-2 shrink-0">
        <div class="flex items-center justify-between gap-2">
          <div class="flex items-center space-x-2">
            <span id="modalEmailUnreadBadge" class="px-2.5 py-0.5 rounded-full text-[10px] font-bold bg-pink-500/20 text-pink-500 border border-pink-500/40">UNREAD</span>
            <div id="modalEmailLabels" class="flex items-center space-x-1"></div>
          </div>
          <span id="modalEmailDate" class="text-xs theme-text-muted font-medium"></span>
        </div>
        <h3 id="modalEmailSubject" class="text-base md:text-lg font-extrabold theme-text-primary leading-snug"></h3>
        <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-1 text-xs theme-text-secondary">
          <div>From: <strong id="modalEmailFrom" class="theme-text-primary"></strong></div>
          <div id="modalEmailToContainer" class="text-xs theme-text-muted">To: <span id="modalEmailTo"></span></div>
        </div>
      </div>

      <!-- Email Body Content (Scrollable) -->
      <div id="modalEmailBody" class="flex-1 overflow-y-auto p-4 rounded-2xl theme-card border theme-border text-xs md:text-sm theme-text-primary leading-relaxed whitespace-pre-wrap font-sans">
        <!-- Body loaded dynamically -->
      </div>

      <!-- Modal Footer Quick Actions -->
      <div class="pt-3 border-t theme-border flex flex-wrap items-center justify-between gap-2 shrink-0 text-xs">
        <div class="flex items-center space-x-2">
          <button id="modalReplyBtn" class="px-4 py-2 rounded-xl bg-pink-600 hover:bg-pink-500 text-white font-bold transition flex items-center space-x-1.5 shadow-md shadow-pink-600/20">
            <i data-lucide="reply" class="w-3.5 h-3.5"></i>
            <span>Draft Reply with Larvi</span>
          </button>
          <button id="modalCalendarBtn" class="px-4 py-2 rounded-xl bg-purple-600 hover:bg-purple-500 text-white font-bold transition flex items-center space-x-1.5 shadow-md shadow-purple-600/20">
            <i data-lucide="calendar-plus" class="w-3.5 h-3.5"></i>
            <span>Add to Calendar</span>
          </button>
        </div>
        <button onclick="closeEmailDetailModal()" class="px-4 py-2 rounded-xl theme-card theme-border hover:border-pink-500 theme-text-secondary hover:theme-text-primary transition font-semibold">
          Close
        </button>
      </div>
    </div>
  </div>

  <script src="/static/js/app.js"></script>
</body>
</html>
