function setDefaultDate() {
    const today = new Date().toISOString().split('T')[0];
    document.getElementById('batch-date').value = today;

    const urlParams = new URLSearchParams(window.location.search);
    const filterDate = urlParams.get('date');
    if (filterDate) {
        document.getElementById('filter-date').value = filterDate;
    } else {
        document.getElementById('filter-date').value = today;
    }
}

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
        const row = btn.closest('tr');
        row.querySelectorAll('input').forEach(i => i.value = "");
        row.querySelectorAll('select').forEach(s => s.selectedIndex = 0);
    }
}

function checkAndAddNextRow(e) {
    const row = e.target.closest('tr');
    const body = document.getElementById('entryBody');

    const inputs = row.querySelectorAll('input, select');
    const hasData = Array.from(inputs).some(i => i.value !== "");

    if (row === body.lastElementChild && hasData) {
        addNewRow();
    }
}

async function saveBatch() {
    const date = document.getElementById('batch-date').value;
    if (!date) {
        showModal('Error', 'Please select a sale date first.', () => { });
        return;
    }

    const rows = document.querySelectorAll('.entry-row');
    const sales = [];

    rows.forEach(row => {
        const categoryId = row.querySelector('.category-select').value;
        const customerName = row.querySelector('.customer-input').value;
        const price = row.querySelector('.price-input').value;
        const bags = row.querySelector('.bags-input').value;
        const kgs = row.querySelector('.kgs-input').value;

        if (categoryId) {
            sales.push({
                category_id: categoryId,
                customer_name: customerName,
                price: price || 0,
                bags: bags || 0,
                kgs: kgs || 0
            });
        }
    });

    if (sales.length === 0) {
        showModal('Error', 'No valid entries to save. Please select at least a Category.', () => { });
        return;
    }

    try {
        const response = await fetch('/sale/batch', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ date, sales })
        });

        const result = await response.json();
        if (response.ok) {
            showModal('Success', result.message, () => {
                window.location.reload();
            });
        } else {
            showModal('Error', result.error || 'Failed to save sales', () => { });
        }
    } catch (error) {
        console.error('Error saving sales:', error);
        showModal('Error', 'An unexpected error occurred.', () => { });
    }
}

function filterSales() {
    const date = document.getElementById('filter-date').value;
    window.location.href = `/sale/?date=${date}`;
}

function confirmDelete(e, form) {
    e.preventDefault();
    showModal('Confirm Delete', 'Are you sure you want to delete this sale? The category balance will be reversed.', () => {
        form.submit();
    });
    return false;
}

window.onload = function () {
    setDefaultDate();
    addNewRow();
};
