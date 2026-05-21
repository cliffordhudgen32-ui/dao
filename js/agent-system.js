/* ========== Particle Network Canvas ========== */
const canvas = document.getElementById('heroCanvas');
if (canvas) {
    const ctx = canvas.getContext('2d');
    let particles = [];
    let animationId;

    function resize() {
        canvas.width = canvas.offsetWidth;
        canvas.height = canvas.offsetHeight;
    }

    class Particle {
        constructor() {
            this.reset();
        }

        reset() {
            this.x = Math.random() * canvas.width;
            this.y = Math.random() * canvas.height;
            this.vx = (Math.random() - 0.5) * 0.5;
            this.vy = (Math.random() - 0.5) * 0.5;
            this.radius = Math.random() * 2 + 0.5;
            this.opacity = Math.random() * 0.4 + 0.1;
        }

        update() {
            this.x += this.vx;
            this.y += this.vy;

            if (this.x < -10) this.x = canvas.width + 10;
            if (this.x > canvas.width + 10) this.x = -10;
            if (this.y < -10) this.y = canvas.height + 10;
            if (this.y > canvas.height + 10) this.y = -10;
        }

        draw(ctx) {
            ctx.beginPath();
            ctx.arc(this.x, this.y, this.radius, 0, Math.PI * 2);
            ctx.fillStyle = `rgba(99, 102, 241, ${this.opacity})`;
            ctx.fill();
        }
    }

    function initParticles() {
        const count = Math.floor((canvas.width * canvas.height) / 12000);
        particles = Array.from({ length: Math.min(count, 100) }, () => new Particle());
    }

    function drawConnections() {
        for (let i = 0; i < particles.length; i++) {
            for (let j = i + 1; j < particles.length; j++) {
                const dx = particles[i].x - particles[j].x;
                const dy = particles[i].y - particles[j].y;
                const dist = Math.sqrt(dx * dx + dy * dy);

                if (dist < 120) {
                    const alpha = (1 - dist / 120) * 0.1;
                    ctx.beginPath();
                    ctx.moveTo(particles[i].x, particles[i].y);
                    ctx.lineTo(particles[j].x, particles[j].y);
                    ctx.strokeStyle = `rgba(99, 102, 241, ${alpha})`;
                    ctx.lineWidth = 0.5;
                    ctx.stroke();
                }
            }
        }
    }

    function animate() {
        ctx.clearRect(0, 0, canvas.width, canvas.height);

        particles.forEach(p => {
            p.update();
            p.draw(ctx);
        });

        drawConnections();
        animationId = requestAnimationFrame(animate);
    }

    window.addEventListener('resize', () => {
        resize();
        initParticles();
    });

    resize();
    initParticles();
    animate();
}

/* ========== Counter Animation ========== */
function animateCounters() {
    const counters = document.querySelectorAll('.counter');
    counters.forEach(counter => {
        const target = parseFloat(counter.dataset.target);
        const duration = 2000;
        const startTime = performance.now();

        function update(currentTime) {
            const elapsed = currentTime - startTime;
            const progress = Math.min(elapsed / duration, 1);
            const eased = 1 - Math.pow(1 - progress, 3);
            const current = target * eased;

            counter.textContent = target % 1 === 0
                ? Math.round(current).toString()
                : current.toFixed(1);

            if (progress < 1) {
                requestAnimationFrame(update);
            }
        }

        requestAnimationFrame(update);
    });
}

/* ========== Intersection Observer for Fade-in ========== */
const observerOptions = { threshold: 0.15, rootMargin: '0px 0px -40px 0px' };

const fadeObserver = new IntersectionObserver((entries) => {
    entries.forEach(entry => {
        if (entry.isIntersecting) {
            entry.target.classList.add('fade-in');
            fadeObserver.unobserve(entry.target);
        }
    });
}, observerOptions);

document.querySelectorAll(
    '.agent-card, .feature-card, .metric-card, .wf-step, .arch-diagram'
).forEach(el => fadeObserver.observe(el));

/* ========== Counter Visibility Observer ========== */
let countersAnimated = false;
const counterObserver = new IntersectionObserver((entries) => {
    if (entries[0].isIntersecting && !countersAnimated) {
        countersAnimated = true;
        animateCounters();
        counterObserver.disconnect();
    }
}, { threshold: 0.5 });

const heroStats = document.querySelector('.hero-stats');
if (heroStats) counterObserver.observe(heroStats);

/* ========== Mobile Menu Toggle ========== */
const menuToggle = document.getElementById('menuToggle');
const navLinks = document.querySelector('.nav-links');

if (menuToggle) {
    menuToggle.addEventListener('click', () => {
        navLinks.classList.toggle('active');
    });
}

navLinks?.querySelectorAll('a').forEach(link => {
    link.addEventListener('click', () => {
        navLinks.classList.remove('active');
    });
});

document.addEventListener('click', (e) => {
    if (!e.target.closest('.navbar') && navLinks?.classList.contains('active')) {
        navLinks.classList.remove('active');
    }
});

/* ========== Navbar Scroll Effect ========== */
const navbar = document.getElementById('navbar');
window.addEventListener('scroll', () => {
    const currentScroll = window.pageYOffset;
    navbar.style.boxShadow = currentScroll > 80
        ? '0 1px 3px rgba(0,0,0,0.3)'
        : 'none';
});

/* ========== Demo Tabs ========== */
const tabBtns = document.querySelectorAll('.tab-btn');
const tabContents = document.querySelectorAll('.tab-content');

tabBtns.forEach(btn => {
    btn.addEventListener('click', () => {
        const tab = btn.dataset.tab;
        tabBtns.forEach(b => b.classList.remove('active'));
        btn.classList.add('active');
        tabContents.forEach(tc => tc.classList.remove('active'));
        document.getElementById(`tab-${tab}`)?.classList.add('active');
    });
});

/* ========== Document Selection ========== */
document.querySelectorAll('.doc-item').forEach(item => {
    item.addEventListener('click', () => {
        document.querySelectorAll('.doc-item').forEach(d => d.classList.remove('active'));
        item.classList.add('active');
    });
});

/* ========== Q&A Demo ========== */
const chatMessages = document.getElementById('chatMessages');
const chatInput = document.getElementById('chatInput');
const btnSend = document.getElementById('btnSend');

const demoAnswers = {
    '2024年产品的主要改进是什么？': {
        answer: '根据2024年度产品报告，本年度核心产品线完成了<strong>3次重大版本更新</strong>，累计新增功能47项。主要改进包括：<br><br>1. <strong>AI能力深度集成</strong> — 新增智能搜索、自动补全与预测分析模块<br>2. <strong>用户体验重构</strong> — 全新界面设计，操作效率提升40%<br>3. <strong>性能优化</strong> — 核心接口响应时间降低至200ms以内',
        source: '来源：2024年度产品报告.pdf — 第3章「产品迭代」',
        confidence: '97%'
    },
    '技术手册中关于安全配置的要点有哪些？': {
        answer: '技术操作手册 v2.3 中安全配置的核心要点：<br><br>1. <strong>身份认证</strong> — 支持 OAuth 2.0 / SAML 2.0，强制多因素认证 (MFA)<br>2. <strong>数据加密</strong> — 传输层 TLS 1.3，存储层 AES-256-GCM<br>3. <strong>访问控制</strong> — 基于 RBAC 的细粒度权限模型<br>4. <strong>审计日志</strong> — 全量操作日志记录，保留期 ≥ 180 天',
        source: '来源：技术操作手册 v2.3.docx — 第7章「安全配置」',
        confidence: '95%'
    },
    '行业白皮书提到了哪些市场趋势？': {
        answer: '2024行业研究白皮书指出以下关键市场趋势：<br><br>1. <strong>AI原生应用爆发</strong> — 预计2025年市场规模达300亿美元<br>2. <strong>边缘计算普及</strong> — 45%企业计划2年内部署边缘AI<br>3. <strong>数据合规趋严</strong> — 全球已有137个国家出台数据保护法规<br>4. <strong>开源生态成熟</strong> — 企业级开源采用率达78%',
        source: '来源：行业研究白皮书2024.md — 第2章「市场趋势」',
        confidence: '91%'
    }
};

function getAnswerForQuestion(question) {
    for (const [key, value] of Object.entries(demoAnswers)) {
        if (question.includes(key.slice(0, 8))) return value;
    }
    return {
        answer: '根据当前知识库的内容，我未能找到与该问题直接相关的信息。建议您：<br><br>1. 尝试使用不同关键词重新提问<br>2. 检查是否有相关文档已上传至知识库<br>3. 联系管理员扩充知识库文档',
        source: '未找到直接匹配的文档段落',
        confidence: '--'
    };
}

function addMessage(text, type, source, confidence) {
    const msgDiv = document.createElement('div');
    msgDiv.className = `chat-msg msg-${type}`;

    let bubbleContent = `<p>${text}</p>`;

    if (source) {
        bubbleContent += `
            <div class="msg-source">
                <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                    <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/>
                    <polyline points="14 2 14 8 20 8"/>
                </svg>
                <span>${source}</span>
                ${confidence ? `<span style="margin-left:8px;color:#10B981;">置信度 ${confidence}</span>` : ''}
            </div>`;
    }

    if (type === 'system') {
        bubbleContent += `
            <div class="msg-agents">
                <span class="agent-tag">Parser ✓</span>
                <span class="agent-tag">KG ✓</span>
                <span class="agent-tag">Q&A → Verify</span>
            </div>`;
    }

    msgDiv.innerHTML = `
        <div class="msg-avatar">${type === 'user' ? 'U' : 'AI'}</div>
        <div class="msg-bubble">${bubbleContent}</div>
    `;

    chatMessages.appendChild(msgDiv);
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

function showThinking() {
    const thinkingDiv = document.createElement('div');
    thinkingDiv.className = 'chat-msg msg-system';
    thinkingDiv.id = 'thinkingMsg';
    thinkingDiv.innerHTML = `
        <div class="msg-avatar">AI</div>
        <div class="msg-bubble">
            <div class="thinking-dots">
                <span></span><span></span><span></span>
            </div>
            <div class="msg-agents">
                <span class="agent-tag">检索中...</span>
                <span class="agent-tag">生成中...</span>
            </div>
        </div>
    `;
    chatMessages.appendChild(thinkingDiv);
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

function removeThinking() {
    document.getElementById('thinkingMsg')?.remove();
}

async function handleQuestion(question) {
    if (!question.trim()) return;

    addMessage(question, 'user');
    showThinking();
    await new Promise(resolve => setTimeout(resolve, 1200 + Math.random() * 800));
    removeThinking();

    const result = getAnswerForQuestion(question);
    addMessage(result.answer, 'system', result.source, result.confidence);
}

btnSend?.addEventListener('click', () => {
    const q = chatInput.value;
    if (q.trim()) { chatInput.value = ''; handleQuestion(q); }
});

chatInput?.addEventListener('keypress', (e) => {
    if (e.key === 'Enter') {
        const q = chatInput.value;
        if (q.trim()) { chatInput.value = ''; handleQuestion(q); }
    }
});

document.querySelectorAll('.suggest-btn').forEach(btn => {
    btn.addEventListener('click', () => handleQuestion(btn.textContent));
});

/* ========== Summary Regenerate ========== */
const summaryRegenerateBtn = document.querySelector('.summary-controls .btn');
const summaryResult = document.getElementById('summaryResult');

const summaries = [
    {
        h4: '2024年度产品报告 — 全文总结',
        p1: '2024年度产品报告概述了公司在过去一年中的主要产品迭代与市场表现。<strong>核心产品线完成了3次重大版本更新</strong>，累计新增功能47项，用户满意度提升至92.3%。',
        p2: '市场方面，全年营收同比增长38%，<strong>海外市场占比首次突破30%</strong>。研发投入占营收比例维持在15%，团队规模扩大至200人。',
        p3: '<strong>关键发现：</strong>AI功能的集成是用户增长的核心驱动力，贡献了65%的新用户获取。下一阶段的战略重点是深化AI能力、拓展亚太市场及建设开发者生态。'
    },
    {
        h4: '2024年度产品报告 — 要点提取',
        p1: '<strong>核心指标：</strong>全年营收增长38%，用户满意度92.3%，海外市场占比30%。',
        p2: '<strong>产品迭代：</strong>3次重大版本更新，47项新功能，AI能力深度集成。',
        p3: '<strong>战略方向：</strong>AI驱动增长（65%新用户来自AI功能）、亚太市场拓展、开发者生态建设。'
    },
    {
        h4: '2024年度产品报告 — 分段摘要',
        p1: '<strong>第一部分 | 产品概览：</strong>公司完成3次重大版本更新，新增47项功能。用户满意度达到92.3%的历史新高。',
        p2: '<strong>第二部分 | 市场表现：</strong>全年营收同比增长38%，海外市场占比突破30%。研发投入稳定在营收的15%。',
        p3: '<strong>第三部分 | 未来展望：</strong>深化AI能力、拓展亚太市场、建设开发者生态是下一阶段的三大战略重点。'
    }
];

let summaryIndex = 0;
summaryRegenerateBtn?.addEventListener('click', () => {
    summaryIndex = (summaryIndex + 1) % summaries.length;
    const s = summaries[summaryIndex];

    const h4 = summaryResult.querySelector('h4');
    const ps = summaryResult.querySelectorAll('p');
    if (h4) h4.textContent = s.h4;
    if (ps[0]) ps[0].innerHTML = s.p1;
    if (ps[1]) ps[1].innerHTML = s.p2;
    if (ps[2]) ps[2].innerHTML = s.p3;

    const timeSpan = summaryResult.querySelector('.summary-meta span:last-child');
    if (timeSpan) timeSpan.textContent = `生成时间：${(0.5 + Math.random() * 0.8).toFixed(1)}s`;

    summaryResult.style.transition = 'none';
    summaryResult.style.borderColor = 'rgba(99, 102, 241, 0.5)';
    summaryResult.style.boxShadow = '0 0 20px rgba(99, 102, 241, 0.15)';
    setTimeout(() => {
        summaryResult.style.transition = 'all 0.6s ease';
        summaryResult.style.borderColor = 'rgba(99, 102, 241, 0.15)';
        summaryResult.style.boxShadow = 'none';
    }, 600);
});

/* ========== Smooth scroll for anchor links ========== */
document.querySelectorAll('a[href^="#"]').forEach(anchor => {
    anchor.addEventListener('click', (e) => {
        e.preventDefault();
        const target = document.querySelector(anchor.getAttribute('href'));
        if (target) target.scrollIntoView({ behavior: 'smooth', block: 'start' });
    });
});
