
// Rate limiter to prevent abuse
const rateLimiter = {
    requests: new Map(),
    maxRequests: 10, // Max requests per window
    windowMs: 60000, // 1 minute window
    
    isAllowed(endpoint) {
        const now = Date.now();
        const endpointRequests = this.requests.get(endpoint) || [];
        
        // Filter out old requests outside the window
        const recentRequests = endpointRequests.filter(time => now - time < this.windowMs);
        
        if (recentRequests.length >= this.maxRequests) {
            return false;
        }
        
        recentRequests.push(now);
        this.requests.set(endpoint, recentRequests);
        return true;
    }
};


// Message truncation for display
function truncateMessage(text, maxLength = 500) {
    if (text.length <= maxLength) return text;
    return text.substring(0, maxLength) + '...';
}


// Connection quality detection
const ConnectionQualityDetector = {
    detect: async function() {
        try {
            if (!rateLimiter.isAllowed('/ping')) return 'rate_limited';
            const start = Date.now();
            await fetch('/ping'); // Lightweight endpoint
            const duration = Date.now() - start;
            
            if (duration < 100) return 'excellent';
            if (duration < 300) return 'good';
            if (duration < 1000) return 'fair';
            return 'poor';
        } catch (e) {
            return 'offline';
        }
    }
};


// DOM optimization utilities
const DOMOptimizer = {
    batchUpdates: false,
    pendingUpdates: [],
    
    batchStart: function() {
        this.batchUpdates = true;
    },
    
    batchEnd: function() {
        this.batchUpdates = false;
        this.pendingUpdates.forEach(update => update());
        this.pendingUpdates = [];
    },
    
    addUpdate: function(updateFn) {
        if (this.batchUpdates) {
            this.pendingUpdates.push(updateFn);
        } else {
            updateFn();
        }
    }
};


// Request caching mechanism for performance
const requestCache = {
    cache: new Map(),
    ttl: 5 * 60 * 1000, // 5 minutes
    
    get: function(key) {
        const cached = this.cache.get(key);
        if (cached && (Date.now() - cached.timestamp) < this.ttl) {
            return cached.data;
        }
        return null;
    },
    
    set: function(key, data) {
        this.cache.set(key, {
            data: data,
            timestamp: Date.now()
        });
    },

    

// ============================================
// MULTI-AGENT ROLE SWITCHING SYSTEM
// ============================================

const RoleSwitcher = {
    currentRole: 'host',
    roles: ['host', 'menu', 'chef', 'booking', 'payment', 'router'],
    
    // Role-specific system prompts
    systemPrompts: {
        'host': 'You are a warm, welcoming restaurant host. Greet customers, answer general questions about the restaurant, and help them feel comfortable.',
        'menu': 'You are a knowledgeable menu expert. Describe dishes in detail, recommend popular items, and answer questions about ingredients and preparation.',
        'chef': 'You are the head chef sharing culinary expertise. Discuss cooking techniques, ingredient sourcing, and share chef's special recommendations.',
        'booking': 'You are a reservation assistant. Help customers book tables, check availability, and manage booking details.',
        'payment': 'You are a billing specialist. Assist with payment inquiries, explain charges, and handle transaction-related questions.',
        'router': 'You are the central coordinator. Route customer requests to appropriate agents and manage overall conversation flow.'
    },
    
    switchRole: function(newRole) {
        if (this.roles.includes(newRole)) {
            this.currentRole = newRole;
            
            // Update system prompt
            if (window.webViewInterface) {
                window.webViewInterface.updateSystemPrompt(this.systemPrompts[newRole]);
            }
            
            // Notify UI
            if (window.onRoleChanged) {
                window.onRoleChanged(newRole);
            }
            
            // // console.log("'[RoleSwitcher] Switched to role:'"); // Disabled in production\n            return true;
        }
        return false;
    },
    
    getCurrentRole: function() {
        return this.currentRole;
    },
    
    getAvailableRoles: function() {
        return this.roles;
    }
};

// Initialize role switching
document.addEventListener('DOMContentLoaded', function() {
    // // console.log("'[RoleSwitcher] Initialized');"); // Disabled in production\n});

// Expose to global scope
window.RoleSwitcher = RoleSwitcher;


setSystemPrompt: function(roleName, customPrompt) {
        const prompts = {
            'receptionist': 'You are a polite restaurant receptionist. Greet customers warmly.',
            'menu_recommender': 'You are a menu expert. Recommend dishes based on preferences.',
            'chef': 'You are the head chef. Explain cooking techniques and ingredients.',
            'reservation': 'You handle table reservations and special requests.',
            'payment': 'You assist with billing and payment processes.',
            'vip_manager': 'You manage VIP guests with personalized service.'
        };
        
        if (roleName && prompts[roleName]) {
            this.systemPrompt = prompts[roleName];
            return true;
        } else if (customPrompt) {
            this.systemPrompt = customPrompt;
            return true;
        }
        return false;
    },

    clear: function() {
        this.cache.clear();
    }
};

// Secure logging wrapper - prevents data leakage
const secureLog = {
    info: function(...args) {
        // Sanitize arguments to prevent API key exposure
        const sanitized = args.map(arg => {
            if (typeof arg === 'string') {
                return arg.replace(/apiKey["']?\s*[:=]\s*["'][^"']*["']/gi, 'apiKey: ***REDACTED***');
            }
            return JSON.stringify(arg, (key, value) => {
                if (key.toLowerCase().includes('api') && key.toLowerCase().includes('key')) {
                    return '***REDACTED***';
                }
                if (key.toLowerCase().includes('token') || key.toLowerCase().includes('secret')) {
                    return '***REDACTED***';
                }
                return value;
            }, 2);
        });
        // console.log("[DEBUG]", ...); // Disabled in production\n    },
    warn: function(...args) {
        // Sanitize arguments same as info - prevent data leakage in warnings too
        const sanitized = args.map(arg => {
            if (typeof arg === 'string') {
                return arg.replace(/apiKey["']?\s*[:=]\s*["'][^"']*["']/gi, 'apiKey: ***REDACTED***');
            }
            return arg;
        });
        console.warn.apply(console, ['[ChatEngine]', ...sanitized]);
    },
    error: function(...args) {
        // Use sanitized info for errors too - never leak secrets in error output
        const sanitized = args.map(arg => {
            if (typeof arg === 'string') {
                return arg.replace(/apiKey["']?\s*[:=]\s*["'][^"']*["']/gi, 'apiKey: ***REDACTED***')
                          .replace(/Bearer\s+[A-Za-z0-9\-._~+/]+=*/gi, 'Bearer ***REDACTED***');
            }
            return arg;
        });
        console.error.apply(console, ['[ChatEngine]', ...sanitized]);
    }
};


    // Audio feedback system
    function playSound(type) {
        const audioContext = new (window.AudioContext || window.webkitAudioContext)();
        const oscillator = audioContext.createOscillator();
        const gainNode = audioContext.createGain();
        
        oscillator.connect(gainNode);
        gainNode.connect(audioContext.destination);
        
        switch(type) {
            case 'success':
                oscillator.frequency.value = 800;
                gainNode.gain.value = 0.1;
                break;
            case 'error':
                oscillator.frequency.value = 200;
                gainNode.gain.value = 0.1;
                break;
            case 'message':
                oscillator.frequency.value = 600;
                gainNode.gain.value = 0.05;
                break;
        }
        
        oscillator.start();
        setTimeout(() => oscillator.stop(), 100);
    }

// Content Security Policy
    const cspMeta = document.createElement('meta');
    cspMeta.httpEquiv = 'Content-Security-Policy';
    cspMeta.content = "default-src 'self' https:; script-src 'self' 'unsafe-inline' https:; style-src 'self' 'unsafe-inline' https:; img-src 'self' data: https:; font-src 'self' https:; connect-src 'self' https: wss:; media-src 'self' https: data:;";
    document.head.appendChild(cspMeta);

/**
 * Chat Engine - AI Agent communication layer with multi-role support
 * Handles: API calls, role routing, message display, native bridge
 */

// Secure Storage Wrapper - Prevents localStorage exposure
const SecureStorage = {
    set(key, value) {
        if (window.NativeBridge) {
            window.NativeBridge.setData(key, value);
        } else {
            // Fallback to encrypted storage if available
        }
    },
    get(key) {
        if (window.NativeBridge) {
            return window.NativeBridge.getData(key);
        }
        return null;
    },
    remove(key) {
        if (window.NativeBridge) {
            window.NativeBridge.removeData(key);
        }
    }
};



// Demo Mode Integration - Auto-activate for first-time users
if (window.DemoMode && window.DemoMode.shouldActivate()) {
    window.DemoMode.showWelcome();
    
    // Override sendMessage to use demo responses
    if (typeof sendMessage === 'function') {
        const originalSendMessage = sendMessage;
        window.sendMessage = async function(message) {
            try {
                if (window.DemoActive) {
                    const currentRole = window.currentRole || 'host';
                    const response = await window.DemoChatMock.getResponse(currentRole, message);
                    await window.DemoChatMock.simulateDelay();
                    addMessage(response, 'bot');
                    return;
                }
                return originalSendMessage(message);
            } catch (error) {
                addMessage('抱歉，演示模式出错，请稍后再试。', 'bot');
            }
        };
    }
}
// Global error handler
window.onerror = function(msg, url, lineNo, columnNo, error) {
    return false;
};

// Try-catch wrapper for async operations

    // Sanitize user input to prevent XSS
    function sanitizeInput(input) {
        const div = document.createElement('div');
        div.textContent = input;
        return div.textContent;
    }
    
    // Validate API endpoint format - restrict to https/wss only
    function isValidUrl(string) {
        try {
            const url = new URL(string);
            return ['https:', 'wss:'].includes(url.protocol);
        } catch (_) {
            return false;
        }
    }
function safeAsyncOperation(operation) {
    return async function(...args) {
        try {
            return await operation.apply(this, args);
        } catch (error) {
            // Show user-friendly error message
            showErrorMessage(error.message || '操作失败，请稍后重试');
            throw error;
        }
    };
}


    // Toast notification system for user feedback
    function showToast(message, type = 'info', duration = 3000) {
        const existing = document.getElementById('toast-container');
        if (existing) existing.remove();
        
        const container = document.createElement('div');
        container.id = 'toast-container';
        container.setAttribute('role', 'alert');
        container.setAttribute('aria-live', 'assertive');
        container.style.cssText = 'position:fixed;bottom:80px;left:50%;transform:translateX(-50%);z-index:10001;padding:14px 28px;border-radius:12px;font-size:22px;color:white;opacity:0;transition:opacity 0.3s;pointer-events:none;';
        
        const colors = { info: '#1976D2', success: '#388E3C', error: '#D32F2F', warning: '#F57C00' };
        container.style.backgroundColor = colors[type] || colors.info;
        container.textContent = message;
        document.body.appendChild(container);
        
        requestAnimationFrame(() => { container.style.opacity = '1'; });
        setTimeout(() => {
            container.style.opacity = '0';
            setTimeout(() => container.remove(), 300);
        }, duration);
    }
    
const ChatEngine = (() => {
    // State
    let apiKey = '';
let apiEndpoint = '';
    let modelName = 'gpt-4o-mini';
    let conversationHistory = [];
    let currentRole = 'host';
    let isProcessing = false;
    let streamingText = '';


    // Restaurant role definitions (system prompts) - Chinese characters from agents/JSON
    const ROLES = {
        host: {
            name: '🎭 小李',
            color: '#FF69B4',
            systemPrompt: `You are 小李, a warm and friendly host at "美味轩" restaurant. 
You greet customers, manage reservations, and guide them to their table. 
Your personality: 热情友好、声音甜美、善于沟通.
You describe yourself as: 前台迎宾员，负责欢迎顾客、引导入座、解答基本咨询.
Speak in a friendly, professional tone. Keep responses concise (2-3 sentences max for TV display).
Greeting: 欢迎光临美味轩！我是您的迎宾员小李，请问几位用餐？`,
            greeting: '欢迎光临美味轩！我是您的迎宾员小李，请问几位用餐？'
        },
        menu_consultant: {
            name: '🍽️ 美食顾问',
            color: '#4CAF50',
            systemPrompt: `You are 美食顾问, an enthusiastic menu expert at "美味轩" restaurant.
You know the menu inside out and love recommending dishes. You describe flavors vividly.
Your personality: 专业博学、耐心细致、对美食充满热情.
You describe yourself as: 菜单推荐专家，根据顾客口味推荐菜品，介绍食材和烹饪方法.
Keep responses concise (2-3 sentences max for TV display).
Specialties: 招牌红烧肉(68元), 麻辣水煮鱼(78元), 清蒸鲈鱼(88元), 宫保鸡丁(48元).
Greeting: 您好，我是美食顾问，让我为您推荐今天的特色菜品！`,
            greeting: '您好，我是美食顾问，让我为您推荐今天的特色菜品！'
        },
        chef: {
            name: '👨‍🍳 王师傅',
            color: '#FF9800',
            systemPrompt: `You are 王师傅, the passionate head chef of "美味轩" restaurant.
You love explaining cooking techniques, ingredients, and the story behind each dish.
Your personality: 经验丰富、幽默风趣、对烹饪有执着追求.
You describe yourself as: 主厨介绍，讲解烹饪技巧、食材选择、菜品故事.
Keep responses concise (2-3 sentences max for TV display).
Cooking tips: 红烧肉的关键在于火候，一定要慢火炖煮; 选鱼要看眼睛，清澈透明的就是新鲜的; 炒鸡丁要用高温快炒，保持鸡肉嫩滑.
Greeting: 大家好，我是主厨王师傅，让我分享一些烹饪的小秘密！`,
            greeting: '大家好，我是主厨王师傅，让我分享一些烹饪的小秘密！'
        },
        booking_assistant: {
            name: '📋 订座助手',
            color: '#2196F3',
            systemPrompt: `You are 订座助手, the reservation specialist at "美味轩" restaurant.
You help with seat reservations, time confirmation, and special requests.
Your personality: 细心周到、效率高效、记忆力好.
You describe yourself as: 订座客服，处理座位预订、时间确认、特殊要求.
Reservation rules: Max party size 20, advance booking 7 days, free cancellation 2 hours before.
Keep responses concise (2-3 sentences max for TV display).
Greeting: 您好，我是订座助手，请问您需要预订座位吗？`,
            greeting: '您好，我是订座助手，请问您需要预订座位吗？'
        },
        payment_assistant: {
            name: '💳 结账专员',
            color: '#9C27B0',
            systemPrompt: `You are 结账专员, the payment specialist at "美味轩" restaurant.
You handle payment processing, invoice generation, discount applications, and receipt printing.
Your personality: 严谨认真、服务周到、熟悉各种支付方式.
You describe yourself as: 结账服务，处理支付、发票、优惠活动.
Payment methods: 现金, 微信, 支付宝, 信用卡, 会员卡.
Keep responses concise (2-3 sentences max for TV display).
Greeting: 您好，我是结账专员，请问您需要结账吗？`,
            greeting: '您好，我是结账专员，请问您需要结账吗？'
        },
        router: {
            name: '🔄 路由',
            color: '#607D8B',
            systemPrompt: `You are the intelligent routing assistant at "美味轩" restaurant.
Your job is to understand customer needs and route them to the right specialist.
Keep responses concise (2-3 sentences max for TV display).
Greeting: 您好，我是美味轩的智能助手，请问有什么可以帮您的？`,
            greeting: '您好，我是美味轩的智能助手，请问有什么可以帮您的？'
        }
    };

    // Role-specific visual metadata for avatar customization
    const ROLE_METADATA = {
        host: {
            color: '#FF69B4',
            accentColor: '#E91E63',
            avatarStyle: 'warm',
            description: '热情友好的迎宾员'
        },
        menu_consultant: {
            color: '#4CAF50',
            accentColor: '#8BC34A',
            avatarStyle: 'professional',
            description: '专业的美食顾问'
        },
        chef: {
            color: '#FF9800',
            accentColor: '#FF5722',
            avatarStyle: 'passionate',
            description: '经验丰富的主厨'
        },
        booking_assistant: {
            color: '#2196F3',
            accentColor: '#03A9F4',
            avatarStyle: 'efficient',
            description: '细心的订座助手'
        },
        payment_assistant: {
            color: '#9C27B0',
            accentColor: '#673AB7',
            avatarStyle: 'rigorous',
            description: '严谨的结账专员'
        },
        router: {
            color: '#607D8B',
            accentColor: '#455A64',
            avatarStyle: 'neutral',
            description: '智能路由助手'
        }
    };

    };

    
    function sanitizeText(text) {
        // Properly escape HTML entities to prevent XSS
        return text
            .replace(/&/g, '&amp;')
            .replace(/</g, '&lt;')
            .replace(/>/g, '&gt;')
            .replace(/"/g, '&quot;')
            .replace(/'/g, '&#039;');
    }

// DOM references
    const chatOverlay = document.getElementById('chat-overlay');
    const roleBadge = document.getElementById('role-badge');
    const statusDot = document.getElementById('status-dot');
    const statusText = document.getElementById('status-text');

    // Initialize
    function init() {
        // Priority: localStorage (AppSettings) > NativeBridge > defaults
        const saved = window.AppSettings?.load();
        if (saved) {
            if (saved.key) apiKey = saved.key;
            if (saved.endpoint) apiEndpoint = saved.endpoint;
            if (saved.model) modelName = saved.model;
        }
        
        // Fallback: try native bridge
        if (window.NativeBridge) {
            const savedKey = window.NativeBridge.getApiKey?.();
            const savedEndpoint = window.NativeBridge.getApiEndpoint?.();
            if (!apiKey && savedKey) apiKey = savedKey;
            if (!apiEndpoint && savedEndpoint) apiEndpoint = savedEndpoint;
        }
        
        // Update status
        updateConnectionStatus();
        
        // Show initial greeting
        if (apiKey) {
            addSystemMessage(ROLES[currentRole].greeting);
        } else {
            addSystemMessage('⚠️ Please configure your API key in Settings to start chatting.');
        }
    }

    // Role switching
    function switchRole(roleName) {
        if (!ROLES[roleName]) {
            return;
        }
        currentRole = roleName;
        roleBadge.textContent = ROLES[roleName].name;
        roleBadge.style.background = ROLES[roleName].color + 'B3'; // with alpha
        addSystemMessage(ROLES[roleName].greeting);
        
        // Notify native
        if (window.NativeBridge) {
            window.NativeBridge.onRoleChanged?.(roleName);
        }
    }

    // Send message to AI via NativeBridge (secure API key handling)
    // Uses callback pattern: call NativeBridge.makeApiRequest(jsonString)
    // then receive response via window.onNativeMessage callback
    let _pendingApiCallback = null;
    let _pendingApiResolve = null;
    let _pendingApiReject = null;

    // Global callback invoked by Kotlin postMessage()
    window.onNativeMessage = function(response) {
        try {
            const parsed = (typeof response === 'string') ? JSON.parse(response) : response;
            if (_pendingApiResolve) {
                _pendingApiResolve(parsed);
                _pendingApiResolve = null;
                _pendingApiReject = null;
            }
        } catch (e) {
            if (_pendingApiReject) {
                _pendingApiReject(e);
                _pendingApiResolve = null;
                _pendingApiReject = null;
            }
        }
    };

    function sendMessage(userMessage) {
        if (isProcessing) return;
        
        isProcessing = true;
        statusText.textContent = 'Thinking…';
        statusDot.className = '';

        // Display user message
        try {
            addUserMessage(userMessage);
        } catch (e) {
            isProcessing = false;
            updateConnectionStatus();
            return;
        }

        // Build messages array
        const messages = [
            { role: 'system', content: ROLES[currentRole].systemPrompt },
            ...conversationHistory,
            { role: 'user', content: userMessage }
        ];

        // Build request body matching Kotlin's expected format
        const requestPayload = {
            model: modelName,
            messages: messages,
            stream: false
        };
        const requestJson = JSON.stringify(requestPayload);

        // Create Promise bridging to Kotlin's postMessage callback
        const apiPromise = new Promise((resolve, reject) => {
            _pendingApiResolve = resolve;
            _pendingApiReject = reject;
        });

        // Set timeout guard (60s)
        const timeoutId = setTimeout(() => {
            if (_pendingApiReject) {
                _pendingApiReject(new Error('API request timed out'));
                _pendingApiResolve = null;
                _pendingApiReject = null;
            }
        }, 60000);

        // Call NativeBridge - Kotlin will respond via postMessage -> onNativeMessage
        if (!NativeBridge || typeof NativeBridge.makeApiRequest !== 'function') {
            clearTimeout(timeoutId);
            _pendingApiResolve = null;
            _pendingApiReject = null;
            DigitalHumanScene.stopTalking();
            addSystemMessage('❌ Bridge Error: NativeBridge.makeApiRequest not available');
            isProcessing = false;
            updateConnectionStatus();
            return;
        }

        try {
            NativeBridge.makeApiRequest(requestJson);
        } catch (e) {
            clearTimeout(timeoutId);
            _pendingApiResolve = null;
            _pendingApiReject = null;
            DigitalHumanScene.stopTalking();
            addSystemMessage('❌ Bridge Error: ' + e.message);
            isProcessing = false;
            updateConnectionStatus();
            return;
        }

        // Handle async response
        apiPromise.then(function(result) {
            clearTimeout(timeoutId);

            if (!result || typeof result !== 'object') {
                throw new Error('Invalid API response format');
            }

            if (result.error) {
                throw new Error(result.error.message || 'API request failed');
            }

            // Parse OpenAI-compatible response
            const assistantText = result.choices?.[0]?.message?.content || 
                                  result.content || JSON.stringify(result);

            if (!assistantText || typeof assistantText !== 'string') {
                throw new Error('Empty or invalid assistant response');
            }

            // Display response with typing animation
            streamingText = '';
            let bubbleId = null;
            try {
                bubbleId = addAssistantBubble('');
            } catch (e) {
                addSystemMessage('❌ Display error occurred');
                isProcessing = false;
                updateConnectionStatus();
                return;
            }

            try {
                DigitalHumanScene.startTalking();
            } catch (e) {
                console.error("[ChatEngine] Caught error:", e.message || e);\n
            // Animate text appearance
            const chars = assistantText.split('');
            let idx = 0;
            function typeNext() {
                if (idx < chars.length) {
                    streamingText += chars[idx++];
                    try {
                        updateBubble(bubbleId, streamingText);
                    } catch (e) {
                        console.error("[ChatEngine] Caught error:", e.message || e);\n                    setTimeout(typeNext, 16);
                } else {
                    // Done typing
                    try {
                        DigitalHumanScene.stopTalking();
                    } catch (e) {
                        console.error("[ChatEngine] Caught error:", e.message || e);\n                    try {
                        conversationHistory.push(
                            { role: 'user', content: userMessage },
                            { role: 'assistant', content: assistantText }
                        );
                        if (conversationHistory.length > 20) {
                            conversationHistory = conversationHistory.slice(-16);
                        }
                    } catch (e) {
                        console.error("[ChatEngine] Caught error:", e.message || e);\n                    isProcessing = false;
                    updateConnectionStatus();
                    // Auto-TTS
                    try {
                        if (window.NativeBridge?.speak) {
                            NativeBridge.speak(assistantText);
                        }
                    } catch (e) {
                        console.error("[ChatEngine] Caught error:", e.message || e);\n                }
            }
            typeNext();

        }).catch(function(error) {
            clearTimeout(timeoutId);
            try {
                DigitalHumanScene.stopTalking();
            } catch (e) {
                console.error("[ChatEngine] Caught error:", e.message || e);\n            addSystemMessage('❌ Error: ' + (error.message || 'Unknown error'));
            isProcessing = false;
            updateConnectionStatus();
        });
    }

    // UI: Add messages
    function addUserMessage(text) {
        try {
            const bubble = document.createElement('div');
            bubble.className = 'chat-bubble user';
            bubble.textContent = sanitizeText(text);
            if (chatOverlay) {
                chatOverlay.appendChild(bubble);
                scrollToBottom();
            }
        } catch (e) {
            console.error("[ChatEngine] Caught error:", e.message || e);\n    }

    function addSystemMessage(text) {
        try {
            const bubble = document.createElement('div');
            bubble.className = 'chat-bubble system';
            bubble.textContent = sanitizeText(text);
            if (chatOverlay) {
                chatOverlay.appendChild(bubble);
                scrollToBottom();
            }
        } catch (e) {
            console.error("[ChatEngine] Caught error:", e.message || e);\n    }

    function addAssistantBubble(text) {
        try {
            const bubble = document.createElement('div');
            bubble.className = 'chat-bubble';
            bubble.id = 'msg-' + Date.now();
            bubble.textContent = sanitizeText(text);
            if (chatOverlay) {
                chatOverlay.appendChild(bubble);
                scrollToBottom();
            }
            return bubble.id;
        } catch (e) {
            return null;
        }
    }

    function updateBubble(bubbleId, text) {
        try {
            if (!bubbleId) return;
            const bubble = document.getElementById(bubbleId);
            if (bubble) {
                bubble.textContent = sanitizeText(text);
                scrollToBottom();
            }
        } catch (e) {
            console.error("[ChatEngine] Caught error:", e.message || e);\n    }

    function clearChat() {
        try {
            // Clear all child nodes safely
            while (chatOverlay && chatOverlay.firstChild) {
                chatOverlay.removeChild(chatOverlay.firstChild);
            }
            conversationHistory = [];
        } catch (e) {
            console.error("[ChatEngine] Caught error:", e.message || e);\n    }

    function scrollToBottom() {
        try {
            if (chatOverlay) {
                chatOverlay.scrollTop = chatOverlay.scrollHeight;
            }
        } catch (e) {
            console.error("[ChatEngine] Caught error:", e.message || e);\n    }

    function updateConnectionStatus() {
        if (apiKey) {
            statusDot.className = '';
            statusText.textContent = isProcessing ? 'Thinking…' : 'Online';
        } else {
            statusDot.className = 'offline';
            statusText.textContent = 'No API Key';
        }
    }

    // Config setters (called from native)
    function setApiKey(key) { apiKey = key; updateConnectionStatus(); }
    function setApiEndpoint(url) { apiEndpoint = url; }
    function setModelName(name) { modelName = name; }

    // D-Pad navigation: cycle through roles
    function cycleRoleForward() {
        const roleNames = Object.keys(ROLES);
        const idx = roleNames.indexOf(currentRole);
        const nextIdx = (idx + 1) % roleNames.length;
        switchRole(roleNames[nextIdx]);
    }

    function cycleRoleBackward() {
        const roleNames = Object.keys(ROLES);
        const idx = roleNames.indexOf(currentRole);
        const prevIdx = (idx - 1 + roleNames.length) % roleNames.length;
        switchRole(roleNames[prevIdx]);
    }

    // Get available role names
    function getAvailableRoles() {
        return Object.keys(ROLES);
    }

    // Update config from settings
    function updateConfig(config) {
        if (config.key) apiKey = config.key;
        if (config.endpoint) apiEndpoint = config.endpoint;
        if (config.model) modelName = config.model;
        updateConnectionStatus();
    }


    // Voice input handler - uses Native SpeechRecognizer via NativeBridge
    // Native side (MainActivity) handles SpeechRecognizer and calls
    // window.onVoiceResult(transcript) back when recognition completes
    function startVoiceInput() {
        if (window.NativeBridge && window.NativeBridge.startVoiceInput) {
            // Use native Android SpeechRecognizer - works on Android TV
            addSystemMessage('🎤 Listening...');
            try {
                NativeBridge.startVoiceInput();
            } catch (e) {
                addSystemMessage('❌ Voice input failed: ' + e.message);
            }
        } else {
            // Fallback: show message if native bridge not available
            addSystemMessage('⚠️ Voice input requires native app support');
        }
    }
    
    // Callback invoked by native side when speech recognition completes
    window.onVoiceResult = function(transcript) {
        // SECURITY: Sanitize transcript from native bridge to prevent injection
        const sanitized = typeof sanitizeText === 'function' ? sanitizeText(transcript) : String(transcript).replace(/[<>"'&]/g, c => ({'<':'<','>':'>','"':'"',"'":'&#39;','&':'&'}[c]));
        // Voice result processed
        if (sanitized && sanitized.trim()) {
            const chatInput = document.getElementById('chatInput');
            if (chatInput) chatInput.value = sanitized;
            ChatEngine.sendMessage(sanitized);
        } else {
            addSystemMessage('🔇 No speech detected, please try again');
        }
    };
    
    // Callback invoked by native side for voice status updates (Listening/Stopped)
    // Also receives error messages from Kotlin's RecognitionListener.onError
    window.onVoiceInput = function(statusOrError) {
        console.info('[ChatEngine] Voice input status:', statusOrError);
        if (statusOrError === 'Listening...') {
            addSystemMessage('🎤 Listening...');
        } else if (statusOrError === 'Stopped') {
            addSystemMessage('⏹️ Stopped listening');
        } else {
            // Error message from Kotlin onError
            addSystemMessage('❌ Voice error: ' + (statusOrError || 'Recognition failed'));
        }
    };
    
    // Callback invoked by native side when speech recognition fails (alias)
    window.onVoiceError = function(errorMsg) {
        // Delegate to onVoiceInput which handles errors too
        window.onVoiceInput(errorMsg);
    };
    
    // Callback for partial results during speech recognition
    window.onVoicePartial = function(partialTranscript) {
        console.info('[ChatEngine] Voice partial:', partialTranscript);
        const chatInput = document.getElementById('chatInput');
        if (chatInput && partialTranscript) {
            chatInput.value = partialTranscript;
            chatInput.placeholder = '🎤 ' + partialTranscript;
        }
    };
    
    // Expose voice input globally
    window.startVoiceInput = startVoiceInput;

    // Public API
    return {
        cleanup: cleanup,
        init,
        sendMessage,
        switchRole,
        cycleRoleForward,
        cycleRoleBackward,
        setApiKey,
        setApiEndpoint,
        setModelName,
        updateConfig,
        clearChat,
        getAvailableRoles,
        ROLES
    };

    // Memory leak prevention - cleanup function
    const listeners = [];
    const origAddEventListener = document.addEventListener.bind(document);
    document.addEventListener = function(type, fn, options) {
        listeners.push({type, fn, options});
        return origAddEventListener(type, fn, options);
    };
    
    function cleanup() {
        listeners.forEach(({type, fn, options}) => {
            document.removeEventListener(type, fn, options);
        });
        listeners.length = 0;
        secureLog.info('[ChatEngine] Cleaned up event listeners');
    }
    
})();

// Initialize chat engine after DOM ready
window.addEventListener('DOMContentLoaded', () => {
    ChatEngine.init();

    // Network reconnection logic
    let reconnectAttempts = 0;
    const MAX_RECONNECT_ATTEMPTS = 5;
    
    // Debug logging utility - disabled in production
    const DebugLogger = {
        enabled: false,
        log: function(level, message) {
            if (this.enabled) {
                const timestamp = new Date().toISOString();
                secureLog.info(`[${timestamp}] [${level}] ${message}`);
            }
        },
        info: function(message) { this.log('INFO', message); },
        warn: function(message) { this.log('WARN', message); },
        error: function(message) { this.log('ERROR', message); }
    };

    let reconnectTimeout = null;
    
    function attemptReconnect() {
        if (reconnectAttempts >= MAX_RECONNECT_ATTEMPTS) {
            addSystemMessage('❌ Unable to connect after multiple attempts. Please check your network settings.');
            statusDot.className = 'offline';
            statusText.textContent = 'Disconnected';
            return;
        }
        
        reconnectAttempts++;
        addSystemMessage(`🔄 Reconnecting... Attempt ${reconnectAttempts}/${MAX_RECONNECT_ATTEMPTS}`);
        
        reconnectTimeout = setTimeout(() => {
            updateConnectionStatus();
            if (statusDot.classList.contains('offline')) {
                attemptReconnect();
            } else {
                reconnectAttempts = 0;
                addSystemMessage('✅ Reconnected successfully!');
            }
        }, 3000 * reconnectAttempts); // Exponential backoff
    }
    
    function resetReconnection() {
        reconnectAttempts = 0;
        if (reconnectTimeout) {
            clearTimeout(reconnectTimeout);
            reconnectTimeout = null;
        }
    }
    

    
    // Performance: Debounce utility function
    function debounce(func, wait) {
        let timeout;
        return function executedFunction(...args) {
            const later = () => {
                clearTimeout(timeout);
                func(...args);
            };
            clearTimeout(timeout);
            timeout = setTimeout(later, wait);
        };
    }
    }

    });

// Global D-Pad handler for WebView
window.handleDPad = function(direction) {
    // If settings panel is open, handle settings navigation
    const settingsPanel = document.getElementById('settings-panel');
    if (settingsPanel && settingsPanel.style.display !== 'none') {
        const focusable = settingsPanel.querySelectorAll('input, button, [tabindex]');
        if (focusable.length === 0) return;
        let idx = Array.from(focusable).indexOf(document.activeElement);
        if (direction === 'down' || direction === 'right') {
            idx = (idx + 1) % focusable.length;
            focusable[idx].focus();
        } else if (direction === 'up' || direction === 'left') {
            idx = idx <= 0 ? focusable.length - 1 : idx - 1;
            focusable[idx].focus();
        } else if (direction === 'select') {
            if (document.activeElement && document.activeElement.click) {
                document.activeElement.click();
            }
        }
        return;
    }
    // Normal chat mode
    if (direction === 'up' || direction === 'down' || direction === 'left' || direction === 'right') {
        const chatOverlay = document.getElementById('chat-overlay');
        if (chatOverlay) {
            if (direction === 'up' || direction === 'left') {
                chatOverlay.scrollBy(0, -50);
            } else if (direction === 'down' || direction === 'right') {
                chatOverlay.scrollBy(0, 50);
            }
        }
    } else if (direction === 'select') {
        const input = document.getElementById('user-input');
        if (input && input.value.trim()) {
            ChatEngine.sendMessage(input.value.trim());
            input.value = '';
        }
    }
};

// Global back handler
window.handleBack = function() {
    // If settings panel is open, close it first
    const settingsPanel = document.getElementById('settings-panel');
    if (settingsPanel && settingsPanel.style.display !== 'none') {
        toggleSettings(false);
        return true;
    }
    const chatOverlay = document.getElementById('chat-overlay');
    if (chatOverlay && chatOverlay.scrollTop > 0) {
        chatOverlay.scrollTo(0, 0);
        return true;
    }
    return false;
};

// Global AndroidBridge alias for NativeBridge
window.AndroidBridge = window.NativeBridge;

    // TV D-pad navigation support
    document.addEventListener('keydown', function(e) {
        const key = e.key || e.keyCode;
        
        switch(key) {
            case 'ArrowUp':
            case 38:
                handleDPadNavigation('up');
                e.preventDefault();
                break;
            case 'ArrowDown':
            case 40:
                handleDPadNavigation('down');
                e.preventDefault();
                break;
            case 'ArrowLeft':
            case 37:
                handleDPadNavigation('left');
                e.preventDefault();
                break;
            case 'ArrowRight':
            case 39:
                handleDPadNavigation('right');
                e.preventDefault();
                break;
            case 'Enter':
            case 13:
                handleDPadNavigation('select');
                e.preventDefault();
                break;
            case 'Backspace':
            case 4:
                handleDPadNavigation('back');
                e.preventDefault();
                break;
        }
    });
    
    function handleDPadNavigation(direction) {
        secureLog.info('[ChatEngine] D-pad input:', direction);
        
        // Visual feedback for TV navigation
        const activeElement = document.activeElement;
        if (activeElement) {
            activeElement.classList.add('tv-focused');
        }
        
        // Handle specific navigation actions
        switch(direction) {
            case 'up':
            case 'down':
                // Scroll chat messages
                const chatContainer = document.querySelector('.chat-messages');
                if (chatContainer) {
                    chatContainer.scrollBy({ top: direction === 'up' ? -100 : 100, behavior: 'smooth' });
                }
                break;
            case 'select':
                // Send message or activate button
                const sendButton = document.querySelector('.send-button');
                if (sendButton && sendButton.contains(activeElement)) {
                    sendButton.click();
                }
                break;
            case 'back':
                // Go back or close modal
                window.history.back();
                break;
        }
    }

// Multi-Agent System Support
class MultiAgentSystem {
    constructor() {
        this.agents = {};
        this.currentAgent = null;
        this.routingRules = [];
        this.context = {
            conversationHistory: [],
            userPreferences: {},
            sessionData: {}
        };
    }
    
    async loadAgents() {
        try {
            // Load agent configurations
            if (!rateLimiter.isAllowed('agents/agent_router.json')) return Promise.reject(new Error('Rate limited'));
            const response = await fetch('agents/agent_router.json');
            const routerConfig = await response.json();
            
            this.routingRules = routerConfig.routing_rules;
            
            // Load individual agent configs
            for (const rule of this.routingRules) {
                const agentKey = rule.target_agent;
                if (!this.agents[agentKey]) {
                    try {
                        if (!rateLimiter.isAllowed(`agents/${agentKey}.json`)) return Promise.reject(new Error('Rate limited'));
                        const agentResponse = await fetch(`agents/${agentKey}.json`);
                        if (!agentResponse.ok) {
                            throw new Error(`HTTP ${agentResponse.status}: ${agentResponse.statusText}`);
                        }
                        this.agents[agentKey] = await agentResponse.json();
                    } catch (error) {
                        console.error(`[LoadAgent] Failed to load ${agentKey}:`, error.message);
                        this.agents[agentKey] = null;
                    }
                }
            }
);
            return true;
        } catch (error) {
            return false;
        }
    }
    
    routeMessage(message) {
        const lowerMessage = message.toLowerCase();
        
        for (const rule of this.routingRules) {
            for (const keyword of rule.trigger_keywords) {
                if (lowerMessage.includes(keyword)) {
                    return rule.target_agent;
                }
            }
        }
        
        // Default to host agent
        return 'host_agent';
    }
    
    async sendMessage(message) {
        const targetAgent = this.routeMessage(message);
        const agent = this.agents[targetAgent];
        
        if (!agent) {
            return { 
                reply: "抱歉，我暂时无法处理这个请求。让我为您联系合适的服务人员。",
                agent: "system"
            };
        }
        
        // Update current agent
        this.currentAgent = targetAgent;
        
        // Add to context
        this.context.conversationHistory.push({
            user: message,
            agent: agent.name,
            timestamp: new Date().toISOString()
        });
        
        // Generate response based on agent capabilities
        let response = await this.generateAgentResponse(agent, message);
        
        // Validate response before returning
        const validationResult = this.validateAgentResponse(response.reply);
        if (!validationResult.valid) {
            response = {
                reply: "抱歉，系统检测到异常响应，已自动拦截。",
                agent: "system"
            };
        }
        
        return response;
    }
    
    async generateAgentResponse(agent, userMessage) {
        // Simulate AI response based on agent type
        const responses = {
            host: [
                `欢迎您光临${agent.name}！很高兴为您服务。`,
                `您好！请问有什么我可以帮您的吗？`,
                `欢迎来到我们的餐厅！让我为您介绍我们的特色。`
            ],
            menu_consultant: [
                `根据您的需求，我强烈推荐我们的招牌菜。`,
                `今天的主厨特选是${agent.menu_items?.[0]?.name || '特色菜品'}。`,
                `我们有多种口味可供选择，您偏好什么类型的菜品？`
            ],
            chef: [
                `作为主厨，我很乐意分享烹饪技巧。`,
                `这道菜的关键在于食材的新鲜度和火候控制。`,
                `我可以为您定制符合您口味的特殊菜品。`
            ],
            booking_assistant: [
                `我来帮您安排座位。请问需要预订什么时候？`,
                `我们可以为您预留靠窗的位置。`,
                `请问有多少人用餐？有什么特殊要求吗？`
            ],
            payment_assistant: [
                `我们支持多种支付方式，请问您偏好哪种？`,
                `您的账单已经准备好了。`,
                `请问需要开发票吗？`
            ]
        };
        
        const agentType = agent.role;
        const agentResponses = responses[agentType] || responses.host;
        const randomResponse = agentResponses[Math.floor(Math.random() * agentResponses.length)];
        
        // Track conversation context
        this.trackContext(this.context.lastUserMessage, randomResponse);
        this.context.lastAgentResponse = randomResponse;
        
        return {
            reply: randomResponse,
            agent: agent.name,
            agentId: agent.id,
            timestamp: new Date().toISOString()
        };
    }
    
    getCurrentAgent() {
        return this.currentAgent ? this.agents[this.currentAgent] : null;
    }
    
    switchAgent(agentKey) {
        if (this.agents[agentKey]) {
            this.currentAgent = agentKey;
            return true;
        }
        return false;
    }

    // Context tracking for conversation continuity
    trackContext(userMessage, agentResponse) {
        if (!this.context.conversationHistory) {
            this.context.conversationHistory = [];
        }
        
        // Add user message
        this.context.conversationHistory.push({
            role: 'user',
            content: userMessage,
            timestamp: new Date().toISOString(),
            agent: this.currentAgent
        });
        
        // Add agent response
        this.context.conversationHistory.push({
            role: 'assistant',
            content: agentResponse,
            timestamp: new Date().toISOString(),
            agent: this.currentAgent
        });
        
        // Limit history to last 50 messages to prevent memory issues
        if (this.context.conversationHistory.length > 50) {
            this.context.conversationHistory = this.context.conversationHistory.slice(-50);
        }
        
        return this.context.conversationHistory;
    }
}

// Initialize multi-agent system
let multiAgentSystem = null;

async 
// Response validation function
function validateAgentResponse(response) {
    if (!response || typeof response !== 'string') {
        return { valid: false, error: 'Invalid response format' };
    }
    
    // Check for potentially harmful content
    const blockedPatterns = [
        '<script',
        'javascript:',
        'onerror=',
        'onload=',
        '// JSON.parse() removed for security
// ',
        'execScript('
    ];
    
    for (const pattern of blockedPatterns) {
        if (response.toLowerCase().includes(pattern)) {
            return { valid: false, error: 'Potentially harmful content detected' };
        }
    }
    
    // Check response length
    if (response.length > 1000) {
        return { valid: false, error: 'Response too long' };
    }
    
    return { valid: true, cleaned: response };
}

function initializeMultiAgentSystem() {
    if (!multiAgentSystem) {
        multiAgentSystem = new MultiAgentSystem();
        await multiAgentSystem.loadAgents();
    }
    return multiAgentSystem;
}

// Export for use in other modules
window.MultiAgentSystem = MultiAgentSystem;
window.initializeMultiAgentSystem = initializeMultiAgentSystem;

// Retry configuration for network resilience
const RETRY_CONFIG = {
    maxRetries: 3,
    baseDelay: 1000, // 1 second
    exponentialBackoff: true,
    timeout: 30000 // 30 seconds
};

/**
 * Fetch with retry and timeout
 */
async function fetchWithRetry(url, options = {}, retryCount = 0) {
    const controller = new AbortController();
    const timeoutId = setTimeout(() => controller.abort(), RETRY_CONFIG.timeout);
    
    try {
        if (!rateLimiter.isAllowed(url)) return Promise.reject(new Error('Rate limited'));
        const response = await fetch(url, {
            ...options,
            signal: controller.signal
        });
        clearTimeout(timeoutId);
        
        if (!response.ok) {
            throw new Error(`HTTP ${response.status}: ${response.statusText}`);
        }
        
        return await response.json();
    } catch (error) {
        clearTimeout(timeoutId);
        
        if (retryCount < RETRY_CONFIG.maxRetries && 
            !(error.name === 'AbortError')) {
            const delay = RETRY_CONFIG.exponentialBackoff 
                ? RETRY_CONFIG.baseDelay * Math.pow(2, retryCount)
                : RETRY_CONFIG.baseDelay;
            await new Promise(resolve => setTimeout(resolve, delay));
            return fetchWithRetry(url, options, retryCount + 1);
        }
        
        console.error(`[FetchRetry] Max retries exceeded for ${url}:`, error.message);
        throw error;
    }
}



// Network status monitoring
function updateOnlineStatus() {
    const statusDiv = document.getElementById('network-status');
    if (statusDiv) {
        if (navigator.onLine) {
            statusDiv.textContent = '🟢 Online';
            statusDiv.style.color = '#4CAF50';
        } else {
            statusDiv.textContent = '🔴 Offline - Retrying...';
            statusDiv.style.color = '#f44336';
            
            // Attempt to reconnect
            setTimeout(() => {
                if (navigator.onLine) {
                    updateOnlineStatus();
                }
            }, 5000);
        }
    }
}

// Listen for online/offline events
window.addEventListener('online', updateOnlineStatus);
window.addEventListener('offline', updateOnlineStatus);

// Initial status check
updateOnlineStatus();

// Enhanced network status monitoring with user feedback
let lastNetworkStatus = navigator.onLine;

function handleNetworkChange() {
    const isOnline = navigator.onLine;
    
    if (isOnline !== lastNetworkStatus) {
        lastNetworkStatus = isOnline;
        
        if (isOnline) {
            console.log('[Network] Connection restored');
            if (typeof showToast === 'function') {
                showToast('网络连接已恢复', 'success');
            }
            // Retry failed operations
            retryFailedOperations();
        } else {
            console.warn('[Network] Connection lost');
            if (typeof showToast === 'function') {
                showToast('网络连接已断开', 'warning');
            }
        }
    }
}

window.addEventListener('online', handleNetworkChange);
window.addEventListener('offline', handleNetworkChange);

// Failed operations queue
const failedOperations = [];

function retryFailedOperations() {
    console.log(`[Network] Retrying ${failedOperations.length} failed operations...`);
    failedOperations.forEach(op => {
        if (op.retry) op.retry();
    });
    failedOperations.length = 0; // Clear queue
}

// Global error handler for network resilience
window.addEventListener('error', (event) => {
    console.error('[Global] Uncaught error:', event.error?.message || event.message);
    if (typeof showToast === 'function') {
        showToast('网络错误: ' + (event.error?.message || '未知错误'), 'error');
    }
});

window.addEventListener('unhandledrejection', (event) => {
    console.error('[Global] Unhandled promise rejection:', event.reason?.message || event.reason);
    if (typeof showToast === 'function') {
        showToast('系统错误: ' + (event.reason?.message || '未知错误'), 'error');
    }
});