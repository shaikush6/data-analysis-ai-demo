// ===================================
// STATE MANAGEMENT
// ===================================

const AppState = {
    isLoading: false,
    systemReady: false,
    chatHistory: [],
    dataInfo: null
};

// ===================================
// DOM ELEMENTS
// ===================================

const Elements = {
    chatContainer: document.getElementById('chatContainer'),
    queryForm: document.getElementById('queryForm'),
    queryInput: document.getElementById('queryInput'),
    sendBtn: document.getElementById('sendBtn'),
    charCount: document.getElementById('charCount'),
    statusCard: document.getElementById('statusCard'),
    statusValue: document.getElementById('statusValue'),
    dataInfo: document.getElementById('dataInfo'),
    recordCount: document.getElementById('recordCount'),
    columnCount: document.getElementById('columnCount'),
    viewDataBtn: document.getElementById('viewDataBtn'),
    clearChatBtn: document.getElementById('clearChatBtn'),
    dataModal: document.getElementById('dataModal'),
    closeModalBtn: document.getElementById('closeModalBtn'),
    dataPreviewContent: document.getElementById('dataPreviewContent'),
    particles: document.getElementById('particles')
};

// ===================================
// INITIALIZATION
// ===================================

document.addEventListener('DOMContentLoaded', () => {
    initializeApp();
    setupEventListeners();
    createParticles();
    autoResizeTextarea();
});

async function initializeApp() {
    try {
        const response = await fetch('/api/status');
        const status = await response.json();

        if (status.ready && status.data_loaded) {
            AppState.systemReady = true;
            AppState.dataInfo = status;
            updateSystemStatus('Ready', true);
            updateDataInfo(status);
        } else {
            updateSystemStatus('Error', false);
            showErrorMessage(status.error || 'System not ready');
        }
    } catch (error) {
        console.error('Initialization error:', error);
        updateSystemStatus('Error', false);
        showErrorMessage('Failed to connect to server');
    }
}

function updateSystemStatus(status, isReady) {
    const statusIcon = Elements.statusCard.querySelector('.status-icon i');
    Elements.statusValue.textContent = status;

    if (isReady) {
        statusIcon.className = 'fas fa-check-circle';
        Elements.statusCard.querySelector('.status-icon').style.background = 'linear-gradient(135deg, #4facfe 0%, #00f2fe 100%)';
    } else {
        statusIcon.className = 'fas fa-exclamation-triangle';
        Elements.statusCard.querySelector('.status-icon').style.background = 'linear-gradient(135deg, #f093fb 0%, #f5576c 100%)';
    }
}

function updateDataInfo(status) {
    if (status.data_shape) {
        Elements.dataInfo.style.display = 'block';
        Elements.recordCount.textContent = status.data_shape[0].toLocaleString();
        Elements.columnCount.textContent = status.data_shape[1];
    }
}

// ===================================
// EVENT LISTENERS
// ===================================

function setupEventListeners() {
    // Form submission
    Elements.queryForm.addEventListener('submit', handleQuerySubmit);

    // Character counter
    Elements.queryInput.addEventListener('input', updateCharCounter);

    // Quick action buttons
    document.querySelectorAll('.action-btn').forEach(btn => {
        btn.addEventListener('click', () => {
            const query = btn.dataset.query;
            Elements.queryInput.value = query;
            Elements.queryInput.focus();
            updateCharCounter();
        });
    });

    // Example queries
    document.querySelectorAll('.example-queries li').forEach(li => {
        li.addEventListener('click', () => {
            Elements.queryInput.value = li.textContent;
            Elements.queryInput.focus();
            updateCharCounter();
        });
    });

    // View data button
    Elements.viewDataBtn.addEventListener('click', showDataPreview);

    // Clear chat button
    Elements.clearChatBtn.addEventListener('click', clearChat);

    // Modal close
    Elements.closeModalBtn.addEventListener('click', closeModal);
    Elements.dataModal.addEventListener('click', (e) => {
        if (e.target === Elements.dataModal) {
            closeModal();
        }
    });

    // Keyboard shortcuts
    document.addEventListener('keydown', (e) => {
        // Ctrl/Cmd + Enter to send
        if ((e.ctrlKey || e.metaKey) && e.key === 'Enter') {
            e.preventDefault();
            Elements.queryForm.dispatchEvent(new Event('submit'));
        }
        // Escape to close modal
        if (e.key === 'Escape' && Elements.dataModal.classList.contains('active')) {
            closeModal();
        }
    });
}

// ===================================
// QUERY HANDLING
// ===================================

async function handleQuerySubmit(e) {
    e.preventDefault();

    const query = Elements.queryInput.value.trim();

    if (!query) {
        Elements.queryInput.classList.add('shake');
        setTimeout(() => Elements.queryInput.classList.remove('shake'), 500);
        return;
    }

    if (!AppState.systemReady) {
        showErrorMessage('System not ready. Please wait...');
        return;
    }

    if (AppState.isLoading) {
        return;
    }

    // Add user message
    addMessage('user', query);

    // Clear input
    Elements.queryInput.value = '';
    updateCharCounter();

    // Show loading
    AppState.isLoading = true;
    const loadingId = showLoadingMessage();

    try {
        const response = await fetch('/api/analyze', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ query })
        });

        const result = await response.json();

        // Remove loading message
        removeLoadingMessage(loadingId);

        if (result.success) {
            handleSuccessResponse(result, query);
        } else {
            handleErrorResponse(result);
        }
    } catch (error) {
        console.error('Query error:', error);
        removeLoadingMessage(loadingId);
        showErrorMessage('Failed to process query. Please try again.');
    } finally {
        AppState.isLoading = false;
    }
}

function handleSuccessResponse(result, query) {
    if (result.action === 'call_tool') {
        // Show tool execution
        const toolInfo = `Tool: ${result.tool_name.split('.')[1]}`;
        addMessage('ai', result.tool_result || 'Analysis complete', {
            meta: toolInfo,
            summary: result.summary,
            chart: result.chart_path
        });
    } else if (result.action === 'respond') {
        addMessage('ai', result.response);
    }

    // Save to history
    AppState.chatHistory.push({
        query,
        result,
        timestamp: new Date().toISOString()
    });
}

function handleErrorResponse(result) {
    showErrorMessage(result.error || 'An error occurred');
}

// ===================================
// MESSAGE RENDERING
// ===================================

function addMessage(type, text, options = {}) {
    // Remove welcome message if present
    const welcomeMsg = Elements.chatContainer.querySelector('.welcome-message');
    if (welcomeMsg) {
        welcomeMsg.style.animation = 'fadeOut 0.3s ease';
        setTimeout(() => welcomeMsg.remove(), 300);
    }

    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${type}`;

    const avatar = document.createElement('div');
    avatar.className = 'message-avatar';
    avatar.innerHTML = type === 'user' ? '<i class="fas fa-user"></i>' : '<i class="fas fa-robot"></i>';

    const content = document.createElement('div');
    content.className = 'message-content';

    const bubble = document.createElement('div');
    bubble.className = 'message-bubble';

    const textDiv = document.createElement('div');
    textDiv.className = 'message-text';
    textDiv.textContent = text;

    bubble.appendChild(textDiv);
    content.appendChild(bubble);

    // Add meta info
    if (options.meta) {
        const meta = document.createElement('div');
        meta.className = 'message-meta';
        meta.innerHTML = `<i class="fas fa-cog"></i> ${options.meta}`;
        content.appendChild(meta);
    }

    // Add summary
    if (options.summary) {
        const summary = document.createElement('div');
        summary.className = 'message-summary';
        summary.innerHTML = `<h4><i class="fas fa-lightbulb"></i> AI Insights</h4>${formatSummary(options.summary)}`;
        content.appendChild(summary);
    }

    // Add chart
    if (options.chart) {
        const chart = document.createElement('div');
        chart.className = 'message-chart';
        const img = document.createElement('img');
        img.src = `/api/plots/${options.chart}?t=${Date.now()}`;
        img.alt = 'Generated chart';
        img.onerror = () => {
            chart.innerHTML = '<p style="padding: 1rem; text-align: center; color: var(--text-muted);">Chart not available</p>';
        };
        chart.appendChild(img);
        content.appendChild(chart);
    }

    messageDiv.appendChild(avatar);
    messageDiv.appendChild(content);

    Elements.chatContainer.appendChild(messageDiv);
    scrollToBottom();
}

function formatSummary(summary) {
    // Basic markdown-style formatting
    return summary
        .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
        .replace(/\n/g, '<br>')
        .replace(/- (.*?)(<br>|$)/g, '<li>$1</li>')
        .replace(/(<li>.*<\/li>)+/g, '<ul>$&</ul>');
}

function showLoadingMessage() {
    const loadingId = `loading-${Date.now()}`;
    const messageDiv = document.createElement('div');
    messageDiv.className = 'message ai loading-message';
    messageDiv.id = loadingId;

    const avatar = document.createElement('div');
    avatar.className = 'message-avatar';
    avatar.innerHTML = '<i class="fas fa-robot"></i>';

    const content = document.createElement('div');
    content.className = 'message-content';

    const bubble = document.createElement('div');
    bubble.className = 'message-bubble';

    const dots = document.createElement('div');
    dots.className = 'loading-dots';
    dots.innerHTML = '<div class="loading-dot"></div><div class="loading-dot"></div><div class="loading-dot"></div>';

    bubble.appendChild(dots);
    content.appendChild(bubble);
    messageDiv.appendChild(avatar);
    messageDiv.appendChild(content);

    Elements.chatContainer.appendChild(messageDiv);
    scrollToBottom();

    return loadingId;
}

function removeLoadingMessage(loadingId) {
    const loading = document.getElementById(loadingId);
    if (loading) {
        loading.style.animation = 'fadeOut 0.3s ease';
        setTimeout(() => loading.remove(), 300);
    }
}

function showErrorMessage(error) {
    addMessage('ai', `Error: ${error}`, {
        meta: '<i class="fas fa-exclamation-circle"></i> Error'
    });
}

function clearChat() {
    Elements.chatContainer.innerHTML = `
        <div class="welcome-message">
            <div class="welcome-icon">
                <i class="fas fa-robot"></i>
            </div>
            <h2>Welcome to AI Data Analytics</h2>
            <p>Ask me anything about your data, and I'll help you analyze it!</p>
            <div class="welcome-features">
                <div class="feature-tag"><i class="fas fa-check"></i> Natural Language Processing</div>
                <div class="feature-tag"><i class="fas fa-check"></i> Smart Visualizations</div>
                <div class="feature-tag"><i class="fas fa-check"></i> AI-Powered Insights</div>
            </div>
        </div>
    `;
    AppState.chatHistory = [];
}

// ===================================
// DATA PREVIEW MODAL
// ===================================

async function showDataPreview() {
    Elements.dataModal.classList.add('active');

    try {
        const response = await fetch('/api/data-preview');
        const data = await response.json();

        if (data.error) {
            Elements.dataPreviewContent.innerHTML = `
                <div class="error-message">
                    <i class="fas fa-exclamation-circle"></i>
                    <p>${data.error}</p>
                </div>
            `;
            return;
        }

        renderDataPreview(data);
    } catch (error) {
        console.error('Data preview error:', error);
        Elements.dataPreviewContent.innerHTML = `
            <div class="error-message">
                <i class="fas fa-exclamation-circle"></i>
                <p>Failed to load data preview</p>
            </div>
        `;
    }
}

function renderDataPreview(data) {
    let html = `
        <div class="data-preview">
            <div class="data-summary">
                <h4>Dataset Summary</h4>
                <div class="summary-grid">
                    <div class="summary-item">
                        <span class="summary-label">Total Records</span>
                        <span class="summary-value">${data.summary.total_records.toLocaleString()}</span>
                    </div>
                    <div class="summary-item">
                        <span class="summary-label">Columns</span>
                        <span class="summary-value">${data.columns.length}</span>
                    </div>
                    <div class="summary-item">
                        <span class="summary-label">Numeric Columns</span>
                        <span class="summary-value">${data.summary.numeric_columns.length}</span>
                    </div>
                    <div class="summary-item">
                        <span class="summary-label">Categorical Columns</span>
                        <span class="summary-value">${data.summary.categorical_columns.length}</span>
                    </div>
                </div>
            </div>

            <div class="data-table-container">
                <h4>Data Preview (First 10 rows)</h4>
                <table class="data-table">
                    <thead>
                        <tr>
                            ${data.columns.map(col => `<th>${col}</th>`).join('')}
                        </tr>
                    </thead>
                    <tbody>
                        ${data.head.map(row => `
                            <tr>
                                ${data.columns.map(col => `<td>${row[col] !== null ? row[col] : 'N/A'}</td>`).join('')}
                            </tr>
                        `).join('')}
                    </tbody>
                </table>
            </div>
        </div>
    `;

    Elements.dataPreviewContent.innerHTML = html;
}

function closeModal() {
    Elements.dataModal.classList.remove('active');
}

// ===================================
// UTILITY FUNCTIONS
// ===================================

function updateCharCounter() {
    const length = Elements.queryInput.value.length;
    Elements.charCount.textContent = length;

    if (length > 450) {
        Elements.charCount.style.color = '#f5576c';
    } else {
        Elements.charCount.style.color = 'var(--text-muted)';
    }
}

function autoResizeTextarea() {
    Elements.queryInput.addEventListener('input', () => {
        Elements.queryInput.style.height = 'auto';
        Elements.queryInput.style.height = Elements.queryInput.scrollHeight + 'px';
    });
}

function scrollToBottom() {
    setTimeout(() => {
        Elements.chatContainer.scrollTo({
            top: Elements.chatContainer.scrollHeight,
            behavior: 'smooth'
        });
    }, 100);
}

// ===================================
// PARTICLE ANIMATION
// ===================================

function createParticles() {
    const particleCount = 50;
    const container = Elements.particles;

    for (let i = 0; i < particleCount; i++) {
        const particle = document.createElement('div');
        particle.className = 'particle';

        // Random position
        particle.style.left = Math.random() * 100 + '%';
        particle.style.top = Math.random() * 100 + '%';

        // Random animation delay
        particle.style.animationDelay = Math.random() * 3 + 's';

        // Random size
        const size = Math.random() * 2 + 1;
        particle.style.width = size + 'px';
        particle.style.height = size + 'px';

        container.appendChild(particle);
    }
}

// ===================================
// ADDITIONAL STYLING
// ===================================

// Add CSS for additional components
const style = document.createElement('style');
style.textContent = `
    .data-preview {
        animation: fadeIn 0.3s ease;
    }

    .data-summary {
        background: rgba(255, 255, 255, 0.03);
        padding: var(--spacing-md);
        border-radius: var(--radius-md);
        margin-bottom: var(--spacing-md);
    }

    .data-summary h4 {
        font-size: 16px;
        font-weight: 600;
        margin-bottom: var(--spacing-sm);
    }

    .summary-grid {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
        gap: var(--spacing-sm);
    }

    .summary-item {
        background: rgba(255, 255, 255, 0.03);
        padding: var(--spacing-sm);
        border-radius: var(--radius-sm);
        text-align: center;
    }

    .summary-label {
        display: block;
        font-size: 11px;
        color: var(--text-secondary);
        text-transform: uppercase;
        letter-spacing: 0.5px;
        margin-bottom: 4px;
    }

    .summary-value {
        display: block;
        font-size: 20px;
        font-weight: 700;
        background: var(--primary-gradient);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
    }

    .data-table-container {
        margin-top: var(--spacing-md);
    }

    .data-table-container h4 {
        font-size: 16px;
        font-weight: 600;
        margin-bottom: var(--spacing-sm);
    }

    .error-message {
        text-align: center;
        padding: var(--spacing-xl);
        color: var(--text-secondary);
    }

    .error-message i {
        font-size: 48px;
        color: #f5576c;
        margin-bottom: var(--spacing-sm);
    }

    @keyframes fadeOut {
        from {
            opacity: 1;
            transform: translateY(0);
        }
        to {
            opacity: 0;
            transform: translateY(-10px);
        }
    }

    .message-summary ul {
        list-style: none;
        padding-left: 0;
        margin-top: var(--spacing-xs);
    }

    .message-summary li {
        padding-left: var(--spacing-md);
        position: relative;
        margin-bottom: var(--spacing-xs);
    }

    .message-summary li::before {
        content: "•";
        position: absolute;
        left: 0;
        color: var(--accent-green);
    }
`;
document.head.appendChild(style);

console.log('AI Data Analytics App initialized! 🚀');
