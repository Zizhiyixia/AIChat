/**
 * MoE智能问答系统 - 前端交互脚本
 * 现代化JavaScript实现，支持ES6+特性
 */

class MoEChatApp {
    constructor() {
        this.currentImage = null;
        this.isLoading = false;
        this.messageHistory = [];
        
        this.init();
    }

    /**
     * 初始化应用
     */
    init() {
        this.setupEventListeners();
        this.checkModelStatus();
        this.loadMessageHistory();
        this.setupPerformanceOptimizations();
        this.initializeMobileLayout();
        
        // 添加欢迎消息
        if (this.messageHistory.length === 0) {
            this.addWelcomeMessage();
        }
    }

    /**
     * 设置事件监听器
     */
    setupEventListeners() {
        const textInput = document.getElementById('textInput');
        const imageInput = document.getElementById('imageInput');
        const sendButton = document.getElementById('sendButton');
        const mobileMenuBtn = document.getElementById('mobileMenuBtn');
        const logoutBtn = document.getElementById('logoutBtn');

        // 回车发送消息
        textInput.addEventListener('keydown', (e) => {
            if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault();
                this.sendMessage();
            }
        });

        // 自动调整文本框高度
        textInput.addEventListener('input', (e) => {
            this.autoResizeTextarea(e.target);
        });

        // 图片选择
        imageInput.addEventListener('change', (e) => {
            const file = e.target.files[0];
            if (file) {
                this.handleImageUpload(file);
            }
        });

        // 发送按钮点击
        sendButton.addEventListener('click', () => {
            this.sendMessage();
        });

        // 移动端菜单切换
        if (mobileMenuBtn) {
            mobileMenuBtn.addEventListener('click', () => {
                this.toggleMobileMenu();
            });
        }

        // 登出按钮
        if (logoutBtn) {
            logoutBtn.addEventListener('click', () => {
                this.logout();
            });
        }

        // 拖拽上传图片
        this.setupDragAndDrop();
        
        // 触摸事件优化
        this.setupTouchEvents();
        
        // 窗口大小变化处理
        window.addEventListener('resize', () => {
            this.handleWindowResize();
        });
    }

    /**
     * 自动调整文本框高度
     */
    autoResizeTextarea(textarea) {
        textarea.style.height = 'auto';
        const newHeight = Math.min(textarea.scrollHeight, 120);
        textarea.style.height = newHeight + 'px';
    }

    /**
     * 设置拖拽上传功能
     */
    setupDragAndDrop() {
        const chatArea = document.querySelector('.chat-area');
        
        ['dragenter', 'dragover', 'dragleave', 'drop'].forEach(eventName => {
            chatArea.addEventListener(eventName, this.preventDefaults, false);
        });

        ['dragenter', 'dragover'].forEach(eventName => {
            chatArea.addEventListener(eventName, () => {
                chatArea.classList.add('drag-over');
            }, false);
        });

        ['dragleave', 'drop'].forEach(eventName => {
            chatArea.addEventListener(eventName, () => {
                chatArea.classList.remove('drag-over');
            }, false);
        });

        chatArea.addEventListener('drop', (e) => {
            const dt = e.dataTransfer;
            const files = dt.files;
            
            if (files.length > 0) {
                const file = files[0];
                if (file.type.startsWith('image/')) {
                    this.handleImageUpload(file);
                } else {
                    this.showError('请选择有效的图像文件');
                }
            }
        }, false);
    }

    preventDefaults(e) {
        e.preventDefault();
        e.stopPropagation();
    }

    /**
     * 切换移动端菜单
     */
    toggleMobileMenu() {
        const sidebar = document.querySelector('.sidebar');
        const menuBtn = document.getElementById('mobileMenuBtn');
        
        if (sidebar && menuBtn) {
            sidebar.classList.toggle('show');
            menuBtn.classList.toggle('active');
        }
    }

    /**
     * 用户登出
     */
    async logout() {
        try {
            const token = localStorage.getItem('access_token');
            if (token) {
                // 调用登出API
                await fetch('/api/auth/logout', {
                    method: 'POST',
                    headers: {
                        'Authorization': `Bearer ${token}`
                    }
                });
            }
        } catch (error) {
            console.error('登出请求失败:', error);
        } finally {
            // 清除本地存储的token
            localStorage.removeItem('access_token');
            // 跳转到登录页面
            window.location.href = '/login';
        }
    }

    /**
     * 设置触摸事件优化
     */
    setupTouchEvents() {
        // 防止双击缩放
        let lastTouchEnd = 0;
        document.addEventListener('touchend', (e) => {
            const now = (new Date()).getTime();
            if (now - lastTouchEnd <= 300) {
                e.preventDefault();
            }
            lastTouchEnd = now;
        }, false);

        // 优化触摸反馈
        const touchElements = document.querySelectorAll('button, .file-input-button, .send-button');
        touchElements.forEach(element => {
            element.addEventListener('touchstart', () => {
                element.style.transform = 'scale(0.95)';
            });
            
            element.addEventListener('touchend', () => {
                element.style.transform = '';
            });
            
            element.addEventListener('touchcancel', () => {
                element.style.transform = '';
            });
        });

        // 滑动关闭侧边栏
        let startX = 0;
        let startY = 0;
        
        document.addEventListener('touchstart', (e) => {
            startX = e.touches[0].clientX;
            startY = e.touches[0].clientY;
        });
        
        document.addEventListener('touchmove', (e) => {
            if (!startX || !startY) return;
            
            const diffX = startX - e.touches[0].clientX;
            const diffY = startY - e.touches[0].clientY;
            
            // 如果是水平滑动且侧边栏打开
            if (Math.abs(diffX) > Math.abs(diffY) && Math.abs(diffX) > 50) {
                const sidebar = document.querySelector('.sidebar');
                if (sidebar && sidebar.classList.contains('show')) {
                    this.toggleMobileMenu();
                }
            }
            
            startX = 0;
            startY = 0;
        });
    }

    /**
     * 设置性能优化
     */
    setupPerformanceOptimizations() {
        // 图片懒加载
        this.setupLazyLoading();
        
        // 防抖滚动事件
        this.setupScrollOptimization();
        
        // 内存管理
        this.setupMemoryManagement();
    }

    /**
     * 设置图片懒加载
     */
    setupLazyLoading() {
        if ('IntersectionObserver' in window) {
            const imageObserver = new IntersectionObserver((entries, observer) => {
                entries.forEach(entry => {
                    if (entry.isIntersecting) {
                        const img = entry.target;
                        if (img.dataset.src) {
                            img.src = img.dataset.src;
                            img.removeAttribute('data-src');
                            observer.unobserve(img);
                        }
                    }
                });
            });

            // 观察所有图片
            document.querySelectorAll('img[data-src]').forEach(img => {
                imageObserver.observe(img);
            });
        }
    }

    /**
     * 设置滚动优化
     */
    setupScrollOptimization() {
        let scrollTimeout;
        const chatMessages = document.getElementById('chatMessages');
        
        if (chatMessages) {
            chatMessages.addEventListener('scroll', () => {
                clearTimeout(scrollTimeout);
                scrollTimeout = setTimeout(() => {
                    // 滚动停止后的处理
                    this.handleScrollEnd();
                }, 150);
            });
        }
    }

    /**
     * 处理滚动结束
     */
    handleScrollEnd() {
        // 可以在这里添加滚动结束后的逻辑
        // 比如隐藏/显示某些元素
    }

    /**
     * 设置内存管理
     */
    setupMemoryManagement() {
        // 定期清理不需要的DOM元素
        setInterval(() => {
            this.cleanupDOM();
        }, 30000); // 每30秒清理一次
    }

    /**
     * 清理DOM
     */
    cleanupDOM() {
        // 清理过期的通知消息
        const notifications = document.querySelectorAll('.error-message, .success-message');
        notifications.forEach(notification => {
            if (notification.parentNode) {
                notification.remove();
            }
        });
    }

    /**
     * 初始化移动端布局
     */
    initializeMobileLayout() {
        // 检查是否为移动端
        const isMobile = window.innerWidth <= 768;
        
        if (isMobile) {
            // 确保侧边栏在移动端默认隐藏
            const sidebar = document.querySelector('.sidebar');
            const menuBtn = document.getElementById('mobileMenuBtn');
            
            if (sidebar && menuBtn) {
                sidebar.classList.remove('show');
                menuBtn.classList.remove('active');
            }
        }
    }

    /**
     * 处理窗口大小变化
     */
    handleWindowResize() {
        const isMobile = window.innerWidth <= 768;
        const sidebar = document.querySelector('.sidebar');
        const menuBtn = document.getElementById('mobileMenuBtn');
        
        if (isMobile) {
            // 切换到移动端模式
            if (sidebar && menuBtn) {
                sidebar.classList.remove('show');
                menuBtn.classList.remove('active');
            }
        } else {
            // 切换到桌面端模式
            if (sidebar && menuBtn) {
                sidebar.classList.remove('show');
                menuBtn.classList.remove('active');
            }
        }
    }

    /**
     * 检查模型状态
     */
    async checkModelStatus() {
        try {
            const response = await fetch('/api/status');
            const data = await response.json();
            
            this.updateModelStatus('textModelStatus', data.text_model_available);
            this.updateModelStatus('visionModelStatus', data.vision_model_available);
        } catch (error) {
            console.error('检查模型状态失败:', error);
            this.updateModelStatus('textModelStatus', false);
            this.updateModelStatus('visionModelStatus', false);
        }
    }

    /**
     * 更新模型状态指示器
     */
    updateModelStatus(elementId, isOnline) {
        const statusElement = document.getElementById(elementId);
        if (statusElement) {
            statusElement.className = isOnline ? 'status-indicator' : 'status-indicator offline';
        }
    }

    /**
     * 处理图片上传
     */
    handleImageUpload(file) {
        // 验证文件类型
        if (!file.type.startsWith('image/')) {
            this.showError('请选择有效的图像文件');
            return;
        }

        // 验证文件大小 (10MB)
        if (file.size > 10 * 1024 * 1024) {
            this.showError('图像文件过大，请选择小于10MB的文件');
            return;
        }

        const reader = new FileReader();
        reader.onload = (e) => {
            this.currentImage = e.target.result;
            this.showSuccess('图像已上传，可以发送问题了');
            this.updateImagePreview(e.target.result);
        };
        reader.readAsDataURL(file);
    }

    /**
     * 更新图片预览
     */
    updateImagePreview(imageData) {
        // 在输入区域显示图片预览
        const inputArea = document.querySelector('.input-area');
        let preview = inputArea.querySelector('.image-preview');
        
        if (!preview) {
            preview = document.createElement('div');
            preview.className = 'image-preview-container';
            preview.innerHTML = `
                <div class="image-preview-item">
                    <img src="${imageData}" alt="预览图片" class="image-preview">
                    <button class="remove-image-btn" onclick="app.removeImage()">×</button>
                </div>
            `;
            inputArea.insertBefore(preview, inputArea.firstChild);
        } else {
            preview.querySelector('img').src = imageData;
        }
    }

    /**
     * 移除图片
     */
    removeImage() {
        this.currentImage = null;
        const preview = document.querySelector('.image-preview-container');
        if (preview) {
            preview.remove();
        }
        document.getElementById('imageInput').value = '';
    }

    /**
     * 发送消息
     */
    async sendMessage() {
        const textInput = document.getElementById('textInput');
        const message = textInput.value.trim();
        
        if (!message && !this.currentImage) {
            this.showError('请输入问题或上传图片');
            return;
        }

        if (this.isLoading) {
            return;
        }

        // 保存当前图像数据
        const imageToSend = this.currentImage;

        // 显示用户消息
        if (message || imageToSend) {
            this.addMessage('user', message, imageToSend);
        }

        // 清空输入
        this.clearInput();

        // 显示加载状态
        this.setLoading(true);

        try {
            const response = await this.sendToAPI(message, imageToSend);
            const data = await response.json();
            
            this.setLoading(false);
            
            if (data.success) {
                this.addMessage('assistant', data.response, null, data.model_used);
            } else {
                this.showError(data.error || '请求失败');
            }
        } catch (error) {
            this.setLoading(false);
            this.showError('网络错误: ' + error.message);
        }
    }

    /**
     * 发送API请求
     */
    async sendToAPI(message, image) {
        const formData = new FormData();
        
        if (message) {
            formData.append('message', message);
        }
        
        if (image) {
            // 将base64数据转换为Blob
            const byteCharacters = atob(image.split(',')[1]);
            const byteNumbers = new Array(byteCharacters.length);
            for (let i = 0; i < byteCharacters.length; i++) {
                byteNumbers[i] = byteCharacters.charCodeAt(i);
            }
            const byteArray = new Uint8Array(byteNumbers);
            const blob = new Blob([byteArray], {type: 'image/jpeg'});
            formData.append('image', blob, 'image.jpg');
        }

        const token = localStorage.getItem('access_token');
        const headers = {};
        if (token) {
            headers['Authorization'] = `Bearer ${token}`;
        }

        return fetch('/api/chat', {
            method: 'POST',
            headers: headers,
            body: formData
        });
    }

    /**
     * 清空输入
     */
    clearInput() {
        const textInput = document.getElementById('textInput');
        textInput.value = '';
        textInput.style.height = 'auto';
        this.currentImage = null;
        document.getElementById('imageInput').value = '';
        this.removeImage();
    }

    /**
     * 设置加载状态
     */
    setLoading(show) {
        this.isLoading = show;
        const loading = document.getElementById('loading');
        const sendButton = document.getElementById('sendButton');
        
        if (show) {
            loading.classList.add('show');
            sendButton.disabled = true;
            sendButton.innerHTML = '发送中...';
        } else {
            loading.classList.remove('show');
            sendButton.disabled = false;
            sendButton.innerHTML = '发送';
        }
    }

    /**
     * 添加消息到聊天区域
     */
    addMessage(type, text, image = null, modelUsed = null) {
        const chatMessages = document.getElementById('chatMessages');
        const messageDiv = document.createElement('div');
        messageDiv.className = `message ${type}`;

        const contentDiv = document.createElement('div');
        contentDiv.className = 'message-content';

        const headerDiv = document.createElement('div');
        headerDiv.className = 'message-header';
        headerDiv.textContent = type === 'user' ? '您' : (modelUsed ? `AI助手 (${modelUsed})` : 'AI助手');

        const textDiv = document.createElement('div');
        textDiv.className = 'message-text';
        textDiv.textContent = text;

        contentDiv.appendChild(headerDiv);
        contentDiv.appendChild(textDiv);

        if (image && type === 'user') {
            const img = document.createElement('img');
            img.src = image;
            img.className = 'image-preview';
            img.onclick = () => this.showImageModal(image);
            contentDiv.appendChild(img);
        }

        messageDiv.appendChild(contentDiv);
        chatMessages.appendChild(messageDiv);

        // 滚动到底部
        this.scrollToBottom();

        // 保存到历史记录
        this.saveMessage(type, text, image, modelUsed);
    }

    /**
     * 显示图片模态框
     */
    showImageModal(imageSrc) {
        const modal = document.createElement('div');
        modal.className = 'image-modal';
        modal.innerHTML = `
            <div class="modal-content">
                <span class="close-modal">&times;</span>
                <img src="${imageSrc}" alt="查看图片">
            </div>
        `;
        
        document.body.appendChild(modal);
        
        // 关闭模态框
        modal.querySelector('.close-modal').onclick = () => modal.remove();
        modal.onclick = (e) => {
            if (e.target === modal) modal.remove();
        };
    }

    /**
     * 滚动到底部
     */
    scrollToBottom() {
        const chatMessages = document.getElementById('chatMessages');
        chatMessages.scrollTop = chatMessages.scrollHeight;
    }

    /**
     * 显示错误消息
     */
    showError(message) {
        this.showNotification(message, 'error');
    }

    /**
     * 显示成功消息
     */
    showSuccess(message) {
        this.showNotification(message, 'success');
    }

    /**
     * 显示通知消息
     */
    showNotification(message, type) {
        const chatMessages = document.getElementById('chatMessages');
        const notificationDiv = document.createElement('div');
        notificationDiv.className = `${type}-message`;
        notificationDiv.textContent = message;
        
        chatMessages.appendChild(notificationDiv);
        this.scrollToBottom();
        
        // 3秒后自动移除
        setTimeout(() => {
            if (notificationDiv.parentNode) {
                notificationDiv.remove();
            }
        }, 3000);
    }

    /**
     * 添加欢迎消息
     */
    addWelcomeMessage() {
        const welcomeText = `欢迎使用MoE智能问答系统！我可以帮您处理文本问题和图像分析。

💡 使用提示：
• 发送文本消息进行问答
• 上传图片进行图像分析
• 拖拽图片到聊天区域快速上传
• 系统会自动选择最适合的专家模型

🚀 开始您的智能对话之旅吧！`;

        this.addMessage('assistant', welcomeText);
    }

    /**
     * 保存消息到历史记录
     */
    saveMessage(type, text, image, modelUsed) {
        const message = {
            type,
            text,
            image,
            modelUsed,
            timestamp: new Date().toISOString()
        };
        
        this.messageHistory.push(message);
        
        // 限制历史记录数量
        if (this.messageHistory.length > 100) {
            this.messageHistory = this.messageHistory.slice(-100);
        }
        
        // 保存到本地存储
        localStorage.setItem('moe_chat_history', JSON.stringify(this.messageHistory));
    }

    /**
     * 加载消息历史记录
     */
    loadMessageHistory() {
        try {
            const saved = localStorage.getItem('moe_chat_history');
            if (saved) {
                this.messageHistory = JSON.parse(saved);
                this.renderMessageHistory();
            }
        } catch (error) {
            console.error('加载历史记录失败:', error);
            this.messageHistory = [];
        }
    }

    /**
     * 渲染消息历史记录
     */
    renderMessageHistory() {
        const chatMessages = document.getElementById('chatMessages');
        chatMessages.innerHTML = '';
        
        this.messageHistory.forEach(msg => {
            this.addMessage(msg.type, msg.text, msg.image, msg.modelUsed);
        });
    }

    /**
     * 清空聊天记录
     */
    clearChatHistory() {
        this.messageHistory = [];
        localStorage.removeItem('moe_chat_history');
        document.getElementById('chatMessages').innerHTML = '';
        this.addWelcomeMessage();
    }

    /**
     * 导出聊天记录
     */
    exportChatHistory() {
        const dataStr = JSON.stringify(this.messageHistory, null, 2);
        const dataBlob = new Blob([dataStr], {type: 'application/json'});
        const url = URL.createObjectURL(dataBlob);
        
        const link = document.createElement('a');
        link.href = url;
        link.download = `moe_chat_history_${new Date().toISOString().split('T')[0]}.json`;
        link.click();
        
        URL.revokeObjectURL(url);
    }
}

// 全局应用实例
let app;

// 页面加载完成后初始化应用
document.addEventListener('DOMContentLoaded', () => {
    app = new MoEChatApp();
});

// 添加一些额外的CSS样式用于新功能
const additionalStyles = `
    .drag-over {
        background-color: rgba(99, 102, 241, 0.1) !important;
        border: 2px dashed var(--primary-color) !important;
    }
    
    .image-preview-container {
        margin-bottom: 1rem;
        position: relative;
    }
    
    .image-preview-item {
        position: relative;
        display: inline-block;
    }
    
    .remove-image-btn {
        position: absolute;
        top: -8px;
        right: -8px;
        background: var(--error-color);
        color: white;
        border: none;
        border-radius: 50%;
        width: 24px;
        height: 24px;
        cursor: pointer;
        font-size: 16px;
        line-height: 1;
        display: flex;
        align-items: center;
        justify-content: center;
        box-shadow: var(--shadow-md);
        transition: var(--transition-fast);
    }
    
    .remove-image-btn:hover {
        background: #dc2626;
        transform: scale(1.1);
    }
    
    .image-modal {
        position: fixed;
        top: 0;
        left: 0;
        width: 100%;
        height: 100%;
        background: rgba(0, 0, 0, 0.8);
        display: flex;
        align-items: center;
        justify-content: center;
        z-index: 1000;
        animation: fadeIn 0.3s ease-out;
    }
    
    .modal-content {
        position: relative;
        max-width: 90%;
        max-height: 90%;
    }
    
    .modal-content img {
        max-width: 100%;
        max-height: 100%;
        border-radius: var(--radius-lg);
        box-shadow: var(--shadow-xl);
    }
    
    .close-modal {
        position: absolute;
        top: -40px;
        right: 0;
        color: white;
        font-size: 30px;
        cursor: pointer;
        background: rgba(0, 0, 0, 0.5);
        border-radius: 50%;
        width: 40px;
        height: 40px;
        display: flex;
        align-items: center;
        justify-content: center;
        transition: var(--transition-fast);
    }
    
    .close-modal:hover {
        background: rgba(0, 0, 0, 0.8);
    }
`;

// 动态添加样式
const styleSheet = document.createElement('style');
styleSheet.textContent = additionalStyles;
document.head.appendChild(styleSheet);
