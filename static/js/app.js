/**
 * 引典 - 古籍引文匹配系統
 * 前端交互邏輯
 */

// 應用狀態
const state = {
    sourceFiles: [],
    targetFiles: [],
    currentTaskId: null,
    pollInterval: null,
    settings: {
        ocrEngine: 'paddle',
        ocrWorkers: 2,
        matchThreshold: 0.6
    }
};

// DOM 元素
const elements = {
    // 視圖
    homeView: document.getElementById('homeView'),
    processingView: document.getElementById('processingView'),
    resultsView: document.getElementById('resultsView'),

    // 上傳區域
    sourceZone: document.getElementById('sourceZone'),
    targetZone: document.getElementById('targetZone'),
    sourceFileList: document.getElementById('sourceFileList'),
    targetFileList: document.getElementById('targetFileList'),

    // 按鈕
    startBtn: document.getElementById('startBtn'),
    cancelBtn: document.getElementById('cancelBtn'),
    settingsBtn: document.getElementById('settingsBtn'),
    viewReportBtn: document.getElementById('viewReportBtn'),
    newTaskBtn: document.getElementById('newTaskBtn'),

    // 進度
    stageName: document.getElementById('stageName'),
    stageProgress: document.getElementById('stageProgress'),
    progressFill: document.getElementById('progressFill'),
    progressMessage: document.getElementById('progressMessage'),
    liveMatchesList: document.getElementById('liveMatchesList'),

    // 結果
    resultsStats: document.getElementById('resultsStats'),
    resultsList: document.getElementById('resultsList'),

    // 設置
    settingsModal: document.getElementById('settingsModal'),
    closeSettingsBtn: document.getElementById('closeSettingsBtn'),
    saveSettingsBtn: document.getElementById('saveSettingsBtn'),
    ocrEngine: document.getElementById('ocrEngine'),
    ocrWorkers: document.getElementById('ocrWorkers'),
    matchThreshold: document.getElementById('matchThreshold'),
    thresholdValue: document.getElementById('thresholdValue')
};

// 初始化
document.addEventListener('DOMContentLoaded', () => {
    initLucideIcons();
    initUploadZones();
    initButtons();
    initSettings();
});

// 初始化 Lucide 圖標
function initLucideIcons() {
    if (typeof lucide !== 'undefined') {
        lucide.createIcons();
    }
}

// 初始化上傳區域
function initUploadZones() {
    [elements.sourceZone, elements.targetZone].forEach(zone => {
        const type = zone.dataset.type;
        const fileInput = zone.querySelector('.file-input');

        // 點擊上傳
        zone.addEventListener('click', (e) => {
            if (e.target !== fileInput && !e.target.closest('.file-item')) {
                fileInput.click();
            }
        });

        // 文件選擇
        fileInput.addEventListener('change', (e) => {
            handleFiles(e.target.files, type);
        });

        // 拖放
        zone.addEventListener('dragover', (e) => {
            e.preventDefault();
            zone.classList.add('dragover');
        });

        zone.addEventListener('dragleave', () => {
            zone.classList.remove('dragover');
        });

        zone.addEventListener('drop', (e) => {
            e.preventDefault();
            zone.classList.remove('dragover');
            handleFiles(e.dataTransfer.files, type);
        });
    });
}

// 處理文件
async function handleFiles(files, type) {
    const fileArray = Array.from(files).filter(f => f.name.toLowerCase().endsWith('.pdf'));

    if (fileArray.length === 0) {
        alert('請選擇 PDF 文件');
        return;
    }

    for (const file of fileArray) {
        await uploadFile(file, type);
    }
}

// 上傳文件
async function uploadFile(file, type) {
    const formData = new FormData();
    formData.append('file', file);
    formData.append('type', type);

    try {
        const response = await fetch('/api/upload', {
            method: 'POST',
            body: formData
        });

        const result = await response.json();

        if (result.success) {
            const fileInfo = {
                filename: result.filename,
                original_name: result.original_name,
                type: type
            };

            if (type === 'source') {
                state.sourceFiles.push(fileInfo);
                updateFileList('source');
            } else {
                state.targetFiles.push(fileInfo);
                updateFileList('target');
            }

            updateStartButton();
        } else {
            alert(result.error || '上傳失敗');
        }
    } catch (error) {
        console.error('Upload error:', error);
        alert('上傳失敗，請重試');
    }
}

// 更新文件列表
function updateFileList(type) {
    const files = type === 'source' ? state.sourceFiles : state.targetFiles;
    const listEl = type === 'source' ? elements.sourceFileList : elements.targetFileList;
    const zone = type === 'source' ? elements.sourceZone : elements.targetZone;

    if (files.length > 0) {
        zone.classList.add('has-files');
        listEl.innerHTML = files.map((file, index) => `
            <div class="file-item">
                <span class="file-name">
                    <i data-lucide="file-text" style="width: 16px; height: 16px;"></i>
                    ${file.original_name}
                </span>
                <button class="remove-btn" onclick="removeFile('${type}', ${index})">
                    <i data-lucide="x" style="width: 14px; height: 14px;"></i>
                </button>
            </div>
        `).join('');
        lucide.createIcons();
    } else {
        zone.classList.remove('has-files');
        listEl.innerHTML = '';
    }
}

// 移除文件
function removeFile(type, index) {
    if (type === 'source') {
        state.sourceFiles.splice(index, 1);
    } else {
        state.targetFiles.splice(index, 1);
    }
    updateFileList(type);
    updateStartButton();
}

// 更新開始按鈕狀態
function updateStartButton() {
    elements.startBtn.disabled = state.sourceFiles.length === 0 || state.targetFiles.length === 0;
}

// 初始化按鈕
function initButtons() {
    // 開始處理
    elements.startBtn.addEventListener('click', startProcessing);

    // 取消處理
    elements.cancelBtn.addEventListener('click', cancelProcessing);

    // 查看報告
    elements.viewReportBtn.addEventListener('click', viewReport);

    // 新任務
    elements.newTaskBtn.addEventListener('click', resetToHome);

    // 設置
    elements.settingsBtn.addEventListener('click', () => {
        elements.settingsModal.classList.add('active');
    });
}

// 開始處理
async function startProcessing() {
    try {
        const response = await fetch('/api/start', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                source_files: state.sourceFiles,
                target_files: state.targetFiles
            })
        });

        const result = await response.json();

        if (result.success) {
            state.currentTaskId = result.task_id;
            showView('processing');
            startPolling();
        } else {
            alert(result.error || '啟動失敗');
        }
    } catch (error) {
        console.error('Start error:', error);
        alert('啟動失敗，請重試');
    }
}

// 取消處理
async function cancelProcessing() {
    if (!state.currentTaskId) return;

    try {
        await fetch(`/api/cancel/${state.currentTaskId}`, {
            method: 'POST'
        });
        stopPolling();
        resetToHome();
    } catch (error) {
        console.error('Cancel error:', error);
    }
}

// 開始輪詢狀態
function startPolling() {
    if (state.pollInterval) {
        clearInterval(state.pollInterval);
    }

    state.pollInterval = setInterval(pollStatus, 1000);
    pollStatus(); // 立即執行一次
}

// 停止輪詢
function stopPolling() {
    if (state.pollInterval) {
        clearInterval(state.pollInterval);
        state.pollInterval = null;
    }
}

// 輪詢任務狀態
async function pollStatus() {
    if (!state.currentTaskId) return;

    try {
        const response = await fetch(`/api/status/${state.currentTaskId}`);
        const status = await response.json();

        // 更新進度 UI
        elements.stageName.textContent = status.stage || '處理中';

        const progress = status.total > 0 ? Math.round((status.progress / status.total) * 100) : 0;
        elements.stageProgress.textContent = `${progress}%`;
        elements.progressFill.style.width = `${progress}%`;
        elements.progressMessage.textContent = status.message || '';

        // 更新實時匹配
        if (status.recent_matches && status.recent_matches.length > 0) {
            updateLiveMatches(status.recent_matches);
        }

        // 檢查完成狀態
        if (status.completed) {
            stopPolling();
            showResults();
        } else if (status.error) {
            stopPolling();
            alert('處理出錯: ' + status.error);
            resetToHome();
        }
    } catch (error) {
        console.error('Poll error:', error);
    }
}

// 更新實時匹配列表
function updateLiveMatches(matches) {
    elements.liveMatchesList.innerHTML = matches.map(m => `
        <div class="match-item">
            <div class="match-header">
                <span>第 ${m.source_page} 頁 → 第 ${m.target_page} 頁</span>
                <span class="confidence">${(m.confidence * 100).toFixed(1)}%</span>
            </div>
            <div class="match-text">
                <strong>原文：</strong>${escapeHtml(m.source_text.substring(0, 50))}...
            </div>
        </div>
    `).join('');
}

// 顯示結果
async function showResults() {
    try {
        const response = await fetch(`/api/results/${state.currentTaskId}`);
        const data = await response.json();

        // 計算統計
        const total = data.total_matches || data.matches.length;
        const high = data.matches.filter(m => m.confidence >= 0.9).length;
        const medium = data.matches.filter(m => m.confidence >= 0.6 && m.confidence < 0.9).length;
        const low = data.matches.filter(m => m.confidence < 0.6).length;

        // 更新統計卡片
        elements.resultsStats.innerHTML = `
            <div class="stat-card">
                <div class="stat-value">${total}</div>
                <div class="stat-label">總匹配數</div>
            </div>
            <div class="stat-card">
                <div class="stat-value" style="color: #16A34A;">${high}</div>
                <div class="stat-label">高置信度</div>
            </div>
            <div class="stat-card">
                <div class="stat-value" style="color: #D97706;">${medium}</div>
                <div class="stat-label">中置信度</div>
            </div>
            <div class="stat-card">
                <div class="stat-value" style="color: #DC2626;">${low}</div>
                <div class="stat-label">低置信度</div>
            </div>
        `;

        // 更新結果列表
        elements.resultsList.innerHTML = data.matches.slice(0, 50).map(m => {
            const confClass = m.confidence >= 0.9 ? 'high' : (m.confidence >= 0.6 ? 'medium' : '');
            return `
                <div class="result-item">
                    <div class="result-header">
                        <span class="result-meta">
                            原書第 ${m.source_page || '-'} 頁 → 古籍第 ${m.target_page || '-'} 頁
                        </span>
                        <span class="result-confidence ${confClass}">
                            ${(m.confidence * 100).toFixed(1)}%
                        </span>
                    </div>
                    <div class="result-texts">
                        <div class="text-block">
                            <span class="text-label">原文</span>
                            <div class="text-content">${escapeHtml(m.source_text || '')}</div>
                        </div>
                        <div class="text-block">
                            <span class="text-label">古籍</span>
                            <div class="text-content">${escapeHtml(m.target_text || '')}</div>
                        </div>
                    </div>
                </div>
            `;
        }).join('');

        showView('results');
    } catch (error) {
        console.error('Results error:', error);
        alert('獲取結果失敗');
    }
}

// 查看報告
function viewReport() {
    if (state.currentTaskId) {
        window.open(`/api/report/${state.currentTaskId}`, '_blank');
    }
}

// 重置到首頁
function resetToHome() {
    state.sourceFiles = [];
    state.targetFiles = [];
    state.currentTaskId = null;
    stopPolling();

    updateFileList('source');
    updateFileList('target');
    updateStartButton();

    elements.liveMatchesList.innerHTML = '<p class="no-matches">等待匹配結果...</p>';
    elements.progressFill.style.width = '0%';
    elements.stageProgress.textContent = '0%';
    elements.stageName.textContent = '準備中';
    elements.progressMessage.textContent = '等待開始...';

    showView('home');
}

// 切換視圖
function showView(viewName) {
    document.querySelectorAll('.view').forEach(v => v.classList.remove('active'));

    if (viewName === 'home') {
        elements.homeView.classList.add('active');
    } else if (viewName === 'processing') {
        elements.processingView.classList.add('active');
    } else if (viewName === 'results') {
        elements.resultsView.classList.add('active');
    }
}

// 初始化設置
function initSettings() {
    elements.closeSettingsBtn.addEventListener('click', () => {
        elements.settingsModal.classList.remove('active');
    });

    elements.saveSettingsBtn.addEventListener('click', () => {
        state.settings.ocrEngine = elements.ocrEngine.value;
        state.settings.ocrWorkers = parseInt(elements.ocrWorkers.value);
        state.settings.matchThreshold = parseFloat(elements.matchThreshold.value);
        elements.settingsModal.classList.remove('active');
    });

    elements.matchThreshold.addEventListener('input', (e) => {
        elements.thresholdValue.textContent = e.target.value;
    });

    // 點擊模態外部關閉
    elements.settingsModal.addEventListener('click', (e) => {
        if (e.target === elements.settingsModal) {
            elements.settingsModal.classList.remove('active');
        }
    });
}

// HTML 轉義
function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

// 暴露到全局（供 onclick 使用）
window.removeFile = removeFile;
