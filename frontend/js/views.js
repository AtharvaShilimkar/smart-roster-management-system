/**
 * Dynamic View Renderers for Roster Management
 */

// -----------------------------------------------------------------------------
// 1. Company-Wide Matrix View
// -----------------------------------------------------------------------------
function renderCompanyMatrix() {
  const container = document.getElementById('matrix-container');
  if (!AppState.bootstrapData) return;

  const { roster, employees, pods } = AppState.bootstrapData;
  const podMap = {};
  pods.forEach(p => podMap[p.id] = p.name);

  // Filter employees
  let filtered = employees;
  if (AppState.companyFilterPod !== 'ALL') {
    filtered = filtered.filter(e => e.pod_id === AppState.companyFilterPod);
  }
  if (AppState.companySearchQuery) {
    const q = AppState.companySearchQuery;
    filtered = filtered.filter(e =>
      e.name.toLowerCase().includes(q) ||
      e.id.toLowerCase().includes(q) ||
      e.skills.some(s => s.toLowerCase().includes(q)) ||
      e.brand_assignments.some(ba => ba.brand_id.toLowerCase().includes(q))
    );
  }

  // Calculate days in month
  const [yearStr, monthStr] = AppState.currentMonth.split('-');
  const year = parseInt(yearStr);
  const month = parseInt(monthStr);
  const numDays = new Date(year, month, 0).getDate();

  const days = [];
  const dayNames = ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'];
  for (let d = 1; d <= numDays; d++) {
    const dt = new Date(year, month - 1, d);
    const dayName = dayNames[dt.getDay()];
    const isWeekend = dt.getDay() === 0 || dt.getDay() === 6;
    const dateStr = `${year}-${String(month).padStart(2, '0')}-${String(d).padStart(2, '0')}`;
    days.push({ day: d, dateStr, dayName, isWeekend });
  }

  let html = `
    <table class="matrix-table w-full text-left text-xs border-collapse">
      <thead>
        <tr class="border-b border-slate-800">
          <th class="matrix-corner-cell py-3 px-3 text-slate-300 font-bold min-w-[190px] border-r border-slate-800">
            Employee & Pod
          </th>
          <th class="matrix-header-cell py-3 px-3 text-slate-400 font-semibold min-w-[130px] border-r border-slate-800">
            Assignments
          </th>
  `;

  days.forEach(d => {
    const weekendClass = d.isWeekend ? 'bg-slate-800/80 text-teal-400' : 'text-slate-300';
    html += `
      <th class="matrix-header-cell py-2 px-1 text-center font-mono border-r border-slate-800/60 min-w-[36px] ${weekendClass}">
        <div class="text-[10px] font-medium uppercase text-slate-400">${d.dayName}</div>
        <div class="text-xs font-bold">${String(d.day).padStart(2, '0')}</div>
      </th>
    `;
  });

  html += `
          <th class="matrix-header-cell py-3 px-2 text-center text-slate-400 font-semibold min-w-[45px]">W</th>
          <th class="matrix-header-cell py-3 px-2 text-center text-slate-400 font-semibold min-w-[45px]">WO</th>
          <th class="matrix-header-cell py-3 px-2 text-center text-slate-400 font-semibold min-w-[45px]">LV</th>
        </tr>
      </thead>
      <tbody class="divide-y divide-slate-800/60">
  `;

  filtered.forEach(emp => {
    const empShifts = roster.assignments[emp.id] || {};
    let workCount = 0;
    let offCount = 0;
    let leaveCount = 0;

    const brandBadges = emp.brand_assignments.map(ba =>
      `<span class="px-1.5 py-0.5 rounded text-[10px] font-mono bg-slate-800 text-teal-300 border border-slate-700">${ba.brand_id}</span>`
    ).join(' ') || '<span class="text-slate-500 text-[10px] italic">Floater</span>';

    html += `
      <tr class="hover:bg-slate-800/40 transition">
        <td class="sticky-col-1 py-2 px-3 border-r border-slate-800 bg-slate-900/95">
          <div class="flex items-center space-x-2">
            <span class="w-6 h-6 rounded-md ${emp.is_pod_lead ? 'bg-indigo-600/30 text-indigo-400 border border-indigo-500/40' : 'bg-slate-800 text-slate-400'} flex items-center justify-center font-bold text-[10px]">
              ${emp.name.split(' ').map(n => n[0]).join('')}
            </span>
            <div class="truncate">
              <div class="font-semibold text-slate-200 hover:text-teal-400 cursor-pointer" onclick="selectEmployeeProfile('${emp.id}')">
                ${emp.name} ${emp.is_pod_lead ? '<span class="text-[9px] px-1 py-0.2 rounded bg-indigo-500/20 text-indigo-300 ml-1 font-bold">LEAD</span>' : ''}
              </div>
              <div class="text-[10px] text-slate-400">${emp.pod_id}</div>
            </div>
          </div>
        </td>
        <td class="py-2 px-3 border-r border-slate-800">
          <div class="flex flex-wrap gap-1">${brandBadges}</div>
        </td>
    `;

    days.forEach(d => {
      const shift = empShifts[d.dateStr];
      const status = shift ? shift.status : 'WEEKLY_OFF';
      const isBackup = shift && shift.is_backup;

      let badgeCode = 'WO';
      let cssClass = 'shift-WEEKLY_OFF';

      if (status === 'WORKING') {
        workCount++;
        if (isBackup) {
          badgeCode = 'BK';
          cssClass = 'shift-BACKUP';
        } else {
          badgeCode = 'W';
          cssClass = 'shift-WORKING';
        }
      } else if (status === 'WEEKLY_OFF') {
        badgeCode = 'WO';
        cssClass = 'shift-WEEKLY_OFF';
        offCount++;
      } else if (status === 'PLANNED_LEAVE') {
        badgeCode = 'LV';
        cssClass = 'shift-PLANNED_LEAVE';
        leaveCount++;
      } else if (status === 'COMP_OFF') {
        badgeCode = 'CO';
        cssClass = 'shift-COMP_OFF';
        leaveCount++;
      } else if (status === 'HOLIDAY_OFF') {
        badgeCode = 'H';
        cssClass = 'shift-HOLIDAY_OFF';
        offCount++;
      }

      html += `
        <td class="p-1 text-center border-r border-slate-800/40">
          <div class="shift-cell w-7 h-7 mx-auto rounded flex items-center justify-center font-mono font-bold text-[10px] ${cssClass}"
               data-emp-id="${emp.id}"
               data-emp-name="${emp.name}"
               data-date="${d.dateStr}"
               data-status="${status}"
               data-notes="${(shift && shift.notes) || ''}"
               title="${emp.name} | ${d.dateStr} | Status: ${status} ${shift && shift.notes ? ' (' + shift.notes + ')' : ''}"
               onclick="openCellEditor(this)">
            ${badgeCode}
          </div>
        </td>
      `;
    });

    html += `
        <td class="py-2 px-2 text-center font-semibold text-emerald-400 font-mono">${workCount}</td>
        <td class="py-2 px-2 text-center font-semibold text-slate-400 font-mono">${offCount}</td>
        <td class="py-2 px-2 text-center font-semibold text-rose-400 font-mono">${leaveCount}</td>
      </tr>
    `;
  });

  html += `</tbody></table>`;
  container.innerHTML = html;
}

// -----------------------------------------------------------------------------
// 2. Pod-Wise View
// -----------------------------------------------------------------------------
function renderPodsView() {
  const container = document.getElementById('pod-cards-container');
  if (!AppState.bootstrapData) return;

  const { pods, employees, brands, roster } = AppState.bootstrapData;
  const empMap = {};
  employees.forEach(e => empMap[e.id] = e);

  let cardsHtml = '';
  pods.forEach(pod => {
    const podEmps = employees.filter(e => e.pod_id === pod.id);
    const podBrands = brands.filter(b => b.pod_id === pod.id);
    const lead = empMap[pod.lead_id];

    // Compute pod health score
    const podConflicts = roster.conflicts.filter(c => {
      const b = brands.find(brand => brand.id === c.brand_id);
      return b && b.pod_id === pod.id;
    });
    const criticals = podConflicts.filter(c => c.severity === 'CRITICAL').length;
    const healthBadge = criticals === 0
      ? '<span class="px-2 py-0.5 rounded-full text-[10px] font-bold bg-emerald-500/20 text-emerald-400 border border-emerald-500/30">Healthy (100%)</span>'
      : `<span class="px-2 py-0.5 rounded-full text-[10px] font-bold bg-rose-500/20 text-rose-400 border border-rose-500/30">${criticals} Gaps Active</span>`;

    cardsHtml += `
      <div class="bg-slate-900 border border-slate-800 hover:border-teal-500/40 rounded-xl p-5 transition cursor-pointer shadow-sm"
           onclick="showPodDetails('${pod.id}')">
        <div class="flex items-center justify-between mb-3">
          <span class="px-2 py-0.5 rounded text-xs font-mono font-bold bg-slate-800 text-teal-400 border border-slate-700">${pod.id}</span>
          ${healthBadge}
        </div>
        <h4 class="text-sm font-bold text-white">${pod.name}</h4>
        <p class="text-[11px] text-slate-400 mt-1 line-clamp-2">${pod.description}</p>

        <div class="mt-4 pt-3 border-t border-slate-800 flex items-center justify-between text-xs text-slate-300">
          <div>
            <div class="text-[10px] text-slate-500">Pod Lead</div>
            <div class="font-semibold text-indigo-400">${lead ? lead.name : 'Unassigned'}</div>
          </div>
          <div class="text-right">
            <div class="text-[10px] text-slate-500">Team Size</div>
            <div class="font-semibold text-slate-200">${podEmps.length} Staff (${podBrands.length} Brands)</div>
          </div>
        </div>
      </div>
    `;
  });

  container.innerHTML = cardsHtml;
  showPodDetails(pods[0].id);
}

function showPodDetails(podId) {
  const { pods, employees, brands, roster } = AppState.bootstrapData;
  const pod = pods.find(p => p.id === podId);
  if (!pod) return;

  document.getElementById('pod-detail-title').innerText = `${pod.name} — Team Roster & Brand Coverage`;
  const tableContainer = document.getElementById('pod-roster-table');

  const podEmps = employees.filter(e => e.pod_id === podId);
  const podBrands = brands.filter(b => b.pod_id === podId);

  let html = `
    <table class="w-full text-left text-xs">
      <thead>
        <tr class="border-b border-slate-800 text-slate-400">
          <th class="py-2.5 px-3">Employee</th>
          <th class="py-2.5 px-3">Role</th>
          <th class="py-2.5 px-3">Primary Brands</th>
          <th class="py-2.5 px-3">Certified Processes</th>
          <th class="py-2.5 px-3">Standard Off</th>
          <th class="py-2.5 px-3">November Shifts</th>
        </tr>
      </thead>
      <tbody class="divide-y divide-slate-800/60">
  `;

  podEmps.forEach(e => {
    const shifts = roster.assignments[e.id] || {};
    const workCount = Object.values(shifts).filter(s => s.status === 'WORKING').length;
    const brandsList = e.brand_assignments.map(ba => ba.brand_id).join(', ') || 'Pod Floater';

    html += `
      <tr class="hover:bg-slate-800/30">
        <td class="py-2.5 px-3 font-semibold text-slate-200">${e.name}</td>
        <td class="py-2.5 px-3">
          ${e.is_pod_lead ? '<span class="px-2 py-0.5 rounded bg-indigo-500/20 text-indigo-400 font-bold text-[10px]">Pod Lead</span>' : '<span class="text-slate-400">Specialist</span>'}
        </td>
        <td class="py-2.5 px-3 font-mono text-teal-400">${brandsList}</td>
        <td class="py-2.5 px-3 text-slate-300">${e.skills.join(', ')}</td>
        <td class="py-2.5 px-3 text-slate-400">${e.weekly_off_days.join(', ')}</td>
        <td class="py-2.5 px-3 font-bold text-emerald-400 font-mono">${workCount} Shifts</td>
      </tr>
    `;
  });

  html += `</tbody></table>`;
  tableContainer.innerHTML = html;
}

// -----------------------------------------------------------------------------
// 3. Brand-Wise Coverage View
// -----------------------------------------------------------------------------
function renderBrandsView() {
  if (!AppState.bootstrapData) return;
  const { brands } = AppState.bootstrapData;

  const select = document.getElementById('brand-select');
  select.innerHTML = brands.map(b =>
    `<option value="${b.id}" ${b.id === AppState.selectedBrandId ? 'selected' : ''}>
      ${b.name} (${b.id}) - ${b.operating_calendar}
    </option>`
  ).join('');

  select.onchange = (e) => {
    AppState.selectedBrandId = e.target.value;
    loadBrandCoverage(AppState.selectedBrandId);
  };

  loadBrandCoverage(AppState.selectedBrandId);
}

async function loadBrandCoverage(brandId) {
  try {
    const res = await fetch(`/api/views/brand/${brandId}?month=${AppState.currentMonth}`);
    if (!res.ok) throw new Error('Failed to load brand coverage');
    const data = await res.json();

    const { brand, assigned_employees, is_single_resource, daily_coverage } = data;

    // Brand metadata header
    const badgeContainer = document.getElementById('brand-badge-info');
    badgeContainer.innerHTML = `
      <span class="px-2.5 py-1 rounded-md text-xs font-semibold ${is_single_resource ? 'bg-amber-500/20 text-amber-300 border border-amber-500/30' : 'bg-teal-500/20 text-teal-300 border border-teal-500/30'}">
        ${is_single_resource ? '⚡ Single-Resource Brand (~80% pattern)' : '👥 Multi-Resource Brand'}
      </span>
      <span class="px-2.5 py-1 rounded-md text-xs font-mono bg-slate-800 text-indigo-300 border border-slate-700">
        Calendar: ${brand.operating_calendar}
      </span>
      <span class="px-2.5 py-1 rounded-md text-xs bg-slate-800 text-slate-300 border border-slate-700">
        Pod: ${brand.pod_id}
      </span>
    `;

    // Render 30-day coverage matrix
    const calendarContainer = document.getElementById('brand-coverage-calendar');
    let calHtml = `
      <div class="mb-4 p-3 bg-slate-800/60 rounded-lg text-xs text-slate-300 flex items-center justify-between">
        <div>
          <span class="font-bold text-white">Assigned Team:</span>
          ${assigned_employees.map(e => `<span class="ml-2 font-semibold text-teal-300">${e.name}</span>`).join(',') || '<span class="text-slate-500 ml-2">None (Floater supported)</span>'}
        </div>
        <div class="text-[11px] text-slate-400">Processes: ${brand.processes.join(', ')}</div>
      </div>
      <div class="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-5 lg:grid-cols-7 gap-2.5">
    `;

    daily_coverage.forEach(day => {
      let bgStyle = 'bg-slate-800/40 border-slate-700/50';
      let statusBadge = '<span class="text-[10px] text-slate-500">Off Day</span>';

      if (day.operating) {
        const hasGap = Object.values(day.processes).some(p => p.is_gap);
        const hasUnder = Object.values(day.processes).some(p => p.is_understaffed);

        if (hasGap) {
          bgStyle = 'bg-rose-950/40 border-rose-500/50';
          statusBadge = '<span class="text-[10px] font-bold text-rose-400">COVERAGE GAP</span>';
        } else if (hasUnder) {
          bgStyle = 'bg-amber-950/40 border-amber-500/50';
          statusBadge = '<span class="text-[10px] font-bold text-amber-400">UNDERSTAFFED</span>';
        } else {
          bgStyle = 'bg-emerald-950/30 border-emerald-500/40';
          statusBadge = '<span class="text-[10px] font-bold text-emerald-400">COVERED</span>';
        }
      }

      calHtml += `
        <div class="border rounded-xl p-2.5 flex flex-col justify-between ${bgStyle}">
          <div>
            <div class="flex items-center justify-between text-xs mb-1">
              <span class="font-mono font-bold text-white">${String(day.day).padStart(2, '0')} ${day.weekday}</span>
              ${statusBadge}
            </div>
      `;

      if (day.operating) {
        calHtml += `<div class="space-y-1 mt-2">`;
        for (const [proc, pinfo] of Object.entries(day.processes)) {
          const color = pinfo.is_gap ? 'text-rose-400' : (pinfo.is_understaffed ? 'text-amber-400' : 'text-slate-300');
          const staffNames = pinfo.staff.map(s => `${s.name}${s.is_backup ? ' (BK)' : ''}`).join(', ') || 'No staff';
          calHtml += `
            <div class="text-[10px] ${color} truncate" title="${proc}: ${staffNames}">
              <span class="font-semibold">${proc.slice(0, 14)}:</span> ${pinfo.assigned}/${pinfo.required}
            </div>
          `;
        }
        calHtml += `</div>`;
      } else {
        calHtml += `<div class="text-[10px] text-slate-500 mt-2 italic">Non-operational</div>`;
      }

      calHtml += `</div></div>`;
    });

    calHtml += `</div>`;
    calendarContainer.innerHTML = calHtml;
  } catch (err) {
    console.error(err);
    showToast('Failed to load brand coverage: ' + err.message, 'error');
  }
}

// -----------------------------------------------------------------------------
// 4. Process-Wise View
// -----------------------------------------------------------------------------
function renderProcessesView() {
  if (!AppState.bootstrapData) return;
  const { brands, employees } = AppState.bootstrapData;
  const table = document.getElementById('process-table');

  const processes = [
    'Customer Support',
    'Abandoned Cart Conversions',
    'Non-Delivery Reports',
    'Retention & Loyalty'
  ];

  let html = `
    <table class="w-full text-left text-xs">
      <thead>
        <tr class="border-b border-slate-800 text-slate-400">
          <th class="py-2.5 px-3">Process</th>
          <th class="py-2.5 px-3">Demanding Brands</th>
          <th class="py-2.5 px-3">Certified Staff Count</th>
          <th class="py-2.5 px-3">Operational Complexity</th>
          <th class="py-2.5 px-3">Sample Team Members</th>
        </tr>
      </thead>
      <tbody class="divide-y divide-slate-800/60">
  `;

  processes.forEach(proc => {
    const demandingBrands = brands.filter(b => b.processes.includes(proc));
    const certifiedEmps = employees.filter(e => e.skills.includes(proc));

    html += `
      <tr class="hover:bg-slate-800/30">
        <td class="py-3 px-3 font-bold text-white">${proc}</td>
        <td class="py-3 px-3 text-slate-300">${demandingBrands.length} Brands</td>
        <td class="py-3 px-3 font-mono font-bold text-teal-400">${certifiedEmps.length} Specialists</td>
        <td class="py-3 px-3">
          ${proc === 'Customer Support' ? '<span class="px-2 py-0.5 rounded text-[10px] font-bold bg-rose-500/20 text-rose-300">365-Day Critical</span>' : '<span class="px-2 py-0.5 rounded text-[10px] font-bold bg-slate-800 text-slate-300">Standard Schedule</span>'}
        </td>
        <td class="py-3 px-3 text-slate-400">${certifiedEmps.slice(0, 3).map(e => e.name).join(', ')}...</td>
      </tr>
    `;
  });

  html += `</tbody></table>`;
  table.innerHTML = html;
}

// -----------------------------------------------------------------------------
// 5. Employee Profile View
// -----------------------------------------------------------------------------
function renderEmployeeView() {
  if (!AppState.bootstrapData) return;
  const { employees } = AppState.bootstrapData;

  const select = document.getElementById('employee-select');
  select.innerHTML = employees.map(e =>
    `<option value="${e.id}" ${e.id === AppState.selectedEmployeeId ? 'selected' : ''}>
      ${e.name} (${e.id}) - ${e.pod_id} ${e.is_pod_lead ? '[LEAD]' : ''}
    </option>`
  ).join('');

  select.onchange = (e) => {
    AppState.selectedEmployeeId = e.target.value;
    loadEmployeeProfile(AppState.selectedEmployeeId);
  };

  loadEmployeeProfile(AppState.selectedEmployeeId);
}

function selectEmployeeProfile(empId) {
  AppState.selectedEmployeeId = empId;
  const empTabBtn = document.querySelector('[data-tab="employee"]');
  if (empTabBtn) empTabBtn.click();
}

function loadEmployeeProfile(empId) {
  const { employees, roster } = AppState.bootstrapData;
  const emp = employees.find(e => e.id === empId);
  if (!emp) return;

  const card = document.getElementById('employee-profile-card');
  const shifts = roster.assignments[emp.id] || {};

  const workDays = Object.values(shifts).filter(s => s.status === 'WORKING').length;
  const offDays = Object.values(shifts).filter(s => s.status === 'WEEKLY_OFF').length;
  const leaveDays = Object.values(shifts).filter(s => s.status === 'PLANNED_LEAVE' || s.status === 'COMP_OFF').length;

  card.innerHTML = `
    <div class="bg-slate-900 border border-slate-800 rounded-xl p-6 shadow-sm">
      <div class="flex flex-wrap items-center justify-between gap-4 border-b border-slate-800 pb-5">
        <div class="flex items-center space-x-4">
          <div class="w-14 h-14 rounded-2xl bg-gradient-to-br from-teal-500 to-indigo-600 flex items-center justify-center font-bold text-xl text-white shadow-lg shadow-teal-500/20">
            ${emp.name.split(' ').map(n => n[0]).join('')}
          </div>
          <div>
            <div class="flex items-center space-x-2">
              <h3 class="text-base font-bold text-white">${emp.name}</h3>
              ${emp.is_pod_lead ? '<span class="px-2 py-0.5 rounded-full text-xs font-bold bg-indigo-500/20 text-indigo-400 border border-indigo-500/30">Pod Lead</span>' : ''}
            </div>
            <p class="text-xs text-slate-400">${emp.email} • ID: ${emp.id}</p>
          </div>
        </div>

        <div class="flex items-center space-x-6 text-xs">
          <div class="text-center">
            <div class="text-slate-400">Scheduled Shifts</div>
            <div class="text-base font-bold text-emerald-400 font-mono">${workDays}</div>
          </div>
          <div class="text-center">
            <div class="text-slate-400">Weekly Offs</div>
            <div class="text-base font-bold text-slate-300 font-mono">${offDays}</div>
          </div>
          <div class="text-center">
            <div class="text-slate-400">Approved Leaves</div>
            <div class="text-base font-bold text-rose-400 font-mono">${leaveDays}</div>
          </div>
        </div>
      </div>

      <div class="grid grid-cols-1 md:grid-cols-3 gap-4 mt-5 text-xs">
        <div class="bg-slate-800/50 p-3.5 rounded-lg border border-slate-700/50">
          <span class="text-slate-400 block mb-1">Operational Pod</span>
          <span class="font-semibold text-slate-200">${emp.pod_id}</span>
        </div>
        <div class="bg-slate-800/50 p-3.5 rounded-lg border border-slate-700/50">
          <span class="text-slate-400 block mb-1">Certified Skill Sets</span>
          <span class="font-semibold text-teal-400">${emp.skills.join(', ')}</span>
        </div>
        <div class="bg-slate-800/50 p-3.5 rounded-lg border border-slate-700/50">
          <span class="text-slate-400 block mb-1">Assigned Brands</span>
          <span class="font-semibold text-indigo-300">${emp.brand_assignments.map(ba => `${ba.brand_id} (${ba.processes.join('+')})`).join(', ') || 'Pod Backup Floater'}</span>
        </div>
      </div>
    </div>
  `;
}

// -----------------------------------------------------------------------------
// 6. Conflicts & Gaps Hub
// -----------------------------------------------------------------------------
function renderConflictsView() {
  const container = document.getElementById('conflicts-container');
  if (!AppState.bootstrapData) return;

  const { roster } = AppState.bootstrapData;
  const conflicts = roster.conflicts || [];

  if (conflicts.length === 0) {
    container.innerHTML = `
      <div class="bg-slate-900 border border-slate-800 rounded-xl p-12 text-center">
        <div class="w-12 h-12 rounded-full bg-emerald-500/20 text-emerald-400 mx-auto flex items-center justify-center font-bold text-xl mb-3">✓</div>
        <h3 class="text-base font-bold text-white">All Operational Constraints Satisfied!</h3>
        <p class="text-xs text-slate-400 mt-1">Zero coverage gaps or policy violations detected for ${AppState.currentMonth}.</p>
      </div>
    `;
    return;
  }

  let html = '';
  conflicts.forEach(c => {
    const isCritical = c.severity === 'CRITICAL';
    const borderCol = isCritical ? 'border-rose-500/40 bg-rose-950/20' : 'border-amber-500/40 bg-amber-950/20';
    const tagBadge = isCritical
      ? '<span class="px-2 py-0.5 rounded text-[10px] font-bold bg-rose-500/20 text-rose-400 border border-rose-500/30">CRITICAL GAP</span>'
      : '<span class="px-2 py-0.5 rounded text-[10px] font-bold bg-amber-500/20 text-amber-300 border border-amber-500/30">WARNING</span>';

    // Backup recommendations list
    let backupOptions = '';
    if (c.backup_recommendations && c.backup_recommendations.length > 0) {
      backupOptions = `
        <div class="mt-3 pt-3 border-t border-slate-800">
          <div class="text-[11px] font-semibold text-slate-300 mb-2">Smart Backup Recommendations (Ranked by Match Score):</div>
          <div class="space-y-1.5">
      `;
      c.backup_recommendations.forEach(cand => {
        backupOptions += `
          <div class="flex items-center justify-between bg-slate-800/80 hover:bg-slate-800 px-3 py-1.5 rounded-lg border border-slate-700 text-xs">
            <div>
              <span class="font-semibold text-teal-300">${cand.employee_name}</span>
              <span class="text-slate-400 ml-2 font-mono text-[10px]">${cand.pod_id} • Status: ${cand.current_status}</span>
              <div class="text-[10px] text-slate-400">${cand.match_reasons}</div>
            </div>
            <button class="px-2.5 py-1 rounded bg-teal-600 hover:bg-teal-500 text-[10px] font-semibold text-white transition"
                    onclick="assignConflictBackup('${c.id}', '${cand.employee_id}')">
              Assign Backup
            </button>
          </div>
        `;
      });
      backupOptions += `</div></div>`;
    }

    html += `
      <div class="border rounded-xl p-4 transition shadow-sm ${borderCol}">
        <div class="flex items-center justify-between">
          <div class="flex items-center space-x-2">
            ${tagBadge}
            <span class="font-mono text-xs text-slate-400">${c.date}</span>
            <span class="font-semibold text-xs text-white">${c.message}</span>
          </div>
          <span class="text-[11px] font-mono text-slate-500">${c.id}</span>
        </div>

        <p class="text-xs text-slate-300 mt-2">${c.explanation}</p>
        <div class="text-[11px] text-slate-400 mt-1 italic">Action: ${c.suggested_action}</div>

        ${backupOptions}
      </div>
    `;
  });

  container.innerHTML = html;
}

async function assignConflictBackup(conflictId, candidateId) {
  try {
    const res = await fetch(`/api/roster/resolve-conflict?conflict_id=${conflictId}&candidate_id=${candidateId}&month=${AppState.currentMonth}`, {
      method: 'POST'
    });
    if (!res.ok) throw new Error('Failed to assign backup');
    const data = await res.json();
    showToast(data.message, 'success');
    await loadBootstrap(AppState.currentMonth);
  } catch (err) {
    showToast('Assignment error: ' + err.message, 'error');
  }
}

// -----------------------------------------------------------------------------
// 7. Master Configuration Database View
// -----------------------------------------------------------------------------
function renderConfigurationMaster() {
  if (!AppState.bootstrapData) return;
  const { brands, pods, holidays, leaves } = AppState.bootstrapData;

  // Brands List
  document.getElementById('master-brands-list').innerHTML = brands.map(b => `
    <div class="p-2.5 bg-slate-800/60 rounded-lg border border-slate-700/60 text-xs flex items-center justify-between">
      <div>
        <div class="font-semibold text-white">${b.name} <span class="font-mono text-[10px] text-slate-400">(${b.id})</span></div>
        <div class="text-[10px] text-teal-400 font-mono mt-0.5">${b.operating_calendar} • ${b.pod_id}</div>
      </div>
      <div class="text-right text-[10px] text-slate-400">
        ${b.processes.join(', ')}
      </div>
    </div>
  `).join('');

  // Pods List
  document.getElementById('master-pods-list').innerHTML = pods.map(p => `
    <div class="p-2.5 bg-slate-800/60 rounded-lg border border-slate-700/60 text-xs flex items-center justify-between">
      <div>
        <div class="font-semibold text-white">${p.name}</div>
        <div class="text-[10px] text-indigo-400 font-mono">Lead ID: ${p.lead_id || 'None'}</div>
      </div>
      <span class="px-2 py-0.5 rounded bg-slate-800 text-[10px] font-mono text-slate-300 border border-slate-700">${p.id}</span>
    </div>
  `).join('');

  // Holidays
  document.getElementById('master-holidays-list').innerHTML = holidays.map(h => `
    <div class="p-2.5 bg-slate-800/60 rounded-lg border border-slate-700/60 text-xs flex items-center justify-between">
      <div>
        <div class="font-semibold text-sky-300">${h.name}</div>
        <div class="text-[10px] text-slate-400 font-mono">${h.date}</div>
      </div>
      <span class="text-[10px] text-slate-400">All Pods</span>
    </div>
  `).join('');

  // Planned Leaves
  document.getElementById('master-leaves-list').innerHTML = leaves.map(l => `
    <div class="p-2.5 bg-slate-800/60 rounded-lg border border-slate-700/60 text-xs flex items-center justify-between">
      <div>
        <div class="font-semibold text-rose-300">${l.employee_id} • ${l.leave_type}</div>
        <div class="text-[10px] text-slate-400">${l.reason}</div>
      </div>
      <div class="text-right font-mono text-[10px] text-slate-300">
        ${l.start_date} → ${l.end_date}
      </div>
    </div>
  `).join('');
}
