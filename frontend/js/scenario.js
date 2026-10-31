/**
 * Change Simulator (Section 3.F Dynamic Change & What-If Analysis)
 */

function initSimulatorView() {
  if (!AppState.bootstrapData) return;
  const { employees } = AppState.bootstrapData;

  const empSelect = document.getElementById('sim-emp');
  if (empSelect) {
    empSelect.innerHTML = employees.map(e => {
      const brandStr = e.brand_assignments.map(ba => ba.brand_id).join(',') || 'Floater';
      return `<option value="${e.id}">
        ${e.name} (${e.id}) - Brands: [${brandStr}] - ${e.pod_id}
      </option>`;
    }).join('');
  }
}

document.addEventListener('DOMContentLoaded', () => {
  const simForm = document.getElementById('sim-form');
  if (!simForm) return;

  simForm.addEventListener('submit', async (e) => {
    e.preventDefault();

    const empId = document.getElementById('sim-emp').value;
    const startDate = document.getElementById('sim-start').value;
    const endDate = document.getElementById('sim-end').value;
    const reason = document.getElementById('sim-reason').value;

    const resultsContainer = document.getElementById('sim-results');
    resultsContainer.classList.remove('hidden');
    resultsContainer.innerHTML = '<div class="p-6 text-center text-slate-400">Evaluating constraint impacts across all 14 brands...</div>';

    try {
      const res = await fetch('/api/roster/simulate-leave', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          employee_id: empId,
          start_date: startDate,
          end_date: endDate,
          leave_type: 'PLANNED_LEAVE',
          reason: reason
        })
      });

      if (!res.ok) throw new Error('Simulation failed');
      const data = await res.json();

      // Render Impact Analysis
      renderSimulationResults(data);

      showToast(`Simulation complete! Evaluated impact of ${data.employee_name}'s absence.`, 'info');
      await loadBootstrap(AppState.currentMonth);
    } catch (err) {
      resultsContainer.innerHTML = `<div class="p-4 text-rose-400">Simulation error: ${err.message}</div>`;
      showToast(err.message, 'error');
    }
  });
});

function renderSimulationResults(data) {
  const container = document.getElementById('sim-results');
  const { employee_name, affected_dates, newly_impacted_conflicts } = data;

  let conflictsHtml = '';
  if (newly_impacted_conflicts.length === 0) {
    conflictsHtml = `
      <div class="p-4 bg-[#e6f8ef] border border-[#bbf7d0] rounded-xl text-[#16a34a] text-xs font-medium">
        ✓ No operational coverage gaps created! The employee's assigned brands had redundant multi-resource staffing or were non-operational on these dates.
      </div>
    `;
  } else {
    newly_impacted_conflicts.forEach(c => {
      let recsHtml = '';
      if (c.backup_recommendations && c.backup_recommendations.length > 0) {
        recsHtml = `
          <div class="mt-2 space-y-1.5">
            <div class="text-[10px] text-slate-500 font-bold">Recommended Backups:</div>
            ${c.backup_recommendations.slice(0, 3).map(b => `
              <div class="flex items-center justify-between bg-white px-3 py-1.5 rounded-lg border border-[#e2e4ef] text-[11px] shadow-xs">
                <span class="text-[#5b50ea] font-bold">${b.employee_name} (${b.pod_id})</span>
                <button class="px-2.5 py-1 rounded-md bg-[#5b50ea] hover:bg-[#4e43e0] text-[10px] font-bold text-white shadow-xs"
                        onclick="assignConflictBackup('${c.id}', '${b.employee_id}')">
                  1-Click Assign
                </button>
              </div>
            `).join('')}
          </div>
        `;
      }

      conflictsHtml += `
        <div class="p-3.5 bg-[#fff5f5] border border-[#fecaca] rounded-xl text-xs space-y-1">
          <div class="flex items-center justify-between">
            <span class="font-bold text-rose-600">${c.brand_name} [${c.process}]</span>
            <span class="font-mono text-[10px] text-slate-500">${c.date}</span>
          </div>
          <p class="text-slate-700 text-[11px]">${c.explanation}</p>
          ${recsHtml}
        </div>
      `;
    });
  }

  container.innerHTML = `
    <div class="border-b border-[#f1f2f6] pb-3">
      <div class="flex items-center space-x-2">
        <span class="w-3 h-3 rounded-full bg-amber-500"></span>
        <h3 class="text-sm font-bold text-slate-900">Impact Assessment: ${employee_name}</h3>
      </div>
      <p class="text-xs text-slate-500 mt-1">
        Absence applied across dates: <span class="font-mono font-bold text-slate-800">${affected_dates.join(', ')}</span>.
        Detected <span class="font-bold text-rose-600 font-mono">${newly_impacted_conflicts.length} newly triggered operational coverage gaps</span>.
      </p>
    </div>

    <div class="space-y-2 mt-4">
      <div class="text-xs font-semibold text-slate-700">Detailed Brand Impact & Actionable Resolutions:</div>
      ${conflictsHtml}
    </div>
  `;
}
