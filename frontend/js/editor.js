/**
 * Interactive Schedule Cell Editor
 */

let currentEditCell = null;

function openCellEditor(cellElement) {
  currentEditCell = {
    employeeId: cellElement.getAttribute('data-emp-id'),
    employeeName: cellElement.getAttribute('data-emp-name'),
    date: cellElement.getAttribute('data-date'),
    status: cellElement.getAttribute('data-status'),
    notes: cellElement.getAttribute('data-notes') || ''
  };

  const modal = document.getElementById('cell-modal');
  document.getElementById('modal-emp-name').innerText = currentEditCell.employeeName;
  document.getElementById('modal-date').innerText = `Date: ${currentEditCell.date}`;
  document.getElementById('modal-status-select').value = currentEditCell.status;
  document.getElementById('modal-note').value = currentEditCell.notes;

  modal.classList.remove('hidden');
}

function closeCellEditor() {
  const modal = document.getElementById('cell-modal');
  modal.classList.add('hidden');
  currentEditCell = null;
}

document.addEventListener('DOMContentLoaded', () => {
  const modalClose = document.getElementById('modal-close');
  const modalCancel = document.getElementById('modal-cancel-btn');
  const modalSave = document.getElementById('modal-save-btn');

  if (modalClose) modalClose.addEventListener('click', closeCellEditor);
  if (modalCancel) modalCancel.addEventListener('click', closeCellEditor);

  if (modalSave) {
    modalSave.addEventListener('click', async () => {
      if (!currentEditCell) return;

      const newStatus = document.getElementById('modal-status-select').value;
      const note = document.getElementById('modal-note').value;

      try {
        modalSave.disabled = true;
        modalSave.innerText = 'Validating...';

        const res = await fetch('/api/roster/shift/update', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            employee_id: currentEditCell.employeeId,
            date: currentEditCell.date,
            status: newStatus,
            notes: note
          })
        });

        if (!res.ok) throw new Error('Shift update failed');
        const data = await res.json();

        showToast(`Updated ${currentEditCell.employeeName}'s shift on ${currentEditCell.date}`, 'success');
        closeCellEditor();
        await loadBootstrap(AppState.currentMonth);
      } catch (err) {
        showToast('Error updating shift: ' + err.message, 'error');
      } finally {
        modalSave.disabled = false;
        modalSave.innerText = 'Save & Re-Validate';
      }
    });
  }
});
