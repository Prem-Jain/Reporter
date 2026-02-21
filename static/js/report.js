// --- Excel-like Grid Entry Logic ---

function addNewRow() {
    const template = document.getElementById('rowTemplate');
    const body = document.getElementById('entryBody');
    const clone = template.content.cloneNode(true);

    // Add event listeners to detect when user starts typing in the last row
    clone.querySelectorAll('input, select').forEach(input => {
        input.addEventListener('input', checkAndAddNextRow);
    });

    body.appendChild(clone);
}

function removeRow(btn) {
    const body = document.getElementById('entryBody');
    if (body.rows.length > 1) {
        btn.closest('tr').remove();
    } else {
        // Just clear the first row if it's the only one
        const row = btn.closest('tr');
        row.querySelectorAll('input').forEach(i => i.value = "");
        row.querySelectorAll('select').forEach(s => s.selectedIndex = 0);
    }
}

function checkAndAddNextRow(e) {
    const row = e.target.closest('tr');
    const body = document.getElementById('entryBody');

    // Auto-add when user interacts with the last row
    if (row === body.lastElementChild) {
        if (e.target.value !== "") {
            addNewRow();
        }
    }
}

async function saveBatch() {
    const date = document.getElementById('batch-date').value;
    if (!date) {
        showModal('Error', 'Please select an entry date first.', () => { });
        return;
    }

    const rows = document.querySelectorAll('.entry-row');
    const reports = [];

    rows.forEach(row => {
        const agentId = row.querySelector('.agent-select').value;
        const categoryId = row.querySelector('.category-select').value;
        const price = row.querySelector('.price-input').value;
        const bags = row.querySelector('.bags-input').value;
        const kgs = row.querySelector('.kgs-input').value;

        // Only include rows where at least Agent and Category are selected
        if (agentId && categoryId) {
            reports.push({
                agent_id: agentId,
                category_id: categoryId,
                price: price || 0,
                bags: bags || 0,
                kgs: kgs || 0
            });
        }
    });

    if (reports.length === 0) {
        showModal('Error', 'No valid entries to save. Please select at least an Agent and Category for one row.', () => { });
        return;
    }

    try {
        const response = await fetch('/report/batch', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ date, reports })
        });

        const result = await response.json();
        if (response.ok) {
            showModal('Success', result.message, () => {
                window.location.reload();
            });
        } else {
            showModal('Error', result.error || 'Failed to save reports.', () => { });
        }
    } catch (error) {
        console.error("Error saving batch:", error);
        showModal('Error', 'A network error occurred.', () => { });
    }
}

// --- Existing View/Filter Logic ---

function toggleActions(row) {
    let actionRow = row.nextElementSibling;
    document.querySelectorAll(".action-row").forEach(ar => {
        if (ar !== actionRow) ar.style.display = "none";
    });
    actionRow.style.display = (actionRow.style.display === "none" || actionRow.style.display === "") ? "table-row" : "none";
}

function filterReports() {
    let selectedDate = document.getElementById("report-date").value;
    if (selectedDate) {
        window.location.href = `?date=${selectedDate}`;
    }
}

function setDefaultDate() {
    let today = new Date().toISOString().split('T')[0];
    let batchDate = document.getElementById("batch-date");
    if (batchDate && !batchDate.value) {
        batchDate.value = today;
    }
}

window.onload = function () {
    let urlParams = new URLSearchParams(window.location.search);
    let selectedDate = urlParams.get('date');
    let today = new Date().toISOString().split('T')[0];
    let dateInput = document.getElementById("report-date");

    if (dateInput) {
        if (selectedDate) {
            dateInput.value = selectedDate;
        } else {
            dateInput.value = today;
            window.location.href = `?date=${today}`;
        }
    }

    setDefaultDate();
    // Initialize with 1 empty row
    addNewRow();
};
