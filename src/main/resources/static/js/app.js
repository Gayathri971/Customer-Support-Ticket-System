/**
 * Enterprise Support Ticket System - Frontend Logic
 * Driven by standard JavaScript Fetch API to interact with Spring Boot REST endpoints.
 */

// Global State
let currentAgents = [];
let currentCustomers = [];

// DOM Elements
const elements = {
    // Stats
    valTotal: document.getElementById('val-stat-total'),
    valOpen: document.getElementById('val-stat-open'),
    valAssigned: document.getElementById('val-stat-assigned'),
    valProgress: document.getElementById('val-stat-progress'),
    valResolved: document.getElementById('val-stat-resolved'),
    valClosed: document.getElementById('val-stat-closed'),
    
    // Progress Bars
    barOpenFill: document.getElementById('bar-fill-open'),
    barOpenVal: document.getElementById('bar-val-open'),
    barAssignedFill: document.getElementById('bar-fill-assigned'),
    barAssignedVal: document.getElementById('bar-val-assigned'),
    barProgressFill: document.getElementById('bar-fill-progress'),
    barProgressVal: document.getElementById('bar-val-progress'),
    barResolvedFill: document.getElementById('bar-fill-resolved'),
    barResolvedVal: document.getElementById('bar-val-resolved'),
    barClosedFill: document.getElementById('bar-fill-closed'),
    barClosedVal: document.getElementById('bar-val-closed'),

    // Breakdown Panel
    breakdownContainer: document.getElementById('breakdown-container'),

    // Navigation Tabs
    navDashboard: document.getElementById('nav-dashboard'),
    navTickets: document.getElementById('nav-tickets'),
    viewDashboard: document.getElementById('view-dashboard'),
    viewTickets: document.getElementById('view-tickets'),

    // Filters
    searchInput: document.getElementById('search-input'),
    filterStatus: document.getElementById('filter-status'),
    filterPriority: document.getElementById('filter-priority'),
    filterAgent: document.getElementById('filter-agent'),
    btnResetFilters: document.getElementById('btn-reset-filters'),
    
    // Table
    tableBody: document.getElementById('tickets-table-body'),
    
    // Create Ticket Modal
    modalCreate: document.getElementById('modal-create-ticket'),
    btnOpenCreate: document.getElementById('btn-open-create-modal'),
    btnCloseCreate: document.getElementById('btn-close-create-modal'),
    btnCancelCreate: document.getElementById('btn-cancel-create-modal'),
    formCreate: document.getElementById('form-create-ticket'),
    selectCustomer: document.getElementById('create-customer'),
    
    // Assign Agent Modal
    modalAssign: document.getElementById('modal-assign-agent'),
    btnCloseAssign: document.getElementById('btn-close-assign-modal'),
    btnCancelAssign: document.getElementById('btn-cancel-assign-modal'),
    formAssign: document.getElementById('form-assign-agent'),
    selectAgent: document.getElementById('assign-agent'),
    assignTicketId: document.getElementById('assign-ticket-id'),

    // View Details Modal
    modalView: document.getElementById('modal-view-ticket'),
    btnCloseView: document.getElementById('btn-close-view-modal'),
    btnCloseViewDetail: document.getElementById('btn-close-view-detail'),
    viewTitle: document.getElementById('view-ticket-title'),
    viewStatus: document.getElementById('view-ticket-status'),
    viewPriority: document.getElementById('view-ticket-priority'),
    viewCustomer: document.getElementById('view-ticket-customer'),
    viewAgent: document.getElementById('view-ticket-agent'),
    viewCreated: document.getElementById('view-ticket-created'),
    viewDesc: document.getElementById('view-ticket-description'),
    
    // Toasts
    toastContainer: document.getElementById('toast-container')
};

// ==========================================================================
// Initialization & Loading Operations
// ==========================================================================

document.addEventListener('DOMContentLoaded', () => {
    // 1. Initial Load of Metadata (Agents & Customers)
    loadMetadata();

    // 2. Initial Fetch of Stats & Tickets
    refreshDashboard();

    // 3. Attach Event Listeners
    setupEventListeners();
});

/**
 * Fetch lookup metadata (agents and customers) from the backend to populate forms dynamically.
 */
async function loadMetadata() {
    try {
        // Fetch Agents
        const agentsResponse = await fetch('/api/agents');
        if (agentsResponse.ok) {
            currentAgents = await agentsResponse.ok ? await agentsResponse.json() : [];
            populateAgentDropdowns(currentAgents);
        }

        // Fetch Customers
        const customersResponse = await fetch('/api/customers');
        if (customersResponse.ok) {
            currentCustomers = await customersResponse.ok ? await customersResponse.json() : [];
            populateCustomerDropdown(currentCustomers);
        }
    } catch (error) {
        console.error("Failed to load metadata dropdowns:", error);
        showToast("Error establishing connection to backend data dictionary.", "error");
    }
}

function populateAgentDropdowns(agents) {
    // Populate filter dropdown
    elements.filterAgent.innerHTML = '<option value="">All Agents</option>';
    agents.forEach(agent => {
        elements.filterAgent.innerHTML += `<option value="${agent.id}">${agent.name}</option>`;
    });

    // Populate assignment modal dropdown
    elements.selectAgent.innerHTML = '<option value="" disabled selected>Choose an agent...</option>';
    agents.forEach(agent => {
        elements.selectAgent.innerHTML += `<option value="${agent.id}">${agent.name} (${agent.email})</option>`;
    });
}

function populateCustomerDropdown(customers) {
    elements.selectCustomer.innerHTML = '<option value="" disabled selected>Select requesting customer...</option>';
    customers.forEach(customer => {
        elements.selectCustomer.innerHTML += `<option value="${customer.id}">${customer.name} (${customer.email})</option>`;
    });
}

/**
 * Refresh stats counters, load status details, and query current filters to populate table rows.
 */
function refreshDashboard() {
    fetchStats();
    fetchAndRenderBreakdown();
    fetchAndRenderTickets();
}

/**
 * Query the dashboard counts endpoint and update UI metrics.
 */
async function fetchStats() {
    try {
        const response = await fetch('/api/tickets/dashboard');
        if (response.ok) {
            const stats = await response.json();
            elements.valTotal.innerText = stats.total;
            elements.valOpen.innerText = stats.open;
            elements.valAssigned.innerText = stats.assigned;
            elements.valProgress.innerText = stats.inProgress;
            elements.valResolved.innerText = stats.resolved;
            elements.valClosed.innerText = stats.closed;

            // Calculate Percentages
            const total = stats.total;
            const openPct = total > 0 ? (stats.open / total) * 100 : 0;
            const assignedPct = total > 0 ? (stats.assigned / total) * 100 : 0;
            const progressPct = total > 0 ? (stats.inProgress / total) * 100 : 0;
            const resolvedPct = total > 0 ? (stats.resolved / total) * 100 : 0;
            const closedPct = total > 0 ? (stats.closed / total) * 100 : 0;

            // Set progress bar widths and text values
            elements.barOpenFill.style.width = `${openPct}%`;
            elements.barOpenVal.innerText = `${stats.open} (${openPct.toFixed(1)}%)`;

            elements.barAssignedFill.style.width = `${assignedPct}%`;
            elements.barAssignedVal.innerText = `${stats.assigned} (${assignedPct.toFixed(1)}%)`;

            elements.barProgressFill.style.width = `${progressPct}%`;
            elements.barProgressVal.innerText = `${stats.inProgress} (${progressPct.toFixed(1)}%)`;

            elements.barResolvedFill.style.width = `${resolvedPct}%`;
            elements.barResolvedVal.innerText = `${stats.resolved} (${resolvedPct.toFixed(1)}%)`;

            elements.barClosedFill.style.width = `${closedPct}%`;
            elements.barClosedVal.innerText = `${stats.closed} (${closedPct.toFixed(1)}%)`;
        }
    } catch (error) {
        console.error("Failed to load dashboard metrics stats:", error);
    }
}

/**
 * Fetch all tickets and group them dynamically in vertical lists for the status breakdown view.
 */
async function fetchAndRenderBreakdown() {
    try {
        const response = await fetch('/api/tickets/search');
        if (response.ok) {
            const tickets = await response.json();

            // Group tickets by status
            const groups = {
                OPEN: [],
                ASSIGNED: [],
                IN_PROGRESS: [],
                RESOLVED: [],
                CLOSED: []
            };

            tickets.forEach(ticket => {
                if (groups[ticket.status]) {
                    groups[ticket.status].push(ticket);
                }
            });

            // Build status columns HTML
            let html = '<div class="breakdown-grid">';
            const statuses = ['OPEN', 'ASSIGNED', 'IN_PROGRESS', 'RESOLVED', 'CLOSED'];
            
            statuses.forEach(status => {
                const list = groups[status];
                const badgeClass = `status-badge-${status.toLowerCase()}`;
                const label = status.replace('_', ' ');

                html += `
                    <div class="breakdown-col">
                        <div class="breakdown-col-header">
                            <span class="status-badge ${badgeClass}">${label}</span>
                            <span class="breakdown-col-count">${list.length}</span>
                        </div>
                        <div class="breakdown-list">
                `;

                if (list.length === 0) {
                    html += `<div class="breakdown-empty">No tickets</div>`;
                } else {
                    list.forEach(ticket => {
                        const priorityClass = `priority-${ticket.priority.toLowerCase()}`;
                        const customerName = ticket.customer ? ticket.customer.name : 'Unknown';
                        
                        html += `
                            <div class="breakdown-item" onclick="viewTicketDetails(${ticket.id})">
                                <div class="breakdown-item-title">${escapeHtml(ticket.title)}</div>
                                <div class="breakdown-item-meta">
                                    <span class="priority-badge ${priorityClass}" style="padding: 2px 6px; font-size: 0.65rem;">${ticket.priority}</span>
                                    <span>${escapeHtml(customerName)}</span>
                                </div>
                            </div>
                        `;
                    });
                }

                html += `
                        </div>
                    </div>
                `;
            });

            html += '</div>';
            elements.breakdownContainer.innerHTML = html;
        }
    } catch (error) {
        console.error("Failed to render status report breakdown details:", error);
        elements.breakdownContainer.innerHTML = `
            <div class="text-center py-4" style="color: var(--priority-critical);">
                Failed to load status breakdown reports.
            </div>
        `;
    }
}

// ==========================================================================
// Ticket Querying & Rendering
// ==========================================================================

/**
 * Assemble search parameters and fetch filtered tickets list.
 */
async function fetchAndRenderTickets() {
    // Show spinner in table
    elements.tableBody.innerHTML = `
        <tr>
            <td colspan="8" class="text-center py-5">
                <div class="loading-spinner"></div>
                Querying support log database...
            </td>
        </tr>
    `;

    const status = elements.filterStatus.value;
    const priority = elements.filterPriority.value;
    const agentId = elements.filterAgent.value;
    const query = elements.searchInput.value.trim();

    // Construct Query String
    const params = new URLSearchParams();
    if (status) params.append('status', status);
    if (priority) params.append('priority', priority);
    if (agentId) params.append('agentId', agentId);
    if (query) params.append('query', query);

    try {
        const response = await fetch(`/api/tickets/search?${params.toString()}`);
        if (!response.ok) throw new Error("Search failed");
        
        const tickets = await response.json();
        renderTickets(tickets);
    } catch (error) {
        elements.tableBody.innerHTML = `
            <tr>
                <td colspan="8" class="text-center py-5" style="color: var(--priority-critical);">
                    Critical error: Failed to query tickets repository.
                </td>
            </tr>
        `;
    }
}

/**
 * Build HTML table rows based on tickets response.
 */
function renderTickets(tickets) {
    if (tickets.length === 0) {
        elements.tableBody.innerHTML = `
            <tr>
                <td colspan="8" class="text-center py-5" style="color: var(--text-muted);">
                    No tickets found matching current filter criteria.
                </td>
            </tr>
        `;
        return;
    }

    let rowsHtml = '';
    tickets.forEach(ticket => {
        const formattedDate = formatTimestamp(ticket.updatedAt);
        const priorityClass = `priority-${ticket.priority.toLowerCase()}`;
        const statusClass = `status-badge-${ticket.status.toLowerCase()}`;
        
        // Requester details
        const customerName = ticket.customer ? ticket.customer.name : 'Unknown';
        const customerInit = customerName.substring(0, 2).toUpperCase();

        // Agent details
        const agentName = ticket.agent ? ticket.agent.name : `<span class="agent-unassigned">Unassigned</span>`;

        // Render valid action buttons based on business rules:
        // OPEN -> ASSIGNED -> IN_PROGRESS -> RESOLVED -> CLOSED
        let actionButtons = '';
        if (ticket.status === 'OPEN') {
            actionButtons += `<button class="btn-action-outline" onclick="openAssignModal(${ticket.id})">Assign Agent</button>`;
        } else if (ticket.status === 'ASSIGNED') {
            actionButtons += `<button class="btn-action-outline" onclick="startWork(${ticket.id})">Start Work</button>`;
            actionButtons += `<button class="btn-action-outline" onclick="openAssignModal(${ticket.id})">Reassign</button>`;
        } else if (ticket.status === 'IN_PROGRESS') {
            actionButtons += `<button class="btn-action-outline" onclick="resolveTicket(${ticket.id})" style="border-color: var(--status-resolved); color: var(--status-resolved);">Resolve</button>`;
        } else if (ticket.status === 'RESOLVED') {
            actionButtons += `<button class="btn-action-outline" onclick="closeTicket(${ticket.id})" style="border-color: var(--text-muted);">Close</button>`;
        } else if (ticket.status === 'CLOSED') {
            // Closed tickets are locked. A closed ticket cannot be reopened. Show no actions.
            actionButtons += `<span style="font-size: 0.75rem; color: var(--text-muted); font-style: italic;">Locked</span>`;
        }

        rowsHtml += `
            <tr>
                <td>#${ticket.id}</td>
                <td>
                    <div class="td-title-details">
                        <span class="ticket-row-title" onclick="viewTicketDetails(${ticket.id})">${escapeHtml(ticket.title)}</span>
                        <span class="ticket-row-desc">${escapeHtml(ticket.description)}</span>
                    </div>
                </td>
                <td><span class="priority-badge ${priorityClass}">${ticket.priority}</span></td>
                <td><span class="status-badge ${statusClass}">${ticket.status.replace('_', ' ')}</span></td>
                <td>
                    <div class="user-label">
                        <div class="user-init">${customerInit}</div>
                        <span>${escapeHtml(customerName)}</span>
                    </div>
                </td>
                <td>${agentName}</td>
                <td><span class="time-stamp">${formattedDate}</span></td>
                <td>
                    <div class="td-actions">
                        ${actionButtons}
                    </div>
                </td>
            </tr>
        `;
    });

    elements.tableBody.innerHTML = rowsHtml;
}

// ==========================================================================
// Ticket Operations (APIs Wrapper)
// ==========================================================================

/**
 * Call generic status update endpoint to move ticket to IN_PROGRESS.
 */
async function startWork(ticketId) {
    try {
        const response = await fetch(`/api/tickets/${ticketId}/status?status=IN_PROGRESS`, {
            method: 'PUT'
        });
        await handleApiResponse(response, `Ticket #${ticketId} transitioned to In Progress.`);
    } catch (error) {
        showToast("Network error executing state transition.", "error");
    }
}

/**
 * Call dedicated resolve endpoint.
 */
async function resolveTicket(ticketId) {
    try {
        const response = await fetch(`/api/tickets/${ticketId}/resolve`, {
            method: 'PUT'
        });
        await handleApiResponse(response, `Ticket #${ticketId} has been resolved.`);
    } catch (error) {
        showToast("Network error executing resolve action.", "error");
    }
}

/**
 * Call dedicated close endpoint.
 */
async function closeTicket(ticketId) {
    try {
        const response = await fetch(`/api/tickets/${ticketId}/close`, {
            method: 'PUT'
        });
        await handleApiResponse(response, `Ticket #${ticketId} has been closed.`);
    } catch (error) {
        showToast("Network error executing close action.", "error");
    }
}

/**
 * Form handler for filing a ticket.
 */
async function fileNewTicket(e) {
    e.preventDefault();
    const payload = {
        customerId: elements.selectCustomer.value,
        title: document.getElementById('create-title').value.trim(),
        description: document.getElementById('create-description').value.trim(),
        priority: document.getElementById('create-priority').value
    };

    try {
        const response = await fetch('/api/tickets', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(payload)
        });

        if (response.ok) {
            showToast("Support ticket successfully registered!", "success");
            elements.formCreate.reset();
            closeModal(elements.modalCreate);
            refreshDashboard();
        } else {
            const errObj = await response.json();
            const errMsg = errObj.message || "Failed to create support ticket.";
            showToast(errMsg, "error");
        }
    } catch (error) {
        showToast("Network error registering ticket.", "error");
    }
}

/**
 * Form handler for assigning an agent to a ticket.
 */
async function submitAssignment(e) {
    e.preventDefault();
    const ticketId = elements.assignTicketId.value;
    const agentId = elements.selectAgent.value;

    try {
        const response = await fetch(`/api/tickets/${ticketId}/assign?agentId=${agentId}`, {
            method: 'PUT'
        });

        if (response.ok) {
            showToast(`Ticket #${ticketId} successfully assigned!`, "success");
            elements.formAssign.reset();
            closeModal(elements.modalAssign);
            refreshDashboard();
        } else {
            const errObj = await response.json();
            const errMsg = errObj.message || "Assignment failed.";
            showToast(errMsg, "error");
        }
    } catch (error) {
        showToast("Network error executing assignment.", "error");
    }
}

/**
 * Generic response handler for updates. Checks for custom validation/transition rules.
 */
async function handleApiResponse(response, successMsg) {
    if (response.ok) {
        showToast(successMsg, "success");
        refreshDashboard();
    } else {
        const errObj = await response.json();
        const errMsg = errObj.message || "Operation failed.";
        showToast(errMsg, "error");
    }
}

/**
 * Get ticket details by ID and open details modal.
 */
async function viewTicketDetails(ticketId) {
    try {
        const response = await fetch(`/api/tickets/${ticketId}`);
        if (response.ok) {
            const ticket = await response.json();
            
            elements.viewTitle.innerText = `Ticket #${ticket.id}: ${ticket.title}`;
            elements.viewStatus.innerText = ticket.status.replace('_', ' ');
            elements.viewStatus.className = `status-badge status-badge-${ticket.status.toLowerCase()}`;
            
            elements.viewPriority.innerText = ticket.priority;
            elements.viewPriority.className = `priority-badge priority-${ticket.priority.toLowerCase()}`;

            elements.viewCustomer.innerText = ticket.customer ? `${ticket.customer.name} (${ticket.customer.email})` : 'Unknown';
            elements.viewAgent.innerText = ticket.agent ? `${ticket.agent.name} (${ticket.agent.email})` : 'None';
            elements.viewCreated.innerText = formatTimestamp(ticket.createdAt);
            elements.viewDesc.innerText = ticket.description;

            openModal(elements.modalView);
        } else {
            showToast("Failed to retrieve ticket details.", "error");
        }
    } catch (error) {
        showToast("Network error loading ticket details.", "error");
    }
}

// ==========================================================================
// Modal Controllers & Event Wiring
// ==========================================================================

function setupEventListeners() {
    // 1. Navigation Tab Switching
    elements.navDashboard.addEventListener('click', (e) => {
        e.preventDefault();
        elements.navDashboard.classList.add('active');
        elements.navTickets.classList.remove('active');
        elements.viewDashboard.classList.add('active');
        elements.viewTickets.classList.remove('active');
        refreshDashboard();
    });

    elements.navTickets.addEventListener('click', (e) => {
        e.preventDefault();
        elements.navDashboard.classList.remove('active');
        elements.navTickets.classList.add('active');
        elements.viewDashboard.classList.remove('active');
        elements.viewTickets.classList.add('active');
        fetchAndRenderTickets();
    });

    // 2. Modals Open/Close triggers
    elements.btnOpenCreate.addEventListener('click', () => openModal(elements.modalCreate));
    elements.btnCloseCreate.addEventListener('click', () => closeModal(elements.modalCreate));
    elements.btnCancelCreate.addEventListener('click', () => closeModal(elements.modalCreate));
    elements.formCreate.addEventListener('submit', fileNewTicket);

    elements.btnCloseAssign.addEventListener('click', () => closeModal(elements.modalAssign));
    elements.btnCancelAssign.addEventListener('click', () => closeModal(elements.modalAssign));
    elements.formAssign.addEventListener('submit', submitAssignment);

    elements.btnCloseView.addEventListener('click', () => closeModal(elements.modalView));
    elements.btnCloseViewDetail.addEventListener('click', () => closeModal(elements.modalView));

    // 3. Realtime Search / Filters (Debounced/Immediate)
    elements.filterStatus.addEventListener('change', fetchAndRenderTickets);
    elements.filterPriority.addEventListener('change', fetchAndRenderTickets);
    elements.filterAgent.addEventListener('change', fetchAndRenderTickets);
    
    let debounceTimer;
    elements.searchInput.addEventListener('input', () => {
        clearTimeout(debounceTimer);
        debounceTimer = setTimeout(() => {
            fetchAndRenderTickets();
        }, 350);
    });

    elements.btnResetFilters.addEventListener('click', () => {
        elements.searchInput.value = '';
        elements.filterStatus.value = '';
        elements.filterPriority.value = '';
        elements.filterAgent.value = '';
        fetchAndRenderTickets();
    });

    // Close modals on clicking overlay backdrop
    window.addEventListener('click', (e) => {
        if (e.target.classList.contains('modal')) {
            closeModal(e.target);
        }
    });
}

function openModal(modal) {
    modal.classList.add('active');
}

function closeModal(modal) {
    modal.classList.remove('active');
}

function openAssignModal(ticketId) {
    elements.assignTicketId.value = ticketId;
    // Set current agent selection to blank or preselected if reassignment
    elements.selectAgent.value = "";
    openModal(elements.modalAssign);
}

// ==========================================================================
// Utilities & Toast System
// ==========================================================================

/**
 * Format ISO datetime string to localized dashboard string (e.g. Aug 24, 2026, 1:45 PM).
 */
function formatTimestamp(isoStr) {
    if (!isoStr) return 'N/A';
    const date = new Date(isoStr);
    return date.toLocaleString('en-US', {
        month: 'short',
        day: 'numeric',
        year: 'numeric',
        hour: 'numeric',
        minute: '2-digit',
        hour12: true
    });
}

/**
 * Display a temporary status alert.
 */
function showToast(message, type = "success") {
    const toast = document.createElement('div');
    toast.className = `toast toast-${type}`;
    
    toast.innerHTML = `
        <span class="toast-message">${escapeHtml(message)}</span>
        <button class="toast-close">&times;</button>
    `;

    elements.toastContainer.appendChild(toast);

    // Bind Close Event
    toast.querySelector('.toast-close').addEventListener('click', () => {
        toast.remove();
    });

    // Auto dismiss after 4 seconds
    setTimeout(() => {
        if (toast.parentNode) {
            toast.remove();
        }
    }, 4000);
}

/**
 * Helper to prevent HTML injection XSS.
 */
function escapeHtml(str) {
    if (!str) return '';
    return str
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;")
        .replace(/"/g, "&quot;")
        .replace(/'/g, "&#039;");
}

/**
 * Switch views to the Tickets Ledger and pre-filter by the clicked status.
 */
window.navigateToStatus = function(status) {
    // 1. Set status filter dropdown to match
    elements.filterStatus.value = status;
    
    // 2. Trigger active tab styling and view toggling
    elements.navDashboard.classList.remove('active');
    elements.navTickets.classList.add('active');
    
    elements.viewDashboard.classList.remove('active');
    elements.viewTickets.classList.add('active');
    
    // 3. Trigger filtered fetch of tickets list
    fetchAndRenderTickets();
};
