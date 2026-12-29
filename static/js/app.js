const pdfInput = document.getElementById('pdfInput');
const processButton = document.getElementById('processButton');
const uploadZone = document.getElementById('uploadZone');
const uploadTitle = document.getElementById('uploadTitle');
const uploadHint = document.getElementById('uploadHint');
const documentStatus = document.getElementById('documentStatus');
const statusTitle = document.getElementById('statusTitle');
const statusSubtitle = document.getElementById('statusSubtitle');
const readyDot = document.getElementById('readyDot');
const readyText = document.getElementById('readyText');
const chatForm = document.getElementById('chatForm');
const questionInput = document.getElementById('questionInput');
const sendButton = document.getElementById('sendButton');
const chatScroll = document.getElementById('chatScroll');
const emptyState = document.getElementById('emptyState');
const toast = document.getElementById('toast');
const resetButton = document.getElementById('resetButton');

let selectedFile = null;

function showToast(message, isError = false) {
    toast.textContent = message;
    toast.className = `toast show${isError ? ' error' : ''}`;
    clearTimeout(showToast.timer);
    showToast.timer = setTimeout(() => { toast.className = 'toast'; }, 3500);
}

function setStatus(title, subtitle, state = 'idle') {
    statusTitle.textContent = title;
    statusSubtitle.textContent = subtitle;
    const indicator = documentStatus.querySelector('.status-indicator');
    indicator.className = `status-indicator ${state}`;
}

pdfInput.addEventListener('change', () => {
    selectedFile = pdfInput.files[0] || null;
    if (!selectedFile) return;

    uploadTitle.textContent = selectedFile.name;
    uploadHint.textContent = `${(selectedFile.size / (1024 * 1024)).toFixed(2)} MB`;
    processButton.disabled = false;
    setStatus('Document selected', 'Ready to process', 'loading');
});

uploadZone.addEventListener('dragover', (event) => {
    event.preventDefault();
    uploadZone.classList.add('dragging');
});

uploadZone.addEventListener('dragleave', () => uploadZone.classList.remove('dragging'));

uploadZone.addEventListener('drop', (event) => {
    event.preventDefault();
    uploadZone.classList.remove('dragging');

    const file = event.dataTransfer.files[0];
    if (!file) return;

    if (!file.name.toLowerCase().endsWith('.pdf')) {
        showToast('Only PDF files are supported.', true);
        return;
    }

    selectedFile = file;
    uploadTitle.textContent = file.name;
    uploadHint.textContent = `${(file.size / (1024 * 1024)).toFixed(2)} MB`;
    processButton.disabled = false;
    setStatus('Document selected', 'Ready to process', 'loading');
});

processButton.addEventListener('click', async () => {
    if (!selectedFile) return;

    processButton.disabled = true;
    processButton.textContent = 'Processing…';
    setStatus('Processing document', 'Creating searchable sections', 'loading');

    const formData = new FormData();
    formData.append('file', selectedFile);

    try {
        const response = await fetch('/api/upload', { method: 'POST', body: formData });
        const data = await response.json();

        if (!response.ok) throw new Error(data.error || 'Unable to process the document');

        setStatus(data.document, 'Document indexed successfully', 'ready');
        readyDot.className = 'status-indicator ready';
        readyText.textContent = 'Document ready';

        document.getElementById('metrics').hidden = false;
        document.getElementById('pageCount').textContent = data.stats.pages;
        document.getElementById('sectionCount').textContent = data.stats.sections;
        document.getElementById('fileSize').textContent = `${data.stats.size_mb} MB`;

        if (emptyState) emptyState.hidden = true;
        showToast('Document processed successfully');
    } catch (error) {
        setStatus('Processing failed', error.message, 'idle');
        showToast(error.message, true);
    } finally {
        processButton.disabled = false;
        processButton.innerHTML = '<span>Process document</span>';
    }
});

questionInput.addEventListener('input', () => {
    questionInput.style.height = 'auto';
    questionInput.style.height = `${Math.min(questionInput.scrollHeight, 140)}px`;
});

questionInput.addEventListener('keydown', (event) => {
    if (event.key === 'Enter' && !event.shiftKey) {
        event.preventDefault();
        chatForm.requestSubmit();
    }
});

chatForm.addEventListener('submit', async (event) => {
    event.preventDefault();
    const question = questionInput.value.trim();
    if (!question) return;

    if (emptyState) emptyState.hidden = true;
    appendMessage('user', question);
    questionInput.value = '';
    questionInput.style.height = 'auto';
    sendButton.disabled = true;

    const loading = appendLoading();

    try {
        const response = await fetch('/api/chat', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ question }),
        });
        const data = await response.json();
        if (!response.ok) throw new Error(data.error || 'Unable to answer the question');

        loading.remove();
        appendMessage('assistant', data.answer, data.sources);
    } catch (error) {
        loading.remove();
        appendMessage('assistant', error.message);
        showToast(error.message, true);
    } finally {
        sendButton.disabled = false;
    }
});

function appendMessage(role, content, sources = []) {
    const wrapper = document.createElement('article');
    wrapper.className = `message ${role}`;

    const avatar = document.createElement('div');
    avatar.className = 'message-avatar';
    avatar.textContent = role === 'user' ? 'YOU' : 'DM';

    const bubble = document.createElement('div');
    bubble.className = `message-bubble${role === 'assistant' ? ' formatted-answer' : ''}`;

    if (role === 'assistant') {
        bubble.innerHTML = formatAnswer(content);
    } else {
        bubble.textContent = content;
    }

    if (sources && sources.length) {
        const sourceRow = document.createElement('div');
        sourceRow.className = 'sources';
        const unique = [];
        sources.forEach((source) => {
            const key = `${source.source}-${source.page}`;
            if (!unique.includes(key)) {
                unique.push(key);
                const chip = document.createElement('span');
                chip.className = 'source-chip';
                chip.textContent = `${source.source} · Page ${source.page}`;
                sourceRow.appendChild(chip);
            }
        });
        bubble.appendChild(sourceRow);
    }

    wrapper.appendChild(avatar);
    wrapper.appendChild(bubble);
    chatScroll.appendChild(wrapper);
    chatScroll.scrollTop = chatScroll.scrollHeight;
}

function appendLoading() {
    const wrapper = document.createElement('article');
    wrapper.className = 'message assistant';
    wrapper.innerHTML = `
        <div class="message-avatar">DM</div>
        <div class="message-bubble"><span class="loading-dots"><i></i><i></i><i></i></span></div>
    `;
    chatScroll.appendChild(wrapper);
    chatScroll.scrollTop = chatScroll.scrollHeight;
    return wrapper;
}

document.querySelectorAll('.suggestions button').forEach((button) => {
    button.addEventListener('click', () => {
        questionInput.value = button.textContent;
        questionInput.focus();
    });
});

resetButton.addEventListener('click', async () => {
    await fetch('/api/reset', { method: 'POST' });
    window.location.reload();
});

async function loadStatus() {
    try {
        const response = await fetch('/api/status');
        const data = await response.json();
        if (data.ready) {
            setStatus(data.document, 'Document indexed successfully', 'ready');
            readyDot.className = 'status-indicator ready';
            readyText.textContent = 'Document ready';
            document.getElementById('metrics').hidden = false;
            document.getElementById('pageCount').textContent = data.stats.pages;
            document.getElementById('sectionCount').textContent = data.stats.sections;
            document.getElementById('fileSize').textContent = `${data.stats.size_mb} MB`;
        }
    } catch (_) {}
}

loadStatus();

function escapeHtml(value) {
    return value
        .replace(/&/g, '&amp;')
        .replace(/</g, '&lt;')
        .replace(/>/g, '&gt;')
        .replace(/"/g, '&quot;')
        .replace(/'/g, '&#039;');
}

function formatInline(value) {
    return escapeHtml(value)
        .replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>')
        .replace(/`([^`]+)`/g, '<code>$1</code>');
}

function formatAnswer(content) {
    const lines = String(content).replace(/\r/g, '').split('\n');
    let html = '';
    let listType = null;

    const closeList = () => {
        if (listType) {
            html += `</${listType}>`;
            listType = null;
        }
    };

    lines.forEach((rawLine) => {
        const line = rawLine.trim();
        if (!line) {
            closeList();
            return;
        }

        const heading = line.match(/^#{1,4}\s+(.+)/);
        if (heading) {
            closeList();
            html += `<h3>${formatInline(heading[1])}</h3>`;
            return;
        }

        const bullet = line.match(/^[-*]\s+(.+)/);
        if (bullet) {
            if (listType !== 'ul') {
                closeList();
                html += '<ul>';
                listType = 'ul';
            }
            html += `<li>${formatInline(bullet[1])}</li>`;
            return;
        }

        const numbered = line.match(/^\d+[.)]\s+(.+)/);
        if (numbered) {
            if (listType !== 'ol') {
                closeList();
                html += '<ol>';
                listType = 'ol';
            }
            html += `<li>${formatInline(numbered[1])}</li>`;
            return;
        }

        closeList();
        html += `<p>${formatInline(line)}</p>`;
    });

    closeList();
    return html;
}
