/**
 * Python学习冒险系统 - 主要JavaScript文件
 */

// 全局变量
let progressData = null;

// DOM加载完成后初始化
document.addEventListener('DOMContentLoaded', function() {
    initializeApp();
});

/**
 * 初始化应用
 */
function initializeApp() {
    // 加载进度数据
    loadProgressData();
    
    // 设置事件监听器
    setupEventListeners();
    
    // 检查是否有自动保存的代码
    checkAutoSavedCode();
    
    console.log('🚀 Python学习冒险系统已初始化');
}

/**
 * 设置事件监听器
 */
function setupEventListeners() {
    // 模态框关闭事件
    setupModalEvents();
    
    // 键盘快捷键
    setupKeyboardShortcuts();
}

/**
 * 设置模态框事件
 */
function setupModalEvents() {
    // 点击模态框外部关闭
    window.onclick = function(event) {
        const modals = document.querySelectorAll('.modal');
        modals.forEach(modal => {
            if (event.target === modal) {
                modal.style.display = 'none';
            }
        });
    };
    
    // ESC键关闭模态框
    document.addEventListener('keydown', function(event) {
        if (event.key === 'Escape') {
            hideAllModals();
        }
    });
}

/**
 * 设置键盘快捷键
 */
function setupKeyboardShortcuts() {
    document.addEventListener('keydown', function(event) {
        // Ctrl+Enter 或 Cmd+Enter 运行代码
        if ((event.ctrlKey || event.metaKey) && event.key === 'Enter') {
            event.preventDefault();
            if (typeof runCode === 'function') {
                runCode();
            }
        }
        
        // Ctrl+S 或 Cmd+S 保存代码 (阻止浏览器保存)
        if ((event.ctrlKey || event.metaKey) && event.key === 's') {
            event.preventDefault();
            if (typeof editor !== 'undefined' && editor) {
                saveCodeToLocal();
                showNotification('代码已保存到本地', 'success');
            }
        }
    });
}

/**
 * 加载进度数据
 */
async function loadProgressData() {
    try {
        const response = await fetch('/api/progress');
        progressData = await response.json();
        
        // 更新页面中的进度显示
        updateProgressDisplay();
        
    } catch (error) {
        console.error('加载进度数据失败:', error);
    }
}

/**
 * 更新进度显示
 */
function updateProgressDisplay() {
    if (!progressData) return;
    
    // 更新导航栏中的进度信息
    updateNavbarProgress();
    
    // 更新页面中的统计数据
    updateStatsDisplay();
}

/**
 * 更新导航栏进度
 */
function updateNavbarProgress() {
    // 可以在导航栏添加进度指示器
    const progressIndicator = document.querySelector('.nav-progress');
    if (progressIndicator && progressData) {
        const totalChallenges = 5; // 从配置获取
        const completed = progressData.global_stats.total_challenges_completed || 0;
        const percentage = Math.round((completed / totalChallenges) * 100);
        
        progressIndicator.innerHTML = `📊 ${percentage}%`;
    }
}

/**
 * 更新统计显示
 */
function updateStatsDisplay() {
    const statElements = {
        'total-points': progressData?.global_stats?.total_points || 0,
        'total-badges': progressData?.global_stats?.total_badges || 0,
        'current-streak': progressData?.profile?.current_streak || 0,
        'total-completed': progressData?.global_stats?.total_challenges_completed || 0
    };
    
    Object.entries(statElements).forEach(([id, value]) => {
        const element = document.getElementById(id);
        if (element) {
            element.textContent = value;
        }
    });
}

/**
 * 显示进度弹窗
 */
async function showProgress() {
    const modal = document.getElementById('progressModal');
    const content = document.getElementById('progressContent');
    
    if (!modal || !content) return;
    
    // 显示加载状态
    content.innerHTML = '<div class="loading">加载中...</div>';
    modal.style.display = 'block';
    
    try {
        // 重新获取最新进度数据
        await loadProgressData();
        
        // 生成进度HTML
        const progressHTML = generateProgressHTML();
        content.innerHTML = progressHTML;
        
    } catch (error) {
        content.innerHTML = '<div class="error">加载进度失败，请重试</div>';
        console.error('显示进度失败:', error);
    }
}

/**
 * 生成进度HTML
 */
function generateProgressHTML() {
    if (!progressData) return '<div class="error">无进度数据</div>';
    
    const stats = progressData.global_stats;
    const profile = progressData.profile;
    
    return `
        <div class="progress-summary">
            <h3>📊 学习统计</h3>
            <div class="stats-grid">
                <div class="stat-item">
                    <div class="stat-number">${stats.total_challenges_completed || 0}</div>
                    <div class="stat-label">完成挑战</div>
                </div>
                <div class="stat-item">
                    <div class="stat-number">${stats.total_points || 0}</div>
                    <div class="stat-label">总积分</div>
                </div>
                <div class="stat-item">
                    <div class="stat-number">${stats.total_badges || 0}</div>
                    <div class="stat-label">获得徽章</div>
                </div>
                <div class="stat-item">
                    <div class="stat-number">${profile.current_streak || 0}</div>
                    <div class="stat-label">连续天数</div>
                </div>
            </div>
        </div>
        
        <div class="scenarios-progress">
            <h3>🗺️ 场景进度</h3>
            ${generateScenariosProgressHTML()}
        </div>
    `;
}

/**
 * 生成场景进度HTML
 */
function generateScenariosProgressHTML() {
    if (!progressData.scenarios) return '<div>暂无场景数据</div>';
    
    return Object.entries(progressData.scenarios).map(([scenarioId, scenario]) => {
        const progress = Math.round(scenario.progress * 100);
        const badges = scenario.badges_earned || [];
        
        return `
            <div class="scenario-progress-item">
                <div class="scenario-info">
                    <h4>${getScenarioTitle(scenarioId)}</h4>
                    <div class="progress-bar">
                        <div class="progress-fill" style="width: ${progress}%"></div>
                    </div>
                    <div class="progress-text">${progress}% 完成</div>
                </div>
                <div class="scenario-badges">
                    ${badges.map(badge => `<span class="badge-mini">🏆 ${badge}</span>`).join('')}
                </div>
            </div>
        `;
    }).join('');
}

/**
 * 获取场景标题
 */
function getScenarioTitle(scenarioId) {
    const titles = {
        'data_detective': '🔍 数据侦探',
        'automation_assistant': '🤖 自动化助手',
        'web_explorer': '🌐 网络探险家',
        'creative_artist': '🎨 创作工匠',
        'game_designer': '🎲 游戏设计师'
    };
    return titles[scenarioId] || scenarioId;
}

/**
 * 隐藏进度弹窗
 */
function hideProgress() {
    const modal = document.getElementById('progressModal');
    if (modal) {
        modal.style.display = 'none';
    }
}

/**
 * 显示成就弹窗
 */
function showAchievement(achievements) {
    if (!achievements || achievements.length === 0) return;
    
    const modal = document.getElementById('achievementModal');
    const content = document.getElementById('achievementContent');
    
    if (!modal || !content) return;
    
    const achievementHTML = achievements.map(achievement => `
        <div class="achievement-item">
            <div class="achievement-icon">🏆</div>
            <div class="achievement-info">
                <h3>${achievement.name}</h3>
                <p>${achievement.description}</p>
            </div>
        </div>
    `).join('');
    
    content.innerHTML = achievementHTML;
    modal.style.display = 'block';
    
    // 添加庆祝动画效果
    setTimeout(() => {
        content.classList.add('celebration');
    }, 100);
}

/**
 * 隐藏成就弹窗
 */
function hideAchievement() {
    const modal = document.getElementById('achievementModal');
    if (modal) {
        modal.style.display = 'none';
    }
}

/**
 * 隐藏所有模态框
 */
function hideAllModals() {
    const modals = document.querySelectorAll('.modal');
    modals.forEach(modal => {
        modal.style.display = 'none';
    });
}

/**
 * 显示通知
 */
function showNotification(message, type = 'info', duration = 3000) {
    // 创建通知元素
    const notification = document.createElement('div');
    notification.className = `notification notification-${type}`;
    notification.innerHTML = `
        <div class="notification-content">
            <span class="notification-message">${message}</span>
            <button class="notification-close" onclick="this.parentElement.parentElement.remove()">×</button>
        </div>
    `;
    
    // 添加到页面
    document.body.appendChild(notification);
    
    // 显示动画
    setTimeout(() => {
        notification.classList.add('show');
    }, 10);
    
    // 自动隐藏
    setTimeout(() => {
        notification.classList.remove('show');
        setTimeout(() => {
            if (notification.parentElement) {
                notification.remove();
            }
        }, 300);
    }, duration);
}

/**
 * 检查自动保存的代码
 */
function checkAutoSavedCode() {
    // 如果在挑战页面，检查是否有保存的代码
    const pathParts = window.location.pathname.split('/');
    if (pathParts[1] === 'challenge') {
        const scenarioId = pathParts[2];
        const challengeId = pathParts[3];
        const savedCode = localStorage.getItem(`code_${scenarioId}_${challengeId}`);
        
        if (savedCode && savedCode.trim()) {
            showNotification('发现自动保存的代码', 'info');
        }
    }
}

/**
 * 保存代码到本地存储
 */
function saveCodeToLocal() {
    if (typeof editor === 'undefined' || !editor) return;
    
    const pathParts = window.location.pathname.split('/');
    if (pathParts[1] === 'challenge') {
        const scenarioId = pathParts[2];
        const challengeId = pathParts[3];
        const code = editor.getValue();
        
        localStorage.setItem(`code_${scenarioId}_${challengeId}`, code);
        localStorage.setItem(`code_${scenarioId}_${challengeId}_timestamp`, new Date().toISOString());
    }
}

/**
 * 格式化时间
 */
function formatTime(seconds) {
    if (seconds < 60) {
        return `${seconds.toFixed(1)}秒`;
    } else if (seconds < 3600) {
        const minutes = Math.floor(seconds / 60);
        const remainingSeconds = Math.floor(seconds % 60);
        return `${minutes}分${remainingSeconds}秒`;
    } else {
        const hours = Math.floor(seconds / 3600);
        const minutes = Math.floor((seconds % 3600) / 60);
        return `${hours}小时${minutes}分钟`;
    }
}

/**
 * 格式化日期
 */
function formatDate(dateString) {
    const date = new Date(dateString);
    const now = new Date();
    const diffTime = Math.abs(now - date);
    const diffDays = Math.ceil(diffTime / (1000 * 60 * 60 * 24));
    
    if (diffDays === 1) {
        return '今天';
    } else if (diffDays === 2) {
        return '昨天';
    } else if (diffDays <= 7) {
        return `${diffDays}天前`;
    } else {
        return date.toLocaleDateString('zh-CN');
    }
}

/**
 * 获取学习建议
 */
function getLearningTip() {
    const tips = [
        '💡 每天坚持编程15分钟，比一周突击5小时更有效！',
        '🎯 遇到困难时，先尝试自己思考，再看提示。',
        '🔄 重复练习是掌握编程的关键，不要怕重做题目。',
        '📚 学会阅读错误信息，它们是最好的老师。',
        '🤝 编程是一门实践的艺术，多动手少背书。',
        '🚀 每完成一个挑战都是进步，为自己的成长感到骄傲！',
        '🧩 复杂问题都是由简单问题组成的，学会分解思考。',
        '⚡ 好的变量命名胜过一堆注释。'
    ];
    
    return tips[Math.floor(Math.random() * tips.length)];
}

/**
 * 页面离开前保存数据
 */
window.addEventListener('beforeunload', function() {
    saveCodeToLocal();
});

/**
 * 页面可见性变化时的处理
 */
document.addEventListener('visibilitychange', function() {
    if (document.visibilityState === 'hidden') {
        saveCodeToLocal();
    } else if (document.visibilityState === 'visible') {
        // 页面重新可见时，检查是否需要刷新数据
        loadProgressData();
    }
});

// 导出供其他脚本使用的函数
window.PythonLearning = {
    showProgress,
    hideProgress,
    showAchievement,
    hideAchievement,
    showNotification,
    formatTime,
    formatDate,
    getLearningTip,
    loadProgressData
};