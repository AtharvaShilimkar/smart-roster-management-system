/**
 * Dynamic View Renderers for Roster Management (Light Theme Reference)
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
  const dayNames = ['SUN', 'MON', 'TUE', 'WED', 'THU', 'FRI', 'SAT'];
  for (let d = 1; d <= numDays; d++) {
    const dt = new Date(year, month - 1, d);
    const dayName = dayNames[dt.getDay()];
    const isWeekend = dt.getDay() === 0 || dt.getDay() === 6; // Sun or Sat
    const dateStr = `${year}-${String(month).padStart(2, '0')}-${String(d).padStart(2, '0')}`;
    days.push({ day: d, dateStr, dayName, isWeekend });
  }

  let html = `
    <table class="matrix-table w-full text-left text-xs border-collapse">
      <thead>
        <tr class="border-b border-[#e5e7f0]">
          <th class="matrix-corner-cell py-3.5 px-3 text-slate-800 font-bold min-w-[190px] border-r border-[#f1f2f6]">
            Employee & Pod
          </th>
          <th class="matrix-header-cell py-3.5 px-3 text-slate-800 font-bold min-w-[130px] border-r border-[#f1f2f6]">
            Assignments
          </th>
  `;

  days.forEach(d => {
    // Weekends (Sun, Sat) get the distinctive emerald green text matching the reference
    const headerColor = d.isWeekend ? 'text-[#059669]' : 'text-slate-800';
    const dayNameColor = d.isWeekend ? 'text-[#059669]' : 'text-slate-500';

    html += `
      <th class="matrix-header-cell py-2.5 px-1 text-center font-mono border-r border-[#f1f2f6] min-w-[36px]">
        <div class="text-[9px] font-bold uppercase ${dayNameColor}">${d.dayName}</div>
        <div class="text-xs font-extrabold ${headerColor}">${String(d.day).padStart(2, '0')}</div>
      </th>
    `;
  });

  html += `
          <th class="matrix-header-cell py-3.5 px-2 text-center text-slate-700 font-bold min-w-[42px]">W</th>
          <th class="matrix-header-cell py-3.5 px-2 text-center text-slate-700 font-bold min-w-[42px]">WO</th>
          <th class="matrix-header-cell py-3.5 px-2 text-center text-slate-700 font-bold min-w-[42px]">LV</th>
        </tr>
      </thead>
      <tbody class="divide-y divide-[#f1f2f6]">
  `;

  filtered.forEach(emp => {
    const empShifts = roster.assignments[emp.id] || {};
    let workCount = 0;
    let offCount = 0;
    let leaveCount = 0;

    const brandBadges = emp.brand_assignments.map(ba =>
      `<span class="px-2 py-0.5 rounded-md text-[11px] font-mono font-bold bg-[#e6f8ef] text-[#0d9488] border border-[#a7f3d0]">${ba.brand_id}</span>`
    ).join(' ') || '<span class="text-slate-400 text-xs italic">Floater</span>';

    html += `
      <tr class="hover:bg-[#fafafc] transition">
        <td class="sticky-col-1 py-2.5 px-3 border-r border-[#f1f2f6] bg-white">
          <div class="flex items-center space-x-2.5">
            <span class="w-7 h-7 rounded-lg bg-[#ede9fe] text-[#6d28d9] border border-[#ddd6fe] flex items-center justify-center font-bold text-[10px]">
              ${emp.name.split(' ').map(n => n[0]).join('')}
            </span>
            <div class="truncate">
              <div class="font-bold text-slate-900 hover:text-[#5b50ea] cursor-pointer text-xs" onclick="selectEmployeeProfile('${emp.id}')">
                ${emp.name} ${emp.is_pod_lead ? '<span class="text-[9px] px-1.5 py-0.2 rounded bg-[#5b50ea] text-white ml-1 font-bold">LEAD</span>' : ''}
              </div>
              <div class="text-[11px] text-slate-400 font-medium">${emp.pod_id}</div>
            </div>
          </div>
        </td>
        <td class="py-2.5 px-3 border-r border-[#f1f2f6]">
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
        <td class="p-1 text-center border-r border-[#f1f2f6]">
          <div class="shift-cell w-7 h-7 mx-auto rounded-md flex items-center justify-center font-mono font-bold text-[10px] ${cssClass}"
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
        <td class="py-2 px-2 text-center font-bold text-emerald-600 font-mono">${workCount}</td>
        <td class="py-2 px-2 text-center font-bold text-slate-500 font-mono">${offCount}</td>
        <td class="py-2 px-2 text-center font-bold text-rose-500 font-mono">${leaveCount}</td>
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
      ? '<span class="px-2.5 py-0.5 rounded-full text-[10px] font-bold bg-[#e6f8ef] text-[#16a34a] border border-[#bbf7d0]">Healthy (100%)</span>'
      : `<span class="px-2.5 py-0.5 rounded-full text-[10px] font-bold bg-[#fee2e2] text-[#e11d48] border border-[#fecaca]">${criticals} Gaps Active</span>`;

    cardsHtml += `
      <div class="bg-white border border-[#e5e7f0] hover:border-[#5b50ea]/50 rounded-2xl p-5 transition cursor-pointer shadow-sm"
           onclick="showPodDetails('${pod.id}')">
        <div class="flex items-center justify-between mb-3">
          <span class="px-2.5 py-0.5 rounded-md text-xs font-mono font-bold bg-[#ede9fe] text-[#6d28d9] border border-[#ddd6fe]">${pod.id}</span>
          ${healthBadge}
        </div>
        <h4 class="text-sm font-bold text-slate-900">${pod.name}</h4>
        <p class="text-[11px] text-slate-500 mt-1 line-clamp-2">${pod.description}</p>

        <div class="mt-4 pt-3 border-t border-[#f1f2f6] flex items-center justify-between text-xs text-slate-600">
          <div>
            <div class="text-[10px] text-slate-400">Pod Lead</div>
            <div class="font-bold text-[#5b50ea]">${lead ? lead.name : 'Unassigned'}</div>
          </div>
          <div class="text-right">
            <div class="text-[10px] text-slate-400">Team Size</div>
            <div class="font-bold text-slate-800">${podEmps.length} Staff (${podBrands.length} Brands)</div>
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
        <tr class="border-b border-[#e5e7f0] text-slate-500">
          <th class="py-2.5 px-3 font-semibold">Employee</th>
          <th class="py-2.5 px-3 font-semibold">Role</th>
          <th class="py-2.5 px-3 font-semibold">Primary Brands</th>
          <th class="py-2.5 px-3 font-semibold">Certified Processes</th>
          <th class="py-2.5 px-3 font-semibold">Standard Off</th>
          <th class="py-2.5 px-3 font-semibold">November Shifts</th>
        </tr>
      </thead>
      <tbody class="divide-y divide-[#f1f2f6]">
  `;

  podEmps.forEach(e => {
    const shifts = roster.assignments[e.id] || {};
    const workCount = Object.values(shifts).filter(s => s.status === 'WORKING').length;
    const brandsList = e.brand_assignments.map(ba => ba.brand_id).join(', ') || 'Pod Floater';

    html += `
      <tr class="hover:bg-slate-50/70 transition">
        <td class="py-2.5 px-3 font-bold text-slate-900">${e.name}</td>
        <td class="py-2.5 px-3">
          ${e.is_pod_lead ? '<span class="px-2 py-0.5 rounded bg-[#ede9fe] text-[#6d28d9] font-bold text-[10px] border border-[#ddd6fe]">Pod Lead</span>' : '<span class="text-slate-500">Specialist</span>'}
        </td>
        <td class="py-2.5 px-3 font-mono font-bold text-[#0d9488]">${brandsList}</td>
        <td class="py-2.5 px-3 text-slate-600">${e.skills.join(', ')}</td>
        <td class="py-2.5 px-3 text-slate-500">${e.weekly_off_days.join(', ')}</td>
        <td class="py-2.5 px-3 font-bold text-emerald-600 font-mono">${workCount} Shifts</td>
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
      <span class="px-2.5 py-1 rounded-md text-xs font-semibold ${is_single_resource ? 'bg-[#fef3c7] text-[#b45309] border border-[#fde68a]' : 'bg-[#ede9fe] text-[#6d28d9] border border-[#ddd6fe]'}">
        ${is_single_resource ? '⚡ Single-Resource Brand (~80% pattern)' : '👥 Multi-Resource Brand'}
      </span>
      <span class="px-2.5 py-1 rounded-md text-xs font-mono bg-white text-indigo-700 border border-[#e2e4ef] shadow-sm">
        Calendar: ${brand.operating_calendar}
      </span>
      <span class="px-2.5 py-1 rounded-md text-xs bg-white text-slate-700 border border-[#e2e4ef] shadow-sm">
        Pod: ${brand.pod_id}
      </span>
    `;

    // Render 30-day coverage matrix
    const calendarContainer = document.getElementById('brand-coverage-calendar');
    let calHtml = `
      <div class="mb-4 p-3.5 bg-[#f8f9fa] border border-[#e2e4ef] rounded-xl text-xs text-slate-700 flex items-center justify-between">
        <div>
          <span class="font-bold text-slate-900">Assigned Team:</span>
          ${assigned_employees.map(e => `<span class="ml-2 font-bold text-[#5b50ea]">${e.name}</span>`).join(',') || '<span class="text-slate-400 ml-2 italic">None (Floater supported)</span>'}
        </div>
        <div class="text-[11px] text-slate-500">Processes: ${brand.processes.join(', ')}</div>
      </div>
      <div class="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-5 lg:grid-cols-7 gap-2.5">
    `;

    daily_coverage.forEach(day => {
      let bgStyle = 'bg-white border-[#e2e4ef]';
      let statusBadge = '<span class="text-[10px] text-slate-400 font-medium">Off Day</span>';

      if (day.operating) {
        const hasGap = Object.values(day.processes).some(p => p.is_gap);
        const hasUnder = Object.values(day.processes).some(p => p.is_understaffed);

        if (hasGap) {
          bgStyle = 'bg-[#fff5f5] border-[#fecaca]';
          statusBadge = '<span class="text-[10px] font-bold text-rose-600">COVERAGE GAP</span>';
        } else if (hasUnder) {
          bgStyle = 'bg-[#fffdf5] border-[#fde68a]';
          statusBadge = '<span class="text-[10px] font-bold text-amber-600">UNDERSTAFFED</span>';
        } else {
          bgStyle = 'bg-[#f0fdf4] border-[#bbf7d0]';
          statusBadge = '<span class="text-[10px] font-bold text-emerald-600">COVERED</span>';
        }
      }

      calHtml += `
        <div class="border rounded-xl p-2.5 flex flex-col justify-between shadow-xs ${bgStyle}">
          <div>
            <div class="flex items-center justify-between text-xs mb-1">
              <span class="font-mono font-bold text-slate-900">${String(day.day).padStart(2, '0')} ${day.weekday}</span>
              ${statusBadge}
            </div>
      `;

      if (day.operating) {
        calHtml += `<div class="space-y-1 mt-2">`;
        for (const [proc, pinfo] of Object.entries(day.processes)) {
          const color = pinfo.is_gap ? 'text-rose-600 font-bold' : (pinfo.is_understaffed ? 'text-amber-600 font-bold' : 'text-slate-600');
          const staffNames = pinfo.staff.map(s => `${s.name}${s.is_backup ? ' (BK)' : ''}`).join(', ') || 'No staff';
          calHtml += `
            <div class="text-[10px] ${color} truncate" title="${proc}: ${staffNames}">
              <span class="font-semibold">${proc.slice(0, 14)}:</span> ${pinfo.assigned}/${pinfo.required}
            </div>
          `;
        }
        calHtml += `</div>`;
      } else {
        calHtml += `<div class="text-[10px] text-slate-400 mt-2 italic">Non-operational</div>`;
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
        <tr class="border-b border-[#e5e7f0] text-slate-500">
          <th class="py-2.5 px-3 font-semibold">Process</th>
          <th class="py-2.5 px-3 font-semibold">Demanding Brands</th>
          <th class="py-2.5 px-3 font-semibold">Certified Staff Count</th>
          <th class="py-2.5 px-3 font-semibold">Operational Complexity</th>
          <th class="py-2.5 px-3 font-semibold">Sample Team Members</th>
        </tr>
      </thead>
      <tbody class="divide-y divide-[#f1f2f6]">
  `;

  processes.forEach(proc => {
    const demandingBrands = brands.filter(b => b.processes.includes(proc));
    const certifiedEmps = employees.filter(e => e.skills.includes(proc));

    html += `
      <tr class="hover:bg-slate-50/70 transition">
        <td class="py-3 px-3 font-bold text-slate-900">${proc}</td>
        <td class="py-3 px-3 text-slate-600">${demandingBrands.length} Brands</td>
        <td class="py-3 px-3 font-mono font-bold text-[#5b50ea]">${certifiedEmps.length} Specialists</td>
        <td class="py-3 px-3">
          ${proc === 'Customer Support' ? '<span class="px-2 py-0.5 rounded text-[10px] font-bold bg-[#fee2e2] text-[#e11d48] border border-[#fecaca]">365-Day Critical</span>' : '<span class="px-2 py-0.5 rounded text-[10px] font-bold bg-[#f1f5f9] text-[#64748b] border border-[#e2e8f0]">Standard Schedule</span>'}
        </td>
        <td class="py-3 px-3 text-slate-500">${certifiedEmps.slice(0, 3).map(e => e.name).join(', ')}...</td>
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
    <div class="bg-white border border-[#e5e7f0] rounded-2xl p-6 shadow-sm">
      <div class="flex flex-wrap items-center justify-between gap-4 border-b border-[#f1f2f6] pb-5">
        <div class="flex items-center space-x-4">
          <div class="w-14 h-14 rounded-2xl bg-[#5b50ea] flex items-center justify-center font-bold text-xl text-white shadow-md shadow-indigo-500/20">
            ${emp.name.split(' ').map(n => n[0]).join('')}
          </div>
          <div>
            <div class="flex items-center space-x-2">
              <h3 class="text-base font-bold text-slate-900">${emp.name}</h3>
              ${emp.is_pod_lead ? '<span class="px-2 py-0.5 rounded-full text-xs font-bold bg-[#ede9fe] text-[#6d28d9] border border-[#ddd6fe]">Pod Lead</span>' : ''}
            </div>
            <p class="text-xs text-slate-500">${emp.email} • ID: ${emp.id}</p>
          </div>
        </div>

        <div class="flex items-center space-x-6 text-xs">
          <div class="text-center">
            <div class="text-slate-400 font-medium">Scheduled Shifts</div>
            <div class="text-base font-extrabold text-emerald-600 font-mono">${workDays}</div>
          </div>
          <div class="text-center">
            <div class="text-slate-400 font-medium">Weekly Offs</div>
            <div class="text-base font-extrabold text-slate-700 font-mono">${offDays}</div>
          </div>
          <div class="text-center">
            <div class="text-slate-400 font-medium">Approved Leaves</div>
            <div class="text-base font-extrabold text-rose-600 font-mono">${leaveDays}</div>
          </div>
        </div>
      </div>

      <div class="grid grid-cols-1 md:grid-cols-3 gap-4 mt-5 text-xs">
        <div class="bg-[#f8f9fa] p-3.5 rounded-xl border border-[#e2e4ef]">
          <span class="text-slate-400 font-medium block mb-1">Operational Pod</span>
          <span class="font-bold text-slate-900">${emp.pod_id}</span>
        </div>
        <div class="bg-[#f8f9fa] p-3.5 rounded-xl border border-[#e2e4ef]">
          <span class="text-slate-400 font-medium block mb-1">Certified Skill Sets</span>
          <span class="font-bold text-[#5b50ea]">${emp.skills.join(', ')}</span>
        </div>
        <div class="bg-[#f8f9fa] p-3.5 rounded-xl border border-[#e2e4ef]">
          <span class="text-slate-400 font-medium block mb-1">Assigned Brands</span>
          <span class="font-bold text-indigo-700">${emp.brand_assignments.map(ba => `${ba.brand_id} (${ba.processes.join('+')})`).join(', ') || 'Pod Backup Floater'}</span>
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
      <div class="bg-white border border-[#e5e7f0] rounded-2xl p-12 text-center shadow-sm">
        <div class="w-12 h-12 rounded-full bg-[#e6f8ef] text-[#16a34a] mx-auto flex items-center justify-center font-bold text-xl mb-3 border border-[#bbf7d0]">✓</div>
        <h3 class="text-base font-bold text-slate-900">All Operational Constraints Satisfied!</h3>
        <p class="text-xs text-slate-500 mt-1">Zero coverage gaps or policy violations detected for ${AppState.currentMonth}.</p>
      </div>
    `;
    return;
  }

  let html = '';
  conflicts.forEach(c => {
    const isCritical = c.severity === 'CRITICAL';
    const borderCol = isCritical ? 'border-[#fca5a5] bg-[#fff5f5]' : 'border-[#fde68a] bg-[#fffdf5]';
    const tagBadge = isCritical
      ? '<span class="px-2 py-0.5 rounded text-[10px] font-bold bg-[#fee2e2] text-[#e11d48] border border-[#fecaca]">CRITICAL GAP</span>'
      : '<span class="px-2 py-0.5 rounded text-[10px] font-bold bg-[#fef3c7] text-[#d97706] border border-[#fde68a]">WARNING</span>';

    // Backup recommendations list
    let backupOptions = '';
    if (c.backup_recommendations && c.backup_recommendations.length > 0) {
      backupOptions = `
        <div class="mt-3 pt-3 border-t border-[#f1f2f6]">
          <div class="text-[11px] font-bold text-slate-800 mb-2">Smart Backup Recommendations (Ranked by Match Score):</div>
          <div class="space-y-1.5">
      `;
      c.backup_recommendations.forEach(cand => {
        backupOptions += `
          <div class="flex items-center justify-between bg-white hover:bg-slate-50 px-3 py-2 rounded-xl border border-[#e2e4ef] text-xs shadow-xs">
            <div>
              <span class="font-bold text-[#5b50ea]">${cand.employee_name}</span>
              <span class="text-slate-500 ml-2 font-mono text-[10px]">${cand.pod_id} • Status: ${cand.current_status}</span>
              <div class="text-[10px] text-slate-400 mt-0.5">${cand.match_reasons}</div>
            </div>
            <button class="px-3 py-1 rounded-lg bg-[#5b50ea] hover:bg-[#4e43e0] text-[10px] font-bold text-white transition shadow-sm"
                    onclick="assignConflictBackup('${c.id}', '${cand.employee_id}')">
              Assign Backup
            </button>
          </div>
        `;
      });
      backupOptions += `</div></div>`;
    }

    html += `
      <div class="border rounded-2xl p-4 transition shadow-xs ${borderCol}">
        <div class="flex items-center justify-between">
          <div class="flex items-center space-x-2">
            ${tagBadge}
            <span class="font-mono text-xs text-slate-500">${c.date}</span>
            <span class="font-bold text-xs text-slate-900">${c.message}</span>
          </div>
          <span class="text-[11px] font-mono text-slate-400 font-semibold">${c.id}</span>
        </div>

        <p class="text-xs text-slate-700 mt-2">${c.explanation}</p>
        <div class="text-[11px] text-slate-500 mt-1 italic">Action: ${c.suggested_action}</div>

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
    <div class="p-3 bg-[#f8f9fa] rounded-xl border border-[#e2e4ef] text-xs flex items-center justify-between">
      <div>
        <div class="font-bold text-slate-900">${b.name} <span class="font-mono text-[10px] text-slate-400">(${b.id})</span></div>
        <div class="text-[10px] text-[#5b50ea] font-mono font-semibold mt-0.5">${b.operating_calendar} • ${b.pod_id}</div>
      </div>
      <div class="text-right text-[10px] text-slate-500 font-medium">
        ${b.processes.join(', ')}
      </div>
    </div>
  `).join('');

  // Pods List
  document.getElementById('master-pods-list').innerHTML = pods.map(p => `
    <div class="p-3 bg-[#f8f9fa] rounded-xl border border-[#e2e4ef] text-xs flex items-center justify-between">
      <div>
        <div class="font-bold text-slate-900">${p.name}</div>
        <div class="text-[10px] text-indigo-600 font-mono font-semibold">Lead ID: ${p.lead_id || 'None'}</div>
      </div>
      <span class="px-2 py-0.5 rounded-md bg-white text-[10px] font-mono font-bold text-slate-700 border border-[#e2e4ef]">${p.id}</span>
    </div>
  `).join('');

  // Holidays
  document.getElementById('master-holidays-list').innerHTML = holidays.map(h => `
    <div class="p-3 bg-[#f8f9fa] rounded-xl border border-[#e2e4ef] text-xs flex items-center justify-between">
      <div>
        <div class="font-bold text-sky-700">${h.name}</div>
        <div class="text-[10px] text-slate-500 font-mono">${h.date}</div>
      </div>
      <span class="text-[10px] text-slate-400 font-medium">All Pods</span>
    </div>
  `).join('');

  // Planned Leaves
  document.getElementById('master-leaves-list').innerHTML = leaves.map(l => `
    <div class="p-3 bg-[#f8f9fa] rounded-xl border border-[#e2e4ef] text-xs flex items-center justify-between">
      <div>
        <div class="font-bold text-rose-600">${l.employee_id} • ${l.leave_type}</div>
        <div class="text-[10px] text-slate-500">${l.reason}</div>
      </div>
      <div class="text-right font-mono text-[10px] text-slate-600 font-semibold">
        ${l.start_date} → ${l.end_date}
      </div>
    </div>
  `).join('');
}
