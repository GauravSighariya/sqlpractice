// static/app.js

// Debounce Utility
function debounce(func, wait) {
  let timeout;
  return function executedFunction(...args) {
    const later = () => {
      clearTimeout(timeout);
      func(...args);
    };
    clearTimeout(timeout);
    timeout = setTimeout(later, wait);
  };
}

// ==========================================
// Solved Question Tracking (localStorage)
// ==========================================
(function () {
  const STORAGE_KEY = 'sqlpractice_solved_v1';

  function readStore() {
    try {
      const raw = localStorage.getItem(STORAGE_KEY);
      const parsed = raw ? JSON.parse(raw) : null;
      return parsed && typeof parsed === 'object' && !Array.isArray(parsed) ? parsed : {};
    } catch (e) {
      return {};
    }
  }

  function writeStore(store) {
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(store));
    } catch (e) { /* storage unavailable */ }
  }

  window.getSolvedQuestionIds = function (setId) {
    const store = readStore();
    const list = store[setId];
    return Array.isArray(list) ? list.map(String) : [];
  };

  window.isQuestionSolved = function (setId, questionId) {
    return window.getSolvedQuestionIds(setId).includes(String(questionId));
  };

  window.setQuestionSolved = function (setId, questionId, solved) {
    const store = readStore();
    const key = String(setId || 'practice');
    const qid = String(questionId);
    let list = Array.isArray(store[key]) ? store[key].map(String) : [];
    if (solved) {
      if (!list.includes(qid)) list.push(qid);
    } else {
      list = list.filter(id => id !== qid);
    }
    store[key] = list;
    writeStore(store);
    window.refreshSolvedIndicators();
    return solved;
  };

  window.markQuestionSolved = function (setId, questionId) {
    window.setQuestionSolved(setId, questionId, true);
  };

  window.toggleQuestionSolved = function (setId, questionId) {
    const next = !window.isQuestionSolved(setId, questionId);
    window.setQuestionSolved(setId, questionId, next);
    return next;
  };

  window.refreshSolvedIndicators = function () {
    const toggles = document.querySelectorAll('[data-solved-toggle]');
    toggles.forEach(function (el) {
      const setId = el.dataset.setId || document.body.dataset.setId || 'practice';
      const qid = el.dataset.questionId;
      if (!qid) return;
      const solved = window.isQuestionSolved(setId, qid);
      el.classList.toggle('is-solved', solved);
      el.setAttribute('aria-pressed', solved ? 'true' : 'false');
      el.setAttribute('title', solved ? 'Completed - click to mark as not done' : 'Mark as completed');
      const icon = el.querySelector('i');
      if (icon) icon.className = solved ? 'fas fa-circle-check' : 'far fa-circle';
    });

    const counter = document.getElementById('sidebar-solved-count');
    if (counter && toggles.length) {
      const solvedCount = document.querySelectorAll('[data-solved-toggle].is-solved').length;
      counter.textContent = solvedCount + '/' + toggles.length + ' solved';
    }
  };

  window.handleSolvedToggle = function (evt, el) {
    if (evt) {
      evt.preventDefault();
      evt.stopPropagation();
    }
    const setId = el.dataset.setId || document.body.dataset.setId || 'practice';
    window.toggleQuestionSolved(setId, el.dataset.questionId);
  };

  document.addEventListener('DOMContentLoaded', function () {
    window.refreshSolvedIndicators();
  });
})();

document.body.addEventListener('htmx:afterSwap', function (evt) {
  if (evt.detail.target.id === 'result') {
    const data = evt.detail.xhr.response;
    try {
      const json = JSON.parse(data);
      renderResult(json);
    } catch (e) {
      // In case of non-JSON error (like 500 html page)
      evt.detail.target.innerHTML = `
        <div class="p-4 text-red-600 bg-red-50 border-l-4 border-red-500">
            <h3 class="font-bold">Server Error</h3>
            <pre class="text-sm mt-2 whitespace-pre-wrap">${data}</pre>
        </div>`;
    }
  }
});

// Ensure SQL is current right before any HTMX request using configRequest
// This is more robust than beforeRequest as it allows modifying the parameters
document.body.addEventListener('htmx:configRequest', function (evt) {
  if (window.sqlEditor && (evt.detail.path === '/run' || evt.detail.target.id === 'result')) {
    evt.detail.parameters['user_sql'] = window.sqlEditor.getValue();
    console.log("SQL synced via htmx:configRequest");
  }
});

/**
 * Handle Question Switching (Client-Side)
 * Updates the 'Prompt' area and the hidden form input.
 */
window.currentStarterSql = window.currentStarterSql || null;

/**
 * Format question description with proper HTML structure
 * Handles business scenarios, bullet points, and hints
 */
window.formatQuestionDescription = function (desc) {
  if (!desc) return '';

  let html = '';
  const lines = desc.split('\n').map(line => line.trim()).filter(line => line);

  let inList = false;

  for (let i = 0; i < lines.length; i++) {
    const line = lines[i];

    // Check for Business Scenario header
    if (line.match(/^\*\*Business Scenario\*\*/i)) {
      if (inList) {
        html += '</ul>';
        inList = false;
      }
      const scenarioText = line.replace(/^\*\*Business Scenario\*\*:?\s*/i, '');
      html += `<div class="mb-3 p-3 bg-blue-50 border-l-4 border-blue-500 rounded">
                 <div class="flex items-center gap-2 mb-1">
                   <i class="fas fa-briefcase text-blue-600"></i>
                   <span class="font-semibold text-blue-900 text-sm">Business Scenario</span>
                 </div>
                 <p class="text-gray-700 text-sm">${scenarioText}</p>
               </div>`;
      continue;
    }

    // Check for Hint
    if (line.match(/^Hint:/i)) {
      if (inList) {
        html += '</ul>';
        inList = false;
      }
      const hintText = line.replace(/^Hint:\s*/i, '');
      html += `<div class="mt-3 p-2.5 bg-amber-50 border-l-4 border-amber-400 rounded">
                 <div class="flex items-start gap-2">
                   <i class="fas fa-lightbulb text-amber-600 mt-0.5"></i>
                   <div>
                     <span class="font-semibold text-amber-900 text-xs">Hint:</span>
                     <span class="text-gray-700 text-sm ml-1">${hintText}</span>
                   </div>
                 </div>
               </div>`;
      continue;
    }

    // Check for bullet points (lines starting with -)
    if (line.startsWith('-')) {
      if (!inList) {
        html += '<ul class="space-y-1.5 my-2 ml-4">';
        inList = true;
      }
      const bulletText = line.substring(1).trim();
      html += `<li class="flex items-start gap-2 text-gray-700 text-sm">
                 <i class="fas fa-circle text-[6px] text-blue-500 mt-1.5"></i>
                 <span>${bulletText}</span>
               </li>`;
      continue;
    }

    // Regular paragraph
    if (inList) {
      html += '</ul>';
      inList = false;
    }
    html += `<p class="text-gray-700 text-sm mb-2">${line}</p>`;
  }

  // Close any open list
  if (inList) {
    html += '</ul>';
  }

  return html;
};



// ==========================================
// Question Timer Logic
// ==========================================
let timerInterval;
let pendingQuestionEl = null;

const TIMER_NEVER_KEY = 'sqlpractice_timer_never';

// The public entry point triggered by UI clicks
window.selectQuestion = function (el) {
  pendingQuestionEl = el;

  // Respect "never show again" preference
  try {
    if (localStorage.getItem(TIMER_NEVER_KEY) === '1') {
      _loadQuestionContent(el);
      return;
    }
  } catch (e) { /* storage unavailable, skip */ }

  // Show Modal
  const modal = document.getElementById('timer-modal');
  if (modal) {
    modal.classList.remove('hidden');
    // Reset custom input
    const custom = document.getElementById('custom-timer');
    if (custom) custom.value = '';
    // Uncheck never-show checkbox
    const cb = document.getElementById('never-show-timer');
    if (cb) cb.checked = false;
  } else {
    // Fallback if modal missing
    _loadQuestionContent(el);
  }
};

window.setTimerDuration = function (mins) {
  const custom = document.getElementById('custom-timer');
  if (custom) custom.value = mins;
  confirmTimer();
};

window.confirmTimer = function () {
  let mins = 0;
  const custom = document.getElementById('custom-timer');
  if (custom && custom.value) {
    mins = parseInt(custom.value, 10);
  }

  if (!mins || mins <= 0) mins = 15;

  startTimer(mins * 60);

  // Save "never show again" preference
  const cb = document.getElementById('never-show-timer');
  if (cb && cb.checked) {
    try { localStorage.setItem(TIMER_NEVER_KEY, '1'); } catch (e) { /* storage unavailable */ }
  }

  // Hide Modal & Load
  document.getElementById('timer-modal').classList.add('hidden');
  if (pendingQuestionEl) _loadQuestionContent(pendingQuestionEl);
};

window.skipTimer = function () {
  stopTimer(); // Clear any existing timer

  // Save "never show again" preference
  const cb = document.getElementById('never-show-timer');
  if (cb && cb.checked) {
    try { localStorage.setItem(TIMER_NEVER_KEY, '1'); } catch (e) { /* storage unavailable */ }
  }

  document.getElementById('timer-modal').classList.add('hidden');
  if (pendingQuestionEl) _loadQuestionContent(pendingQuestionEl);
};

window.stopTimer = function () {
  if (timerInterval) clearInterval(timerInterval);
  const badge = document.getElementById('timer-badge');
  if (badge) badge.classList.add('hidden');
};

window.startTimer = function (durationSeconds) {
  stopTimer(); // Reset previous

  const badge = document.getElementById('timer-badge');
  const display = document.getElementById('timer-countdown');
  if (!badge || !display) return;

  badge.classList.remove('hidden');
  badge.classList.remove('bg-red-600', 'text-white', 'animate-pulse');
  badge.classList.add('bg-red-50', 'text-red-700');

  let timer = durationSeconds;
  updateDisplay(timer);

  timerInterval = setInterval(function () {
    timer--;
    updateDisplay(timer);

    if (timer < 0) {
      clearInterval(timerInterval);
      badge.classList.remove('animate-pulse');
      alert("Time's Up! You can continue solving, but the pressure is off.");
    }
  }, 1000);

  function updateDisplay(t) {
    if (t < 0) t = 0;

    let m = parseInt(t / 60, 10);
    let s = parseInt(t % 60, 10);

    m = m < 10 ? "0" + m : m;
    s = s < 10 ? "0" + s : s;

    display.textContent = m + ":" + s;

    // Critical Time Warning (< 1 min)
    if (t < 60 && t > 0) {
      badge.classList.remove('bg-red-50', 'text-red-700');
      badge.classList.add('bg-red-600', 'text-white', 'animate-pulse');
    }
  }
};


// Internal function to actually load the question (Renamed from SelectQuestion)
window._loadQuestionContent = function (el) {
  // Mobile: Close menu if open
  if (window.innerWidth < 768) {
    const sidebar = document.getElementById('left-sidebar');
    if (sidebar && !sidebar.classList.contains('-translate-x-full')) {
      toggleMobileMenu();
    }
  }

  // Read details from dataset
  const title = el.dataset.title;
  const desc = el.dataset.description;
  const diff = el.dataset.difficulty;
  const qId = el.dataset.questionId;
  const company = el.dataset.company;

  // 1. Update Hidden Form Input
  const qInput = document.getElementById('question_id');
  if (qInput && qId) {
    qInput.value = qId;
  }

  // 2. Update Header Text
  document.getElementById('q-title').textContent = title;
  document.getElementById('q-desc').innerHTML = formatQuestionDescription(desc);


  // 3. Update Difficulty Badge
  const badge = document.getElementById('q-diff');
  badge.textContent = diff;
  badge.className = `px-2.5 py-1 rounded-md text-xs font-semibold whitespace-nowrap transition-colors ${diff === 'Easy' ? 'bg-green-100 text-green-700' :
    (diff === 'Medium' ? 'bg-yellow-100 text-yellow-700' : 'bg-red-100 text-red-700')
    }`;

  // 3b. Update Company Badge
  const companyBadge = document.getElementById('q-company');
  if (company && company.trim() !== '') {
    companyBadge.textContent = company;
    companyBadge.classList.remove('hidden');
  } else {
    companyBadge.textContent = '';
    companyBadge.classList.add('hidden');
  }

  // 4. Update Sidebar Active State (Only if clicked element is in sidebar list)
  // We check if 'el' is a standard list item. If not (e.g. QOD card), we just deselect all.
  const allLinks = document.querySelectorAll('aside a');
  allLinks.forEach(a => {
    a.classList.remove('bg-white', 'border-primary-200', 'shadow-sm', 'ring-1', 'ring-primary-500/20');
    a.classList.add('border-transparent', 'text-gray-600');

    const activeTitle = a.querySelector('span.font-medium');
    if (activeTitle) {
      activeTitle.classList.remove('text-primary-700');
      activeTitle.classList.add('text-gray-900');
    }
  });

  // If the clicked element is a sidebar item (has the right classes or structure), highlight it.
  // The QOD card is special, so we might want to highlight IT if it was in the list, but it's separate.
  // For now, if it's the QOD card, we leave the list blank or find the matching ID in the list.

  // Try to find the matching question in the list to highlight IT, so user sees context
  const matchingSidebarItem = document.querySelector(`aside a[data-question-id="${qId}"]`);
  if (matchingSidebarItem) {
    matchingSidebarItem.classList.remove('border-transparent', 'text-gray-600');
    matchingSidebarItem.classList.add('bg-white', 'border-primary-200', 'shadow-sm', 'ring-1', 'ring-primary-500/20');

    const activeTitle = matchingSidebarItem.querySelector('span.font-medium');
    if (activeTitle) {
      activeTitle.classList.remove('text-gray-900');
      activeTitle.classList.add('text-primary-700');
    }

    // Auto-scroll to it
    matchingSidebarItem.scrollIntoView({ behavior: 'smooth', block: 'center' });
  }


  // 5. Reset editor to empty or starter
  const starter = el.dataset.starter;
  if (window.sqlEditor) {
    // If starter is missing or empty, default to empty string
    window.currentStarterSql = starter ? starter : '';
    window.sqlEditor.setValue(window.currentStarterSql);
    window.sqlEditor.setPosition({ lineNumber: 1, column: 1 });
    window.sqlEditor.focus();
  }

  // 6. Clear Results to avoid confusion
  document.getElementById('result').innerHTML = `
        <div class="h-full flex flex-col items-center justify-center text-gray-400">
             <i class="fas fa-terminal text-4xl mb-3 opacity-20"></i>
             <p>Ready to run.</p>
        </div>
    `;

  // Sync hidden input with new value after switching
  syncHiddenSql();
};

window.updateSchemaImage = function (schemaName) {
  const img = document.getElementById('schema-diagram-img');
  const link = document.getElementById('schema-diagram-link');
  const src = schemaName === 'employees.sql'
    ? '/static/employees_schema.webp'
    : '/static/hospital_schema.webp';

  if (img) img.src = src;
  if (link) link.href = src;
};

window.enterPlayground = function () {
  // 1. Update Hidden Form Input to -1 (Special ID for Playground)
  const qInput = document.getElementById('question_id');
  if (qInput) qInput.value = "-1";

  // 2. Update Header
  document.getElementById('q-title').textContent = "SQL Playground";
  document.getElementById('q-desc').innerHTML = '<p class="text-gray-700 text-sm">Experiment freely with the database. No validation checks.</p>';

  // 3. Hide Difficulty Badge
  const badge = document.getElementById('q-diff');
  badge.textContent = "Sandbox";
  badge.className = "px-2.5 py-1 rounded-md text-xs font-semibold whitespace-nowrap bg-indigo-100 text-indigo-700";

  // 3b. Hide Company Badge
  const companyBadge = document.getElementById('q-company');
  companyBadge.textContent = '';
  companyBadge.classList.add('hidden');

  // 4. Deselect all sidebar items
  const allLinks = document.querySelectorAll('aside a');
  allLinks.forEach(a => {
    a.classList.remove('bg-white', 'border-primary-200', 'shadow-sm', 'ring-1', 'ring-primary-500/20');
    a.classList.add('border-transparent', 'text-gray-600');
    const activeTitle = a.querySelector('span.font-medium');
    if (activeTitle) {
      activeTitle.classList.remove('text-primary-700');
      activeTitle.classList.add('text-gray-900');
    }
  });

  // 5. Reset Editor
  if (window.sqlEditor) {
    window.currentStarterSql = "-- Playground Mode\n-- Write any SQL query here\nSELECT * FROM patients LIMIT 5;";
    window.sqlEditor.setValue(window.currentStarterSql);
    window.sqlEditor.setPosition({ lineNumber: 3, column: 32 });
  }

  // 6. Reset Results
  document.getElementById('result').innerHTML = `
      <div class="flex flex-col items-center justify-center h-48 text-gray-400">
        <i class="fas fa-terminal text-4xl mb-3 opacity-20"></i>
        <p class="text-sm">Enter SQL to explore the data</p>
      </div>`;
};

// Reset button handler
window.resetEditor = function () {
  if (window.sqlEditor) {
    // User requested to CLEAR the editor, not reset to starter
    window.sqlEditor.setValue('');
    window.sqlEditor.setPosition({ lineNumber: 1, column: 1 });
    window.sqlEditor.focus();
    syncHiddenSql();
  }
};

// After Monaco loads, keep the hidden input updated on each change
// After Monaco loads, keep the hidden input updated on each change
window.afterMonacoReady = function () {
  if (window.sqlEditor) {
    // Keyboard Shortcut: Ctrl+Enter or Cmd+Enter to Run
    window.sqlEditor.addCommand(monaco.KeyMod.CtrlCmd | monaco.KeyCode.Enter, function () {
      const runBtn = document.getElementById('run-query-btn');
      if (runBtn) {
        console.log("Ctrl+Enter triggered Run Query");
        runBtn.click();
      }
    });

    // Auto-select question from URL param 'q'
    const urlParams = new URLSearchParams(window.location.search);
    const qId = urlParams.get('q');
    if (qId) {
      // Look for the question link in the sidebar or QOD section
      const targetEl = document.querySelector(`a[data-question-id="${qId}"]`);
      if (targetEl) {
        selectQuestion(targetEl);
      }
    }
  }
};

// Pagination State
let allRows = [];
let allColumns = [];
let currentPage = 1;
const pageSize = 10;

function findNextQuestion() {
  // Get current ID
  const currentId = document.getElementById('question_id').value;
  // Get all sidebar links with a question id
  const allLinks = Array.from(document.querySelectorAll('aside a[data-question-id]'));

  const currentIndex = allLinks.findIndex(el => el.dataset.questionId === currentId);

  // If found and not the last one, return the next link
  if (currentIndex !== -1 && currentIndex < allLinks.length - 1) {
    return allLinks[currentIndex + 1];
  }
  return null;
}

window.triggerNextQuestion = function (nextId) {
  const nextLink = document.querySelector(`aside a[data-question-id="${nextId}"]`);
  if (nextLink) {
    selectQuestion(nextLink);
  }
};

function renderResult(resp) {
  const container = document.getElementById('result');

  // Logic 1: Handle Errors
  if (!resp.result.success) {
    container.innerHTML = `
      <div class="p-4 bg-red-50 border-l-4 border-red-500 text-red-900">
        <div class="flex items-center gap-2 mb-1">
            <i class="fas fa-exclamation-circle text-red-600"></i>
            <span class="font-bold">SQL Error</span>
        </div>
        <pre class="text-sm font-mono whitespace-pre-wrap ml-6 text-red-800">${resp.result.error || 'Unknown error'}</pre>
      </div>`;
    return;
  }

  // Logic 2: Store Data & Reset Page
  allRows = resp.result.rows || [];
  allColumns = resp.result.columns || [];
  currentPage = 1;

  // Logic 3: Correctness Badge
  let badgeHtml = '';
  if (resp.correct === true) {
    const qInput = document.getElementById('question_id');
    const setId = document.body.dataset.setId || 'practice';
    if (qInput && qInput.value && qInput.value !== '-1' && window.markQuestionSolved) {
      window.markQuestionSolved(setId, qInput.value);
    }
    // dYZ% Confetti Success!
    console.log("Success! Triggering confetti celebration...");
    if (typeof confetti === 'function') {
      confetti({
        particleCount: 200,
        spread: 90,
        origin: { y: 0.7 },
        zIndex: 99999,
        colors: ['#4f46e5', '#10b981', '#fbbf24', '#f472b6']
      });
    } else {
      console.warn("Confetti library not loaded yet.");
    }

    badgeHtml = `
        <span class="inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-sm font-medium bg-green-100 text-green-800">
            <i class="fas fa-check"></i>
            Correct Answer
        </span>`;
  } else if (resp.correct === false) {
    badgeHtml = `
        <span class="inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-sm font-medium bg-amber-100 text-amber-800">
            <i class="fas fa-info-circle"></i>
            Incorrect Result
        </span>`;
  }
  // If null (Playground), badgeHtml remains empty


  // Logic 5: Next Question Button (Calculated early for Header)
  let nextBtnHtml = '';
  if (resp.correct === true) {
    const nextQ = findNextQuestion();
    if (nextQ) {
      const nextId = nextQ.dataset.questionId;
      nextBtnHtml = `
            <button onclick="triggerNextQuestion('${nextId}')" 
                class="ml-4 px-3 py-1.5 bg-primary-600 hover:bg-primary-700 text-white text-xs font-bold rounded shadow-sm hover:shadow transition-all flex items-center gap-2 group animate-pulse hover:animate-none">
                <span>Next Question</span>
                <i class="fas fa-arrow-right group-hover:translate-x-1 transition-transform"></i>
            </button>
        `;
    }
  }

  const header = `
      <div class="flex items-center justify-between mb-4">
        <div class="flex items-center">
            <h3 class="text-lg font-bold text-gray-800">Query Results <span class="text-xs font-normal text-gray-500 ml-2">(${allRows.length} rows)</span></h3>
            ${nextBtnHtml}
        </div>
        ${badgeHtml}
      </div>
  `;

  // Logic 4: Expected Query (on failure ONLY)
  let expectedBlock = '';
  if (resp.correct === false && resp.expected) {
    expectedBlock = `
        <div class="mt-4 mb-4">
             <details class="group bg-amber-50 border border-amber-200 rounded-lg overflow-hidden shadow-sm">
                <summary class="flex items-center justify-between gap-2 cursor-pointer p-4 text-sm font-bold text-amber-900 hover:bg-amber-100/50 list-none transition-colors">
                    <div class="flex items-center gap-2">
                        <i class="fas fa-lightbulb text-amber-600"></i>
                        <span>See Expected Solution</span>
                    </div>
                    <i class="fas fa-chevron-down text-xs group-open:rotate-180 transition-transform"></i>
                </summary>
                <div class="px-4 pb-4">
                    <div class="relative">
                        <pre class="p-3 rounded-md overflow-x-auto text-sm font-mono border border-gray-800 shadow-inner" 
                             style="background-color: #111827 !important; color: #f9fafb !important; display: block !important;">${resp.expected}</pre>
                        <button onclick="navigator.clipboard.writeText('${resp.expected.replace(/'/g, "\\'")}')" class="absolute top-2 right-2 p-1.5 bg-gray-800 text-gray-400 hover:text-white rounded text-xs transition-colors" title="Copy to clipboard">
                            <i class="fas fa-copy"></i>
                        </button>
                    </div>
                </div>
             </details>
        </div>
      `;
  }

  // Logic 5: Share Button (Growth)
  let shareBlock = '';
  if (resp.correct === true) {
    // Update Streak
    updateStreakOnSuccess();

    shareBlock = `
        <div class="mt-4 pt-4 border-t border-gray-200">
            <div class="bg-green-50/50 p-4 rounded-lg">
                <div class="flex flex-col sm:flex-row items-center justify-between gap-4">
                    <div class="flex flex-col">
                        <span class="text-sm font-bold text-green-800">🎉 Great job!</span>
                        <span class="text-xs text-green-600">You've mastered this concept.</span>
                    </div>
                </div>
                 <div class="flex justify-end mt-3">
                     <button onclick="copyShareText(this)" class="px-3 py-1.5 bg-indigo-100 hover:bg-indigo-200 text-indigo-700 text-xs font-bold rounded shadow-sm transition-colors flex items-center">
                        <i class="fas fa-share-alt mr-2"></i>
                        Share Solution
                    </button>
                </div>
            </div>
        </div>
    `;
  }

  // Setup Container Structure
  container.innerHTML = `
    <div class="p-2 space-y-2">
      ${header}
      ${expectedBlock}
      <div id="table-wrapper"></div>
      <div id="pagination-controls" class="flex items-center justify-center gap-2 pt-2"></div>
      ${shareBlock}
    </div>`;

  renderPage(1);
}

// Render specific page
window.renderPage = function (page) {
  if (!allRows.length) {
    document.getElementById('table-wrapper').innerHTML = `
            <div class="flex flex-col items-center justify-center py-8 text-gray-500">
                <i class="fas fa-check-circle text-green-500 text-3xl mb-2"></i>
                <p>Query executed successfully.</p>
                <span class="text-xs">(0 rows returned)</span>
            </div>
        `;
    document.getElementById('pagination-controls').innerHTML = '';
    return;
  }

  const totalPages = Math.ceil(allRows.length / pageSize);
  if (page < 1) page = 1;
  if (page > totalPages) page = totalPages;
  currentPage = page;

  const start = (page - 1) * pageSize;
  const end = start + pageSize;
  const pageRows = allRows.slice(start, end);

  const tableHTML = `
      <div class="relative overflow-x-auto shadow-sm sm:rounded-lg border border-gray-200">
          <table class="w-full text-sm text-left text-gray-500">
            <thead class="text-xs text-gray-700 uppercase bg-gray-50 border-b">
              <tr>
                ${allColumns.map(col => `<th scope="col" class="px-6 py-3 font-medium whitespace-nowrap">${col}</th>`).join('')}
              </tr>
            </thead>
            <tbody>
              ${pageRows.map((row) => `
                <tr class="bg-white border-b hover:bg-gray-50 transition-colors">
                  ${allColumns.map(col => `<td class="px-6 py-3 whitespace-nowrap text-gray-900">${row[col] ?? '<span class="text-gray-300">NULL</span>'}</td>`).join('')}
                </tr>`).join('')}
            </tbody>
          </table>
      </div>`;

  document.getElementById('table-wrapper').innerHTML = tableHTML;

  // Pagination Controls
  if (totalPages > 1) {
    document.getElementById('pagination-controls').innerHTML = `
            <button onclick="renderPage(${page - 1})" ${page === 1 ? 'disabled class="opacity-50 cursor-not-allowed px-3 py-1 text-xs border rounded"' : 'class="px-3 py-1 text-xs border rounded hover:bg-gray-100"'} >Prev</button>
            <span class="text-xs font-medium text-gray-600">Page ${page} of ${totalPages}</span>
            <button onclick="renderPage(${page + 1})" ${page === totalPages ? 'disabled class="opacity-50 cursor-not-allowed px-3 py-1 text-xs border rounded"' : 'class="px-3 py-1 text-xs border rounded hover:bg-gray-100"'} >Next</button>
        `;
  } else {
    document.getElementById('pagination-controls').innerHTML = '';
  }
};

// ==========================================
// Growth Engineering: Gamification & Virality
// ==========================================

// 1. Daily Streak Logic
function initStreak() {
  const badge = document.getElementById('streak-badge');
  const countEl = document.getElementById('streak-count');
  if (!badge || !countEl) return;

  const today = new Date().toISOString().split('T')[0];
  const lastVisit = localStorage.getItem('sql_last_visit');
  let streak = parseInt(localStorage.getItem('sql_streak') || '0');

  // If new user or returning, show streak
  // Logic: 
  // - If last visit was yesterday, streak continues (we wait for a solve to increment? Or just visiting? Usually solving is better).
  // - Let's just show the current streak visually.

  // Check if streak is broken (last visit < yesterday)
  if (lastVisit) {
    const yesterday = new Date();
    yesterday.setDate(yesterday.getDate() - 1);
    const yesterdayStr = yesterday.toISOString().split('T')[0];

    // If last visit was not today and not yesterday, reset to 0
    if (lastVisit !== today && lastVisit !== yesterdayStr) {
      streak = 0;
      localStorage.setItem('sql_streak', '0');
    }
  }

  countEl.textContent = streak;
  badge.classList.remove('hidden');
}

function updateStreakOnSuccess() {
  const today = new Date().toISOString().split('T')[0];
  const lastSolve = localStorage.getItem('sql_last_solve_date');

  // Only increment once per day
  if (lastSolve === today) return;

  let streak = parseInt(localStorage.getItem('sql_streak') || '0');
  const lastVisit = localStorage.getItem('sql_last_visit');

  // If we reset previously because of a gap, we start at 1 now.
  // Actually initStreak handles the reset on load. 
  // So if we are here, 'streak' is either 0 (reset) or N (continued).

  streak++;
  localStorage.setItem('sql_streak', streak);
  localStorage.setItem('sql_last_solve_date', today);
  localStorage.setItem('sql_last_visit', today);

  // Update UI
  const streakEl = document.getElementById('streak-count');
  if (streakEl) {
    streakEl.textContent = streak;
    // Animate
    streakEl.parentElement.classList.add('scale-125');
    setTimeout(() => streakEl.parentElement.classList.remove('scale-125'), 200);
  }
}

// Initialize on load
document.addEventListener('DOMContentLoaded', function () {
  initStreak();

  // Init Schema Image based on current selection
  const schemaSelect = document.getElementById('schema_selector');
  if (schemaSelect && window.updateSchemaImage) {
    updateSchemaImage(schemaSelect.value);
  }
});


// 2. Social Sharing Logic
function getShareText(title) {
  return `I just solved the '${title}' challenge on SQL Practice! 🚀\n\nCan you beat my solution? Try it here:\n${window.location.href}`;
}

async function copyShareText(btn) {
  const title = document.getElementById('q-title').textContent;
  const text = getShareText(title);

  try {
    await navigator.clipboard.writeText(text);

    // Feedback
    const originalContent = btn.innerHTML;
    btn.innerHTML = `<i class="fas fa-check mr-2"></i>Copied!`;
    btn.classList.remove('bg-indigo-600', 'hover:bg-indigo-700');
    btn.classList.add('bg-green-600', 'hover:bg-green-700');

    setTimeout(() => {
      btn.innerHTML = originalContent;
      btn.classList.remove('bg-green-600', 'hover:bg-green-700');
      btn.classList.add('bg-indigo-600', 'hover:bg-indigo-700');
    }, 2000);
  } catch (err) {
    console.error('Failed to copy', err);
  }
}

// ==========================================
// Mobile Menu Logic
// ==========================================
window.toggleMobileMenu = function () {
  const sidebar = document.getElementById('left-sidebar');
  const overlay = document.getElementById('sidebar-overlay');

  if (!sidebar || !overlay) return;

  const isClosed = sidebar.classList.contains('-translate-x-full');

  if (isClosed) {
    // Open
    sidebar.classList.remove('-translate-x-full');
    overlay.classList.remove('hidden', 'pointer-events-none');
    // small delay for opacity transition
    requestAnimationFrame(() => {
      overlay.classList.remove('opacity-0');
    });
  } else {
    // Close
    sidebar.classList.add('-translate-x-full');
    overlay.classList.add('opacity-0');
    setTimeout(() => {
      overlay.classList.add('hidden', 'pointer-events-none');
    }, 300);
  }
};