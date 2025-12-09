// static/app.js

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

// Keep hidden SQL in sync continuously so requests always have the latest text
function syncHiddenSql() {
  const sqlInput = document.getElementById('user_sql_input');
  if (sqlInput && window.editor) {
    const selection = window.editor.getSelection();
    // If selection is not empty (start != end), use selected text
    if (selection && !selection.isEmpty()) {
      sqlInput.value = window.editor.getModel().getValueInRange(selection);
    } else {
      // Otherwise use full text
      sqlInput.value = window.editor.getValue();
    }
  }
}

// Ensure SQL is current right before any HTMX request
document.body.addEventListener('htmx:beforeRequest', syncHiddenSql);

/**
 * Handle Question Switching (Client-Side)
 * Updates the 'Prompt' area and the hidden form input.
 */
window.currentStarterSql = window.currentStarterSql || null;

window.selectQuestion = function (el) {
  // Read details from dataset
  const title = el.dataset.title;
  const desc = el.dataset.description;
  const diff = el.dataset.difficulty;
  const qId = el.dataset.questionId;

  // 1. Update Hidden Form Input
  const qInput = document.getElementById('question_id');
  if (qInput && qId) {
    qInput.value = qId;
  }

  // 2. Update Header Text
  document.getElementById('q-title').textContent = title;
  document.getElementById('q-desc').textContent = desc;

  // 3. Update Difficulty Badge
  const badge = document.getElementById('q-diff');
  badge.textContent = diff;
  badge.className = `px-2.5 py-1 rounded-md text-xs font-semibold whitespace-nowrap transition-colors ${diff === 'Easy' ? 'bg-green-100 text-green-700' :
    (diff === 'Medium' ? 'bg-yellow-100 text-yellow-700' : 'bg-red-100 text-red-700')
    }`;

  // 4. Update Sidebar Active State
  const allLinks = document.querySelectorAll('aside a');
  allLinks.forEach(a => {
    a.classList.remove('bg-white', 'border-primary-200', 'shadow-sm', 'ring-1', 'ring-primary-500/20');
    a.classList.add('border-transparent', 'text-gray-600');

    const titleSpan = a.querySelector('.q-title-span'); // Assuming you add this class or just fix the selector logic if needed
    // Actually the previous code used logic to find title span. Let's stick to what worked or improve it.
    // The previous code:
    const ts = a.querySelector('span.font-medium'); // First span is title
    if (ts) {
      ts.classList.remove('text-primary-700');
      ts.classList.add('text-gray-900');
    }
  });

  // Activate clicked element
  el.classList.remove('border-transparent', 'text-gray-600');
  el.classList.add('bg-white', 'border-primary-200', 'shadow-sm', 'ring-1', 'ring-primary-500/20');

  // Highlight title logic
  const activeTitle = el.querySelector('span.font-medium');
  if (activeTitle) {
    activeTitle.classList.remove('text-gray-900');
    activeTitle.classList.add('text-primary-700');
  }

  // 5. Reset editor to empty; store starter for manual reset
  const starter = el.dataset.starter;
  if (window.editor) {
    window.currentStarterSql = starter || null;
    window.editor.setValue('');
    window.editor.setPosition({ lineNumber: 1, column: 1 });
    window.editor.focus();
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

window.enterPlayground = function () {
  // 1. Update Hidden Form Input to -1 (Special ID for Playground)
  const qInput = document.getElementById('question_id');
  if (qInput) qInput.value = "-1";

  // 2. Update Header
  document.getElementById('q-title').textContent = "SQL Playground";
  document.getElementById('q-desc').textContent = "Experiment freely with the database. No validation checks.";

  // 3. Hide Difficulty Badge
  const badge = document.getElementById('q-diff');
  badge.textContent = "Sandbox";
  badge.className = "px-2.5 py-1 rounded-md text-xs font-semibold whitespace-nowrap bg-indigo-100 text-indigo-700";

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
  if (window.editor) {
    window.currentStarterSql = "-- Playground Mode\n-- Write any SQL query here\nSELECT * FROM patients LIMIT 5;";
    window.editor.setValue(window.currentStarterSql);
    window.editor.setPosition({ lineNumber: 3, column: 32 });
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
  if (window.editor) {
    const fallback = window.currentStarterSql || "-- Write your SQL here\nSELECT * FROM patients;";
    window.editor.setValue(fallback);
    window.editor.setPosition({ lineNumber: window.editor.getModel().getLineCount(), column: 1 });
    window.editor.focus();
    syncHiddenSql();
  }
};

// After Monaco loads, keep the hidden input updated on each change
window.afterMonacoReady = function () {
  if (window.editor) {
    syncHiddenSql();
    window.editor.onDidChangeModelContent(syncHiddenSql);
  }
};

// Pagination State
let allRows = [];
let allColumns = [];
let currentPage = 1;
const pageSize = 10;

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

  const header = `
      <div class="flex items-center justify-between mb-4">
        <h3 class="text-lg font-bold text-gray-800">Query Results <span class="text-xs font-normal text-gray-500 ml-2">(${allRows.length} rows)</span></h3>
        ${badgeHtml}
      </div>
  `;

  // Logic 4: Expected Query (on failure ONLY)
  let expectedBlock = '';
  if (resp.correct === false && resp.expected) {
    expectedBlock = `
        <div class="mt-6 border-t pt-4">
             <details class="group">
                <summary class="flex items-center gap-2 cursor-pointer text-sm font-medium text-gray-600 hover:text-gray-900 list-none">
                    <i class="fas fa-chevron-right text-xs group-open:rotate-90 transition-transform"></i>
                    See expected solution
                </summary>
                <div class="mt-2 pl-5">
                    <pre class="p-3 bg-gray-800 text-gray-100 rounded-md overflow-x-auto text-sm font-mono border border-gray-700 shadow-inner">${resp.expected}</pre>
                </div>
             </details>
        </div>
      `;
  }

  // Setup Container Structure
  container.innerHTML = `
    <div class="p-2 space-y-2">
      ${header}
      <div id="table-wrapper"></div>
      <div id="pagination-controls" class="flex items-center justify-center gap-2 pt-2"></div>
      ${expectedBlock}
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