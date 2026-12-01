
/* QueryMate AI frontend - live API integration.
   No mock database or agent responses. */

const API_BASE = window.QUERYMATE_API_URL || "http://127.0.0.1:8000";

const $ = (s, r = document) => r.querySelector(s);
const $$ = (s, r = document) => [...r.querySelectorAll(s)];

const P = {
  grid: 'M3 3h7v7H3zM14 3h7v7h-7zM14 14h7v7h-7zM3 14h7v7H3z',
  spark: 'M12 3l2.1 5.9L20 11l-5.9 2.1L12 19l-2.1-5.9L4 11l5.9-2.1z',
  db: 'M4 6c0-1.7 3.6-3 8-3s8 1.3 8 3-3.6 3-8 3-8-1.3-8-3zM4 6v6c0 1.7 3.6 3 8 3s8-1.3 8-3V6M4 12v6c0 1.7 3.6 3 8 3s8-1.3 8-3v-6',
  heart: 'M3 12h4l2-6 4 12 2-6h6',
  users: 'M16 21v-2a4 4 0 00-4-4H6a4 4 0 00-4 4v2M9 11a4 4 0 100-8 4 4 0 000 8zM22 21v-2a4 4 0 00-3-3.9M16 3.1a4 4 0 010 7.8',
  log: 'M12 8v5l3 2M3 12a9 9 0 109-9 9 9 0 00-6.4 2.6L3 8M3 3v5h5',
  gear: 'M12 15a3 3 0 100-6 3 3 0 000 6zM19.4 15a1.7 1.7 0 00.3 1.8l.1.1a2 2 0 11-2.8 2.8l-.1-.1a1.7 1.7 0 00-1.8-.3 1.7 1.7 0 00-1 1.5V21a2 2 0 11-4 0v-.1a1.7 1.7 0 00-1.1-1.5 1.7 1.7 0 00-1.8.3l-.1.1a2 2 0 11-2.8-2.8l.1-.1a1.7 1.7 0 00.3-1.8 1.7 1.7 0 00-1.5-1H3a2 2 0 110-4h.1a1.7 1.7 0 001.5-1.1 1.7 1.7 0 00-.3-1.8l-.1-.1a2 2 0 112.8-2.8l.1.1a1.7 1.7 0 001.8.3H9a1.7 1.7 0 001-1.5V3a2 2 0 114 0v.1a1.7 1.7 0 001 1.5 1.7 1.7 0 001.8-.3l.1-.1a2 2 0 112.8 2.8l.1.1a1.7 1.7 0 00.3 1.8V9a1.7 1.7 0 001.5 1H21a2 2 0 110 4h-.1a1.7 1.7 0 00-1.5 1z',
  badge: 'M4 4h16v16H4zM9 10a2 2 0 104 0 2 2 0 00-4 0zM7 17c.5-2 2-3 4-3s3.5 1 4 3',
  chart: 'M4 20V10M10 20V4M16 20v-7M22 20H2',
  folder: 'M3 7a2 2 0 012-2h4l2 2h8a2 2 0 012 2v8a2 2 0 01-2 2H5a2 2 0 01-2-2z',
  out: 'M9 21H5a2 2 0 01-2-2V5a2 2 0 012-2h4M16 17l5-5-5-5M21 12H9',
  menu: 'M3 6h18M3 12h18M3 18h18',
  eye: 'M1 12s4-8 11-8 11 8 11 8-4 8-11 8S1 12 1 12zM12 15a3 3 0 100-6 3 3 0 000 6z',
  eyeoff: 'M17.9 17.9A10.9 10.9 0 0112 20C5 20 1 12 1 12a18 18 0 015.1-5.9M9.9 4.2A9 9 0 0112 4c7 0 11 8 11 8a18 18 0 01-2.2 3.2M1 1l22 22',
  send: 'M22 2L11 13M22 2l-7 20-4-9-9-4z',
  copy: 'M9 9h11v11H9zM5 15H4V4h11v1',
  trash: 'M3 6h18M8 6V4h8v2M19 6l-1 14H6L5 6',
  plus: 'M12 5v14M5 12h14',
  lock: 'M5 11h14v10H5zM8 11V7a4 4 0 118 0v4',
  alert: 'M12 9v4M12 17h.01M10.3 3.9L1.8 18a2 2 0 001.7 3h17a2 2 0 001.7-3L13.7 3.9a2 2 0 00-3.4 0z',
  check: 'M20 6L9 17l-5-5',
  edit: 'M12 20h9M16.5 3.5a2.1 2.1 0 013 3L7 19l-4 1 1-4z',
  file: 'M14 3H6a2 2 0 00-2 2v14a2 2 0 002 2h12a2 2 0 002-2V9zM14 3v6h6'
};

const ic = n =>
  `<svg class="i" viewBox="0 0 24 24"><path d="${P[n] || P.grid}"/></svg>`;

const esc = s =>
  String(s ?? "").replace(/[&<>"']/g, c => ({
    '&':'&amp;',
    '<':'&lt;',
    '>':'&gt;',
    '"':'&quot;',
    "'":'&#39;'
  }[c]));

function formatAnswer(value) {
  const text = String(value ?? '')
    .replace(/\\([*_`])/g, '$1');

  let html = esc(text);

  html = html.replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>');
  html = html.replace(/\*(.+?)\*/g, '<em>$1</em>');
  html = html.replace(/`([^`]+)`/g, '<code>$1</code>');
  html = html.replace(/\n/g, '<br>');

  return html;
}

const pill = (t, c = '') =>
  `<span class="pill ${c}">${esc(t)}</span>`;

const tbl = (h, rows) =>
  `<div class="tw"><table>
    <thead><tr>${h.map(x => `<th>${esc(x)}</th>`).join('')}</tr></thead>
    <tbody>${rows.length
      ? rows.map(r => `<tr>${r.map(c => `<td>${c == null ? '—' : esc(c)}</td>`).join('')}</tr>`).join('')
      : `<tr><td colspan="${Math.max(h.length,1)}">No records found.</td></tr>`
    }</tbody>
  </table></div>`;

const stat = (l, v, n, i) =>
  `<div class="card stat hov">
    <div class="ic">${ic(i)}</div>
    <small>${esc(l)}</small>
    <b>${esc(v)}</b>
    <span>${esc(n)}</span>
  </div>`;

const head = (t, s, r = '') =>
  `<div class="ph"><div><h2>${esc(t)}</h2><p>${esc(s)}</p></div><div>${r}</div></div>`;

const ro = () => S.role === 'Admin' ? '' : pill('Read-only access');

const toast = m => {
  const t = document.createElement('div');
  t.className = 'toast';
  t.textContent = m;
  $('#toasts').append(t);
  setTimeout(() => t.remove(), 2800);
};

function modal(html) {
  const o = document.createElement('div');
  o.className = 'overlay';
  o.innerHTML = `<div class="modal">${html}</div>`;

  const close = () => {
    o.remove();
    document.removeEventListener('keydown', escKey);
  };

  const escKey = e => e.key === 'Escape' && close();

  document.addEventListener('keydown', escKey);
  o.addEventListener('mousedown', e => e.target === o && close());

  $('#modalRoot').append(o);
  o.close = close;

  $$('[data-close]', o).forEach(b => b.onclick = close);

  return o;
}

const hl = sql =>
  esc(sql).replace(
    /\b(SELECT|FROM|WHERE|JOIN|ON|GROUP BY|ORDER BY|INSERT INTO|VALUES|UPDATE|SET|DELETE|COUNT|DESC|AS)\b/gi,
    '<span class="k">$1</span>'
  );

const ROLE_CONFIG = {
  Admin: {
    desc: 'University-wide access. Write operations require your explicit approval.',
    prefix: 'AD_',
    nav: [
      ['Dashboard','grid'],
      ['AI Assistant','spark'],
      ['Database Explorer','db'],
      ['Database Health','heart'],
      ['User Management','users'],
      ['Activity Logs','log'],
      ['Settings','gear']
    ]
  },
  HOD: {
    desc: 'Department-scoped access to your students, teachers, courses and enrollments. Read-only.',
    prefix: 'HOD_',
    nav: [
      ['Dashboard','grid'],
      ['AI Assistant','spark'],
      ['Department Records','folder'],
      ['Department Reports','chart'],
      ['Database Explorer','db'],
      ['Settings','gear']
    ]
  },
  Staff: {
    desc: 'Read-only access to assigned department records.',
    prefix: 'ST_',
    nav: [
      ['Dashboard','grid'],
      ['AI Assistant','spark'],
      ['Assigned Records','folder'],
      ['Database Explorer','db'],
      ['Settings','gear']
    ]
  }
};

const S = {
  role:'Admin',
  user:'',
  departmentId:null,
  page:'Dashboard',
  chat:[],
  tables:{},
  selectedTable:'students',
  tab:'schema',
  health:null,
  dashboard:null,
  logF:'All',
  set:[true,false,true],
  pending:''
};

async function api(path, options = {}) {
  const response = await fetch(`${API_BASE}${path}`, {
    ...options,
    headers: {
      'Content-Type':'application/json',
      ...(options.headers || {})
    }
  });

  const data = await response.json().catch(() => ({
    detail:'The service returned an invalid response.'
  }));

  if (!response.ok) {
    throw new Error(
      data.detail || data.error || `Request error ${response.status}`
    );
  }

  return data;
}

function setApiStatus(online, label) {
  const el = $('#apiStatus');
  if (!el) return;

  el.innerHTML = `<i></i>${esc(label)}`;
  el.classList.toggle('offline', !online);
}

async function checkApi() {
  try {
    const r = await api('/');
    setApiStatus(true, 'System Ready');
  } catch {
    setApiStatus(false, 'System Offline');
  }
}

const tabs = $$('.tab');
const indicator = $('.tab-ind');

function pickRole(role) {
  S.role = role;

  const i = tabs.findIndex(t => t.dataset.role === role);

  tabs.forEach(t =>
    t.classList.toggle('active', t.dataset.role === role)
  );

  if (indicator) {
    indicator.style.transform = `translateX(${i * 100}%)`;
  }

  $('#roleDesc').textContent = ROLE_CONFIG[role].desc;

  $('#uid').placeholder =
    role === 'Admin' ? 'e.g. AD_admin' :
    role === 'HOD' ? 'e.g. HOD_1' : 'e.g. ST_1';
}

tabs.forEach(t => t.onclick = () => pickRole(t.dataset.role));
pickRole('Admin');

const eye = $('#eye');

if (eye) {
  eye.innerHTML = ic('eye');

  eye.onclick = () => {
    const show = $('#pw').type === 'password';
    $('#pw').type = show ? 'text' : 'password';
    eye.innerHTML = ic(show ? 'eyeoff' : 'eye');
  };
}

$('#forgot').onclick = e => {
  e.preventDefault();

  modal(`
    <div class="warnic">${ic('lock')}</div>
    <h3>Password reset unavailable</h3>
    <p>Password reset is not available. Please contact your administrator for assistance.</p>
    <div class="acts"><button class="btn primary" data-close>Close</button></div>
  `);
};

$('#loginForm').onsubmit = async e => {
  e.preventDefault();

  const username = $('#uid').value.trim();

  const valid =
    S.role === 'Admin' ? /^AD_.+/i.test(username) :
    S.role === 'HOD' ? /^HOD_\d+$/i.test(username) :
    /^ST_\d+$/i.test(username);

  if (!valid) {
    toast(`Enter a valid ${S.role} user ID (${ROLE_CONFIG[S.role].prefix}${S.role === 'Admin' ? 'yourname' : 'departmentId'}).`);
    return;
  }

  const b = $('#signin');
  b.disabled = true;
  b.innerHTML = '<div class="spin"></div><span>Please wait…</span>';

  try {
    await api('/');

    S.user = username;

    const match = username.match(/_(\d+)$/);
    S.departmentId = match ? Number(match[1]) : null;

    S.chat = [];
    S.dashboard = null;
    S.tables = {};
    S.health = null;

    enter();
    toast('Welcome to QueryMate AI');

  } catch (err) {
    toast(`Unable to sign in: ${err.message}`);

  } finally {
    b.disabled = false;
    b.innerHTML = '<span>Sign in</span>';
  }
};

function enter() {
  $('#login').classList.add('hidden');
  $('#app').classList.remove('hidden');

  $('#avatar').textContent = S.user.slice(0,2).toUpperCase();

  $('#nav').innerHTML = ROLE_CONFIG[S.role].nav
    .map(([n,i]) =>
      `<button class="nav-item" data-p="${esc(n)}">${ic(i)}${esc(n)}</button>`
    ).join('');

  $$('[data-p]').forEach(b =>
    b.onclick = () => nav(b.dataset.p)
  );

  nav('Dashboard', true);
  checkApi();
}

const closeMenu = () => {
  $('#sidebar').classList.remove('open');
  $('#scrim').classList.remove('on');
};

$('#logout').innerHTML = ic('out') + 'Sign out';

$('#logout').onclick = () => {
  $('#app').classList.add('hidden');
  $('#login').classList.remove('hidden');
  $('#pw').value = '';
  S.user = '';
  S.chat = [];
  closeMenu();
};

$('#menuBtn').innerHTML = ic('menu');

$('#menuBtn').onclick = () => {
  $('#sidebar').classList.add('open');
  $('#scrim').classList.add('on');
};

$('#scrim').onclick = closeMenu;

function nav(page, first = false) {
  S.page = page;
  closeMenu();

  $$('.nav-item[data-p]').forEach(b =>
    b.classList.toggle('active', b.dataset.p === page)
  );

  $('#crumb').textContent = `${S.role} · ${page}`;

  const view = $('#view');

  const go = () => {
    view.innerHTML = VIEWS[page]();
    view.classList.remove('leaving');
    bind(page);
    window.scrollTo(0,0);
  };

  if (first) {
    go();
  } else {
    view.classList.add('leaving');
    setTimeout(go,120);
  }
}

function loading(text = 'Loading live data…') {
  return `<div class="card"><div class="expl"><span class="dots"><span></span><span></span><span></span></span> ${esc(text)}</div></div>`;
}

function unavailable(text) {
  return `<div class="note wait">${ic('alert')}${esc(text)}</div>`;
}

const VIEWS = {
  Dashboard() {
    const d = S.dashboard?.counts;

    const keys = [
      ['Students','students','users'],
      ['Courses','courses','book'],
      ['Teachers','teachers','badge'],
      ['Departments','departments','grid'],
      ['Enrollments','enrollments','file']
    ];

    return head(
      `Welcome, ${S.user}`,
      S.role === 'HOD'
        ? 'Department overview from your assigned university records.'
        : S.role === 'Staff'
          ? 'Your read-only department overview.'
          : 'Live university database overview.'
    ) +
      (d
        ? `<div class="grid g4 mb">${keys.map(([label,k,icon]) =>
            stat(label,d[k] ?? '—','Live database count',icon)
          ).join('')}</div>`
        : loading('Loading dashboard counts…')
      ) +
      `<div class="grid g2">
        <div class="card">
          <h3>Ask QueryMate</h3>
          <p style="color:var(--mut);margin-bottom:14px">Ask about students, courses, enrollments, teachers or university policies.</p>
          <div class="composer">
            <input id="dq" placeholder="How many students are in my department?">
            <button class="send" id="dgo" aria-label="Ask">${ic('send')}</button>
          </div>
        </div>
        <div class="card">
          <h3>System Information</h3>
          <div class="list">
            <div class="li">University Database ${pill('Connected','ok')}</div>
            <div class="li">Role ${pill(S.role)}</div>
            ${S.departmentId ? `<div class="li">Department ID ${pill(S.departmentId)}</div>` : ''}
          </div>
        </div>
      </div>`;
  },

  'AI Assistant'() {
    return `
      <div class="chat">
        <div class="chat-top">
          <div><h2 style="font-size:24px;font-weight:800;letter-spacing:-.03em">AI Assistant</h2></div>
          <div style="display:flex;gap:10px;align-items:center">
            ${pill('Live','ok')}
            <button class="btn ghost sm" id="clr">${ic('trash')} Clear chat</button>
          </div>
        </div>
        <div class="thread" id="thread"></div>
        <div class="composer">
          <textarea id="q" rows="1" placeholder="Type your own question about university data or policies…" autocomplete="off" aria-label="Type your question"></textarea>
          <button class="send" id="sendQ" type="button" aria-label="Send">${ic('send')}</button>
        </div>
        <div class="ro">${ic('lock')}${S.role === 'Admin'
          ? 'Write operations are not executed until you approve the exact generated SQL.'
          : 'Read-only access. Database changes are disabled for your role.'
        }</div>
      </div>`;
  },

  'Database Explorer'() {
    const names = Object.keys(S.tables || {});

    if (!names.length) {
      return head('Database Explorer','Browse live tables from university.db.') + loading();
    }

    if (!names.includes(S.selectedTable)) {
      S.selectedTable = names[0];
    }

    const data = S.tables[S.selectedTable] || {
      columns:[],
      records:[],
      record_count:0
    };

    const cols = data.columns || [];

    return head('Database Explorer','Live schema and sample records from university.db.') +
      `<div class="grid" style="grid-template-columns:260px 1fr">
        <div class="card">
          <b>university.db</b>
          ${names.map(n =>
            `<button class="nav-item ${n === S.selectedTable ? 'active' : ''}" data-table="${esc(n)}" style="justify-content:space-between">
              <span>${esc(n)}</span><small>${S.tables[n].record_count} rows</small>
            </button>`
          ).join('')}
        </div>
        <div>
          <div class="card mb">
            <b style="font-size:18px">${esc(S.selectedTable)}</b>
            &nbsp;${pill(`${data.record_count} records`)}
            ${pill(`${cols.length} columns`)}
          </div>
          <div class="chips mb">
            <button class="chip ${S.tab === 'schema' ? 'on' : ''}" data-tab="schema">Schema</button>
            <button class="chip ${S.tab === 'sample' ? 'on' : ''}" data-tab="sample">Sample records</button>
          </div>
          ${S.tab === 'schema'
            ? tbl(['Column','Type','Key','Required'],cols.map(c => [
                c.name,c.type,c.primaryKey ? 'Primary key' : '—',c.notNull ? 'Yes' : 'No'
              ]))
            : renderRecords(data.records || [])
          }
        </div>
      </div>`;
  },

  'Database Health'() {
    const h = S.health;

    if (!h) {
      return head('Database Health','Live health report from university.db.') + loading();
    }

    const issues = h.active_issues || [];

    const noIndex = (h.tables_without_indexes || []).length
      ? tbl(['Table'],h.tables_without_indexes.map(x => [x]))
      : '<p>No tables reported.</p>';

    const duplicates = (h.duplicates || []).length
      ? tbl(['Table','Column','Value','Count'],h.duplicates.map(x => [
          x.table,x.column,x.value,x.count
        ]))
      : '<p>No duplicate values reported.</p>';

    const issueRows = issues.length
      ? issues.map(x => `<div class="li">${esc(x)}${pill('Warning','warn')}</div>`).join('')
      : `<div class="li">No active issues reported.${pill('Healthy','ok')}</div>`;

    return head(
      'Database Health',
      'Live report generated by the existing database health checker.',
      pill(h.status,h.status === 'GOOD' ? 'ok' : 'warn')
    ) +
      `<div class="grid g4 mb">
        ${stat('Connection',h.status === 'CRITICAL' ? 'Issue' : 'Online','SQLite database','heart')}
        ${stat('Database size',`${(h.database_size / 1024).toFixed(1)} KB`,'Actual file size','db')}
        ${stat('Tables',h.total_tables,'User-created tables','grid')}
        ${stat('Records',h.total_records,'Across all tables','file')}
      </div>
      <div class="grid" style="grid-template-columns:1fr 1fr">
        <div class="card">
          <h3>Tables without indexes</h3>
          ${noIndex}
          <h3 style="margin-top:18px">Duplicate values</h3>
          ${duplicates}
        </div>
        <div class="card">
          <h3>Active issues</h3>
          <div class="list">${issueRows}</div>
        </div>
      </div>`;
  },

  'Department Records'() {
    return head('Department Records','Real records visible to your HOD department.') + renderDepartmentTables();
  },

  'Department Reports'() {
    return head('Department Reports','Counts and records from your department only.') + renderDepartmentTables();
  },

  'Assigned Records'() {
    return head('Assigned Records','Read-only records available to your assigned department.') + renderDepartmentTables();
  },

  'User Management'() {
    return head('User Management','Account administration is currently unavailable.') +
      unavailable('User management is not currently available. User creation, role changes and account status cannot be managed here.');
  },

  'Activity Logs'() {
    return head('Activity Logs','Activity log records are currently unavailable.') +
      unavailable('Activity history is not available yet. No sample activity records are displayed.');
  },

  Settings() {
    return head('Settings','Application and session information.') +
      `<div class="grid" style="grid-template-columns:1fr 1fr">
        <div class="card">
          <h3>Current session</h3>
          <div class="list">
            <div class="li">User ID ${pill(S.user)}</div>
            <div class="li">Role ${pill(S.role)}</div>
            ${S.departmentId ? `<div class="li">Department ID ${pill(S.departmentId)}</div>` : ''}
          </div>
        </div>
        <div class="card">
          <h3>Security note</h3>
          <p style="color:var(--mut)">Your access level is determined by your role-specific User ID. Keep your account details secure.</p>
        </div>
      </div>`;
  }
};

function renderRecords(records) {
  if (!records.length) {
    return '<p class="note wait">No records available.</p>';
  }

  const cols = Object.keys(records[0]);

  return tbl(cols,records.map(r => cols.map(c => r[c])));
}

function renderDepartmentTables() {
  const names = Object.keys(S.tables || {});

  if (!names.length) return loading();

  return `<div class="grid g2">${
    names.map(name => {
      const d = S.tables[name];

      return `<div class="card">
        <h3>${esc(name)} ${pill(`${d.record_count} rows`)}</h3>
        ${renderRecords((d.records || []).slice(0,5))}
      </div>`;
    }).join('')
  }</div>`;
}

async function loadDashboard() {
  try {
    S.dashboard = await api(
      `/api/dashboard?username=${encodeURIComponent(S.user)}`
    );
  } catch (e) {
    toast(`Dashboard: ${e.message}`);
  }
}

async function loadTables(table = null) {
  const q = new URLSearchParams({
    username:S.user,
    limit:'10'
  });

  if (table) q.set('table',table);

  const data = await api(`/api/tables?${q}`);

  if (table) {
    S.tables = {...S.tables,...data.tables};
  } else {
    S.tables = data.tables || {};
  }
}

async function loadHealth() {
  S.health = await api(
    `/api/health?username=${encodeURIComponent(S.user)}`
  );
}

function bind(page) {
  if (page === 'Dashboard') {
    if (!S.dashboard) {
      loadDashboard().then(() => {
        if (S.page === 'Dashboard') nav('Dashboard',true);
      });
    }

    const go = () => {
      S.pending = $('#dq').value.trim();
      nav('AI Assistant');
    };

    $('#dgo').onclick = go;
    $('#dq').onkeydown = e => e.key === 'Enter' && go();
  }

  if (page === 'AI Assistant') {
    initChat();
  }

  if (
    page === 'Database Explorer' ||
    page === 'Department Records' ||
    page === 'Department Reports' ||
    page === 'Assigned Records'
  ) {
    if (!Object.keys(S.tables).length) {
      loadTables().then(() => {
        if (S.page === page) nav(page,true);
      }).catch(e => toast(`Tables: ${e.message}`));
    }

    $$('[data-table]').forEach(b => {
      b.onclick = () => {
        S.selectedTable = b.dataset.table;
        nav(page,true);
      };
    });

    $$('[data-tab]').forEach(b => {
      b.onclick = () => {
        S.tab = b.dataset.tab;
        nav(page,true);
      };
    });
  }

  if (page === 'Database Health' && !S.health) {
    loadHealth().then(() => {
      if (S.page === page) nav(page,true);
    }).catch(e => toast(`Health: ${e.message}`));
  }

  if (page === 'Settings') {
    $$('.switch[data-set]').forEach(b => {
      b.onclick = () => {
        S.set[b.dataset.set] = !S.set[b.dataset.set];
        b.classList.toggle('on');
      };
    });
  }
}

const refresh = () => nav(S.page,true);

/* ---------------- live AI chat ---------------- */

const EXAMPLES = [
  'List students in my department',
  'Show courses and their teachers',
  'How many enrollments are recorded?',
  'What is the university attendance policy?',
  'Explain the academic policy for probation'
];

function render() {
  const thread = $('#thread');

  if (!thread) return;

  if (!S.chat.length) {
    const examples = S.role === 'Admin'
      ? [...EXAMPLES,'Add a new student (Admin approval required)']
      : EXAMPLES;

    thread.innerHTML = `
      <div class="hello">
        <div class="orb"></div>
        <h2>How can I help you today?</h2>
        <p>Ask in plain English. QueryMate uses live university data and the policy knowledge base.</p>
        <div class="chips">
          ${examples.map(x =>
            `<button class="chip" data-example="${esc(x)}">${esc(x)}</button>`
          ).join('')}
        </div>
      </div>`;

    $$('[data-example]',thread).forEach(b =>
      b.onclick = () => ask(b.dataset.example)
    );

    return;
  }

  thread.innerHTML = S.chat.map((m,i) => {
    if (m.loading) {
      return `
        <div class="msg-u">${esc(m.q)}</div>
        <div class="msg-a">
          <div class="expl">
            <span class="dots"><span></span><span></span><span></span></span>
            QueryMate is checking your request…
          </div>
        </div>`;
    }

    let body = '';

    if (m.denied) {
      body += `
        <div class="note bad">
          ${ic('lock')}
          ${esc(m.answer || 'This request was denied by system security rules.')}
        </div>`;
    } else {
      if (m.sql) {
        body += `
          <div class="sql">
            <div class="sql-h">
              <span>Generated SQL · ${esc(m.operation || 'QUERY')}</span>
              <button data-copy="${i}">Copy SQL</button>
            </div>
            <pre>${hl(m.sql)}</pre>
          </div>`;
      }

      if (m.columns?.length) {
        body += renderRecords(m.rows || []);
      }

      if (m.policy_context) {
        body += `
          <details class="card" style="margin-top:12px">
            <summary>Retrieved policy passages</summary>
            <pre style="white-space:pre-wrap">${esc(m.policy_context)}</pre>
          </details>`;
      }

      body += `
        <div class="expl">
          <b>QueryMate:</b>
          ${formatAnswer(m.answer || 'Request completed.')}
        </div>`;

      if (m.requires_approval) {
        body += `
          <div class="note wait">
            ${ic('alert')}
            Waiting for your approval. The SQL has not been executed.
            <button class="btn primary sm" data-review="${i}" style="margin-left:auto">Review</button>
          </div>`;
      } else if (
        m.success &&
        m.operation &&
        ['INSERT','UPDATE','DELETE'].includes(m.operation)
      ) {
        body += `
          <div class="note ok">
            ${ic('check')}
            ${esc(m.operation)} completed. ${esc(m.message || '')}
          </div>`;
      } else if (m.error && !m.answer) {
        body += `<div class="note bad">${esc(m.error)}</div>`;
      }
    }

    return `
      <div class="msg-u">${esc(m.q)}</div>
      <div class="msg-a">${body}</div>`;
  }).join('');

  $$('[data-copy]',thread).forEach(b => {
    b.onclick = () => {
      navigator.clipboard?.writeText(S.chat[+b.dataset.copy].sql);
      b.textContent = 'Copied';
    };
  });

  $$('[data-review]',thread).forEach(b => {
    b.onclick = () => review(+b.dataset.review);
  });

  thread.scrollTop = thread.scrollHeight;
}

async function ask(question) {
  const q = question.trim();

  if (!q) return;

  const msg = {q,loading:true};

  S.chat.push(msg);
  render();

  const input = $('#q');

  if (input) input.value = '';

  try {
    const result = await api('/ask',{
      method:'POST',
      body:JSON.stringify({
        username:S.user,
        question:q,
        user_context:{
          role:S.role,
          user_id:S.user,
          department_id:S.departmentId,
          approved:false,
          pending_sql:null
        }
      })
    });

    Object.assign(msg,result,{
      loading:false,
      success:result.query_result?.success ?? !result.denied,
      error:result.query_result?.error || '',
      denied:!!result.denied
    });

    if (result.requires_approval && S.role !== 'Admin') {
      msg.denied = true;
      msg.answer = 'Only an Admin can approve write operations.';
    }

  } catch (e) {
    Object.assign(msg,{
      loading:false,
      denied:true,
      answer:`Your request could not be completed: ${e.message}`
    });
  }

  render();
}

function review(i) {
  const m = S.chat[i];

  if (!m?.approval_token) {
    return toast('Approval token is missing. Ask QueryMate again.');
  }

  const op = m.operation || 'WRITE';

  const dialog = modal(`
    <div class="warnic ${op === 'DELETE' ? 'bad' : 'warn'}">
      ${ic(op === 'DELETE' ? 'trash' : op === 'UPDATE' ? 'edit' : 'plus')}
    </div>
    <h3>Confirm ${esc(op)}</h3>
    <p>${esc(m.answer || 'Review the exact SQL generated by QueryMate.')}</p>
    <div class="sql" style="margin-top:14px">
      <pre>${hl(m.sql)}</pre>
    </div>
    <div class="note wait">
      This exact SQL statement will be executed. No replacement query will be generated.
    </div>
    <div class="acts">
      <button class="btn ghost" id="cancelApproval">Cancel</button>
      <button class="btn ${op === 'DELETE' ? 'danger' : 'primary'}" id="approveSQL">
        Approve ${esc(op)}
      </button>
    </div>
  `);

  $('#cancelApproval',dialog).onclick = () => {
    dialog.close();
    m.approval_cancelled = true;
    render();
  };

  $('#approveSQL',dialog).onclick = async () => {
    const btn = $('#approveSQL',dialog);

    btn.disabled = true;
    btn.textContent = 'Executing…';

    try {
      const result = await api('/api/approve',{
        method:'POST',
        body:JSON.stringify({
          username:S.user,
          approval_token:m.approval_token
        })
      });

      m.requires_approval = false;
      m.approval_token = null;
      m.success = result.success;
      m.denied = !result.success;
      m.answer = result.message || (
        result.success
          ? 'Operation executed successfully.'
          : 'Operation was not executed.'
      );

      m.query_result = result;

      if (result.success) {
        m.columns = result.columns || [];
        m.rows = result.rows || [];
        m.operation = result.operation || op;
      }

      dialog.close();
      render();

      toast(
        result.success
          ? `${op} approved and executed.`
          : (result.message || 'Execution failed.')
      );

    } catch (e) {
      btn.disabled = false;
      btn.textContent = `Approve ${op}`;
      toast(`Approval failed: ${e.message}`);
    }
  };
}

function initChat() {
  render();

  const input = $('#q');
  const send = $('#sendQ');
  const clear = $('#clr');

  if (input) {
    input.disabled = false;
    input.readOnly = false;
    input.removeAttribute('disabled');
    input.removeAttribute('readonly');
    input.style.pointerEvents = 'auto';
    input.style.userSelect = 'text';

    input.addEventListener('keydown',e => {
      if (e.key === 'Enter' && !e.shiftKey) {
        e.preventDefault();
        ask(input.value);
      }
    });
  }

  if (send) {
    send.addEventListener('click',() => ask(input?.value || ''));
  }

  if (clear) {
    clear.addEventListener('click',() => {
      S.chat = [];
      render();

      const field = $('#q');
      if (field) field.focus();
    });
  }

  if (S.pending) {
    const q = S.pending;
    S.pending = '';
    ask(q);
  } else if (input) {
    input.focus();
  }
}

checkApi();
