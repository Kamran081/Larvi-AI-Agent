/* ==============================================================================
   Larvi AI Agent — Universal Adaptive Multi-Theme Design System
   Supports: 🌙 Midnight Dark Mode & 🌸 Aesthetic Rose Light Mode
   ============================================================================== */

@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800;900&family=JetBrains+Mono:wght@400;500;600&display=swap');

:root {
  /* Midnight Dark Theme (Default) */
  --bg-app: #080c14;
  --bg-surface: #0f172a;
  --bg-card: rgba(18, 26, 43, 0.75);
  --bg-card-hover: rgba(28, 38, 62, 0.85);
  --bg-input: #0b111e;
  
  --border-subtle: rgba(244, 114, 182, 0.15);
  --border-strong: rgba(244, 114, 182, 0.35);

  --text-primary: #f8fafc;
  --text-secondary: #cbd5e1;
  --text-muted: #94a3b8;

  --accent-pink: #ec4899;
  --accent-rose: #f43f5e;
  --accent-purple: #a855f7;
  --accent-emerald: #10b981;
  --accent-amber: #f59e0b;

  --chat-user-bg: linear-gradient(135deg, #db2777, #7c3aed);
  --chat-ai-bg: rgba(17, 24, 39, 0.9);
  --chat-ai-border: rgba(244, 114, 182, 0.2);

  --shadow-glow: 0 10px 30px -10px rgba(236, 72, 153, 0.25);
  --glass-blur: blur(16px);
}

/* 🌸 Aesthetic Rose & White Mode */
html.theme-rose-light, body.theme-rose-light {
  --bg-app: #fcf6f9;
  --bg-surface: #ffffff;
  --bg-card: rgba(255, 255, 255, 0.9);
  --bg-card-hover: #ffffff;
  --bg-input: #ffffff;

  --border-subtle: rgba(236, 72, 153, 0.18);
  --border-strong: rgba(236, 72, 153, 0.45);

  --text-primary: #1e1b4b;
  --text-secondary: #475569;
  --text-muted: #64748b;

  --chat-user-bg: linear-gradient(135deg, #ec4899, #f43f5e);
  --chat-ai-bg: rgba(255, 255, 255, 0.95);
  --chat-ai-border: rgba(244, 114, 182, 0.35);

  --shadow-glow: 0 10px 25px -5px rgba(236, 72, 153, 0.15);
}

body {
  background-color: var(--bg-app);
  color: var(--text-primary);
  font-family: 'Inter', system-ui, -apple-system, sans-serif;
  transition: background-color 0.25s ease, color 0.25s ease;
}

/* Theme Adaptive Utility Classes */
.theme-bg-main {
  background-color: var(--bg-app) !important;
}

.theme-bg-surface {
  background-color: var(--bg-surface) !important;
}

.theme-card {
  background-color: var(--bg-card) !important;
  backdrop-filter: var(--glass-blur);
}

.theme-card:hover {
  background-color: var(--bg-card-hover) !important;
}

.theme-border {
  border-color: var(--border-subtle) !important;
}

.theme-text-primary {
  color: var(--text-primary) !important;
}

.theme-text-secondary {
  color: var(--text-secondary) !important;
}

.theme-text-muted {
  color: var(--text-muted) !important;
}

.theme-glass {
  background-color: var(--bg-surface);
  backdrop-filter: var(--glass-blur);
  border-color: var(--border-subtle);
}

/* Custom Scrollbars */
::-webkit-scrollbar {
  width: 6px;
  height: 6px;
}
::-webkit-scrollbar-track {
  background: transparent;
}
::-webkit-scrollbar-thumb {
  background: rgba(236, 72, 153, 0.3);
  border-radius: 4px;
}
::-webkit-scrollbar-thumb:hover {
  background: rgba(236, 72, 153, 0.6);
}

/* Chat Bubbles */
.chat-bubble-user {
  background: var(--chat-user-bg);
  color: #ffffff;
  border-radius: 20px 20px 4px 20px;
  box-shadow: 0 4px 15px rgba(236, 72, 153, 0.25);
}

.chat-bubble-ai {
  background: var(--chat-ai-bg);
  border: 1px solid var(--chat-ai-border);
  color: var(--text-primary);
  border-radius: 20px 20px 20px 4px;
  backdrop-filter: var(--glass-blur);
  box-shadow: var(--shadow-glow);
}

/* Markdown Prose Formatting */
.prose h2, .prose h3 {
  font-size: 1rem;
  font-weight: 700;
  color: var(--accent-pink);
  margin-top: 0.35rem;
  margin-bottom: 0.75rem;
  display: flex;
  align-items: center;
}

.prose p {
  margin-top: 0.35rem;
  margin-bottom: 0.35rem;
  line-height: 1.6;
  color: var(--text-primary);
}

.prose ul, .prose ol {
  margin-top: 0.35rem;
  margin-bottom: 0.35rem;
  padding-left: 1.25rem;
}

.prose li {
  margin-top: 0.25rem;
  margin-bottom: 0.25rem;
  line-height: 1.5;
  color: var(--text-secondary);
}

.prose hr {
  border-color: var(--border-subtle);
  margin-top: 0.75rem;
  margin-bottom: 0.75rem;
}

.prose code {
  background-color: rgba(236, 72, 153, 0.12);
  padding: 0.15rem 0.35rem;
  border-radius: 4px;
  font-size: 0.82em;
  color: #ec4899;
  border: 1px solid rgba(236, 72, 153, 0.2);
  font-family: 'JetBrains Mono', monospace;
}

.prose strong {
  color: var(--text-primary);
  font-weight: 700;
}

/* Trace Step Box */
.trace-step {
  border-left: 2px solid var(--accent-pink);
  transition: all 0.2s ease;
}
.trace-step:hover {
  border-left-color: var(--accent-purple);
  background: rgba(236, 72, 153, 0.08);
}

/* Pulse Animation */
.pulse-pink {
  box-shadow: 0 0 0 0 rgba(236, 72, 153, 0.7);
  animation: pulse-pink 2s infinite;
}

@keyframes pulse-pink {
  0% {
    box-shadow: 0 0 0 0 rgba(236, 72, 153, 0.7);
  }
  70% {
    box-shadow: 0 0 0 8px rgba(236, 72, 153, 0);
  }
  100% {
    box-shadow: 0 0 0 0 rgba(236, 72, 153, 0);
  }
}

.glow-card {
  transition: all 0.25s ease;
}
.glow-card:hover {
  transform: translateY(-2px);
  border-color: var(--border-strong);
  box-shadow: var(--shadow-glow);
}
