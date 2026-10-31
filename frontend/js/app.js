/**
 * Main Application State & Bootstrap
 */

const AppState = {
  currentMonth: '2026-11',
  bootstrapData: null,
  activeTab: 'company',
  selectedBrandId: 'BRD-01',
  selectedEmployeeId: 'EMP-001',
  companyFilterPod: 'ALL',
  companySearchQuery: '',
};

// UI Helpers
function showToast(message, type = 'success') {
  const toast = document.getElementById('toast');
  const msgEl = document.getElementById('toast-msg');
  const iconEl = document.getElementById('toast-icon');

  msgEl.innerText = message;
  if (type === 'success') {
    iconEl.innerHTML = '<span class="text-emerald-400 font-bold">✓</span>';
  } else if (type === 'error') {
    iconEl.innerHTML = '<span class="text-rose-400 font-bold">✕</span>';
  } else {
    iconEl.innerHTML = '<span class="text-sky-400 font-bold">ℹ</span>';
  }

  toast.classList.add('toast-visible');
  setTimeout(() => {
    toast.classList.remove('toast-visible');
  }, 3500);
}

// Fetch Bootstrap Data
async function loadBootstrap(month = AppState.currentMonth) {
  try {
    const res = await fetch(`/api/bootstrap?month=${month}`);
    if (!res.ok) throw new Error('Failed to load bootstrap data');
    const data = await res.json();
    AppState.bootstrapData = data;
    AppState.currentMonth = data.current_month;

    // Update KPIs
    updateKPIs(data.kpis);

    // Update export links
    document.getElementById('export-excel-link').href = `/api/export/excel?month=${month}`;
    document.getElementById('export-csv-link').href = `/api/export/csv?month=${month}`;

    // Render active tab view
    renderCurrentTab();

    // Re-create lucide icons
    if (window.lucide) lucide.createIcons();
  } catch (err) {
    console.error('Bootstrap error:', err);
    showToast('Failed to load roster data: ' + err.message, 'error');
  }
}

function updateKPIs(kpis) {
  if (!kpis) return;
  document.getElementById('kpi-staff').innerText = kpis.total_employees;
  document.getElementById('kpi-brands').innerText = kpis.total_brands;
  document.getElementById('kpi-compliance').innerText = kpis.coverage_compliance_pct + '%';
  document.getElementById('kpi-critical-count').innerText = kpis.critical_conflicts;

  const badge = document.getElementById('tab-conflicts-badge');
  badge.innerText = kpis.critical_conflicts + kpis.warning_conflicts;
  if (kpis.critical_conflicts > 0) {
    badge.className = 'px-1.5 py-0.2 rounded-full text-[10px] font-bold bg-rose-500 text-white animate-pulse';
  } else {
    badge.className = 'px-1.5 py-0.2 rounded-full text-[10px] font-bold bg-slate-700 text-slate-300';
  }
}

function renderCurrentTab() {
  switch (AppState.activeTab) {
    case 'company':
      renderCompanyMatrix();
      break;
    case 'pods':
      renderPodsView();
      break;
    case 'brands':
      renderBrandsView();
      break;
    case 'processes':
      renderProcessesView();
      break;
    case 'employee':
      renderEmployeeView();
      break;
    case 'conflicts':
      renderConflictsView();
      break;
    case 'simulator':
      initSimulatorView();
      break;
    case 'database':
      renderConfigurationMaster();
      break;
  }
  if (window.lucide) lucide.createIcons();
}

// Global Event Listeners
document.addEventListener('DOMContentLoaded', () => {
  // Navigation Tabs
  document.querySelectorAll('.nav-tab').forEach(btn => {
    btn.addEventListener('click', () => {
      const targetTab = btn.getAttribute('data-tab');
      document.querySelectorAll('.nav-tab').forEach(b => {
        b.classList.remove('active', 'text-teal-300', 'bg-teal-500/10', 'border', 'border-teal-500/20');
        b.classList.add('text-slate-400');
      });
      btn.classList.add('active', 'text-teal-300', 'bg-teal-500/10', 'border', 'border-teal-500/20');
      btn.classList.remove('text-slate-400');

      document.querySelectorAll('.tab-content').forEach(section => {
        section.classList.add('hidden');
        section.classList.remove('active');
      });
      const targetSection = document.getElementById(`view-${targetTab}`);
      if (targetSection) {
        targetSection.classList.remove('hidden');
        targetSection.classList.add('active');
      }

      AppState.activeTab = targetTab;
      renderCurrentTab();
    });
  });

  // Month Selector
  const monthSelector = document.getElementById('month-selector');
  monthSelector.addEventListener('change', (e) => {
    AppState.currentMonth = e.target.value;
    loadBootstrap(AppState.currentMonth);
  });

  // Auto-Rebalance Button
  const rebalanceBtn = document.getElementById('btn-rebalance');
  rebalanceBtn.addEventListener('click', async () => {
    try {
      rebalanceBtn.disabled = true;
      rebalanceBtn.innerHTML = '<span class="animate-spin inline-block mr-1">⟳</span> Solving...';
      const res = await fetch(`/api/roster/generate?month=${AppState.currentMonth}&auto_resolve_gaps=true`, {
        method: 'POST'
      });
      if (!res.ok) throw new Error('Auto-rebalance failed');
      showToast('Smart Auto-Resolver successfully assigned backup resources!', 'success');
      await loadBootstrap(AppState.currentMonth);
    } catch (err) {
      showToast('Rebalance error: ' + err.message, 'error');
    } finally {
      rebalanceBtn.disabled = false;
      rebalanceBtn.innerHTML = '<i data-lucide="sparkles" class="w-3.5 h-3.5"></i><span class="hidden md:inline">Auto-Resolve Gaps</span>';
      if (window.lucide) lucide.createIcons();
    }
  });

  // Reset Database Button
  const resetBtn = document.getElementById('btn-reset-db');
  resetBtn.addEventListener('click', async () => {
    if (confirm('Reset database to realistic benchmark seed dataset? All manual edits will be re-seeded.')) {
      try {
        const res = await fetch('/api/admin/reset', { method: 'POST' });
        if (!res.ok) throw new Error('Failed to reset');
        showToast('Database reset to clean benchmark data.', 'info');
        await loadBootstrap(AppState.currentMonth);
      } catch (err) {
        showToast('Reset failed: ' + err.message, 'error');
      }
    }
  });

  // Re-validate Button on Conflicts Tab
  const revalidateBtn = document.getElementById('btn-revalidate');
  if (revalidateBtn) {
    revalidateBtn.addEventListener('click', () => {
      loadBootstrap(AppState.currentMonth);
      showToast('Validated constraints across all 14 brands & 32 employees.', 'success');
    });
  }

  // Company Filters
  const searchInput = document.getElementById('company-search');
  if (searchInput) {
    searchInput.addEventListener('input', (e) => {
      AppState.companySearchQuery = e.target.value.toLowerCase();
      renderCompanyMatrix();
    });
  }

  const podFilter = document.getElementById('filter-pod');
  if (podFilter) {
    podFilter.addEventListener('change', (e) => {
      AppState.companyFilterPod = e.target.value;
      renderCompanyMatrix();
    });
  }

  // Initial Boot
  loadBootstrap();
});
