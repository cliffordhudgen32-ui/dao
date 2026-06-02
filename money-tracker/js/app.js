// ===== 记账本 App =====
const App = (() => {
    // ===== Default Categories =====
    const DEFAULT_EXPENSE_CATS = [
        { id: 'food', name: '餐饮', icon: '🍜' },
        { id: 'transport', name: '交通', icon: '🚌' },
        { id: 'shopping', name: '购物', icon: '🛒' },
        { id: 'housing', name: '住房', icon: '🏠' },
        { id: 'entertainment', name: '娱乐', icon: '🎮' },
        { id: 'medical', name: '医疗', icon: '💊' },
        { id: 'education', name: '教育', icon: '📚' },
        { id: 'clothing', name: '服饰', icon: '👔' },
        { id: 'snack', name: '零食', icon: '🍪' },
        { id: 'phone', name: '通讯', icon: '📱' },
        { id: 'gift', name: '礼物', icon: '🎁' },
        { id: 'other_exp', name: '其他', icon: '📦' },
    ];

    const DEFAULT_INCOME_CATS = [
        { id: 'salary', name: '工资', icon: '💼' },
        { id: 'bonus', name: '奖金', icon: '🏆' },
        { id: 'invest', name: '投资', icon: '📈' },
        { id: 'parttime', name: '兼职', icon: '💪' },
        { id: 'gift_in', name: '红包', icon: '🧧' },
        { id: 'refund', name: '退款', icon: '💰' },
        { id: 'other_in', name: '其他', icon: '📥' },
    ];

    const THEME_COLORS = [
        '#6C63FF', '#FF6B6B', '#4CAF50', '#FF9800', '#2196F3',
        '#9C27B0', '#00BCD4', '#E91E63', '#795548', '#607D8B'
    ];

    // ===== State =====
    let state = {
        transactions: [],
        expenseCategories: [...DEFAULT_EXPENSE_CATS],
        incomeCategories: [...DEFAULT_INCOME_CATS],
        currentMonth: new Date(),
        currentTransType: 'expense',
        selectedCatId: null,
        editingTransId: null,
        statsType: 'expense',
        budget: 0,
        categoryBudgets: {},
        themeColor: '#6C63FF',
        themeImage: null,
        themeOpacity: 30,
    };

    // ===== Storage =====
    function save() {
        const data = {
            transactions: state.transactions,
            expenseCategories: state.expenseCategories,
            incomeCategories: state.incomeCategories,
            budget: state.budget,
            categoryBudgets: state.categoryBudgets,
            themeColor: state.themeColor,
            themeImage: state.themeImage,
            themeOpacity: state.themeOpacity,
        };
        try {
            localStorage.setItem('money_tracker_data', JSON.stringify(data));
        } catch (e) {
            // Storage full (likely due to large image) - try saving without image
            const dataNoImg = { ...data, themeImage: null };
            localStorage.setItem('money_tracker_data', JSON.stringify(dataNoImg));
            showToast('存储空间不足，背景图片未保存');
        }
    }

    function load() {
        try {
            const raw = localStorage.getItem('money_tracker_data');
            if (raw) {
                const data = JSON.parse(raw);
                state.transactions = data.transactions || [];
                state.expenseCategories = data.expenseCategories || DEFAULT_EXPENSE_CATS;
                state.incomeCategories = data.incomeCategories || DEFAULT_INCOME_CATS;
                state.budget = data.budget || 0;
                state.categoryBudgets = data.categoryBudgets || {};
                state.themeColor = data.themeColor || '#6C63FF';
                state.themeImage = data.themeImage || null;
                state.themeOpacity = data.themeOpacity ?? 30;
            }
        } catch (e) {
            console.error('Load error:', e);
        }
    }

    // ===== Utilities =====
    function genId() {
        return Date.now().toString(36) + Math.random().toString(36).slice(2, 7);
    }

    function formatMoney(n) {
        return Number(n).toFixed(2);
    }

    function formatDate(dateStr) {
        const d = new Date(dateStr);
        return `${d.getMonth() + 1}月${d.getDate()}日`;
    }

    function getWeekday(dateStr) {
        const days = ['周日', '周一', '周二', '周三', '周四', '周五', '周六'];
        return days[new Date(dateStr).getDay()];
    }

    function isSameMonth(dateStr, date) {
        const d = new Date(dateStr);
        return d.getFullYear() === date.getFullYear() && d.getMonth() === date.getMonth();
    }

    function getMonthKey(date) {
        return `${date.getFullYear()}-${String(date.getMonth() + 1).padStart(2, '0')}`;
    }

    function showToast(msg) {
        const el = document.getElementById('toast');
        el.textContent = msg;
        el.classList.add('show');
        setTimeout(() => el.classList.remove('show'), 2000);
    }

    function getCatById(catId) {
        return [...state.expenseCategories, ...state.incomeCategories].find(c => c.id === catId);
    }

    function getCatColor(index) {
        return `cat-color-${index % 12}`;
    }

    // ===== Page Navigation =====
    function switchPage(page) {
        document.querySelectorAll('.page').forEach(p => p.classList.remove('active'));
        document.querySelectorAll('.nav-item').forEach(n => n.classList.remove('active'));
        document.getElementById(`page-${page}`).classList.add('active');
        document.querySelector(`.nav-item[data-page="${page}"]`).classList.add('active');

        const titles = { home: '记账本', stats: '统计分析', budget: '预算管理', settings: '我的' };
        document.getElementById('headerTitle').textContent = titles[page];

        if (page === 'home') renderHome();
        if (page === 'stats') renderStats();
        if (page === 'budget') renderBudget();
        if (page === 'settings') renderSettings();
    }

    // ===== Month Navigation =====
    function prevMonth() {
        state.currentMonth.setMonth(state.currentMonth.getMonth() - 1);
        renderHome();
    }

    function nextMonth() {
        state.currentMonth.setMonth(state.currentMonth.getMonth() + 1);
        renderHome();
    }

    // ===== Render Home =====
    function renderHome() {
        const date = state.currentMonth;
        document.getElementById('currentMonth').textContent =
            `${date.getFullYear()}年${date.getMonth() + 1}月`;

        const monthTrans = state.transactions.filter(t => isSameMonth(t.date, date));
        const income = monthTrans.filter(t => t.type === 'income').reduce((s, t) => s + t.amount, 0);
        const expense = monthTrans.filter(t => t.type === 'expense').reduce((s, t) => s + t.amount, 0);

        document.getElementById('monthIncome').textContent = formatMoney(income);
        document.getElementById('monthExpense').textContent = formatMoney(expense);
        document.getElementById('monthBalance').textContent = formatMoney(income - expense);

        // Budget progress
        const budgetEl = document.getElementById('budgetProgress');
        if (state.budget > 0) {
            budgetEl.style.display = 'block';
            const pct = Math.min((expense / state.budget) * 100, 100);
            const fill = document.getElementById('budgetFill');
            fill.style.width = pct + '%';
            fill.className = 'budget-fill' + (pct > 90 ? ' danger' : pct > 70 ? ' warning' : '');
            document.getElementById('budgetText').textContent =
                `已用 ${formatMoney(expense)} / ${formatMoney(state.budget)} (${Math.round(pct)}%)`;
        } else {
            budgetEl.style.display = 'none';
        }

        renderTransactionList(monthTrans);
    }

    function renderTransactionList(transactions) {
        const container = document.getElementById('transactionsList');
        const empty = document.getElementById('emptyState');
        const search = document.getElementById('searchInput').value.toLowerCase();

        let filtered = transactions;
        if (search) {
            filtered = filtered.filter(t => {
                const cat = getCatById(t.categoryId);
                return (cat && cat.name.toLowerCase().includes(search)) ||
                    (t.note && t.note.toLowerCase().includes(search)) ||
                    String(t.amount).includes(search);
            });
        }

        // Sort by date desc
        filtered.sort((a, b) => new Date(b.date) - new Date(a.date));

        if (filtered.length === 0) {
            container.innerHTML = '';
            empty.style.display = 'block';
            return;
        }
        empty.style.display = 'none';

        // Group by day
        const groups = {};
        filtered.forEach(t => {
            const key = t.date;
            if (!groups[key]) groups[key] = [];
            groups[key].push(t);
        });

        let html = '';
        Object.keys(groups).sort((a, b) => new Date(b) - new Date(a)).forEach(date => {
            const dayTrans = groups[date];
            const dayIncome = dayTrans.filter(t => t.type === 'income').reduce((s, t) => s + t.amount, 0);
            const dayExpense = dayTrans.filter(t => t.type === 'expense').reduce((s, t) => s + t.amount, 0);

            html += `<div class="day-group">
                <div class="day-header">
                    <span>${formatDate(date)} ${getWeekday(date)}</span>
                    <span class="day-total">收 ${formatMoney(dayIncome)} / 支 ${formatMoney(dayExpense)}</span>
                </div>`;

            dayTrans.forEach(t => {
                const cat = getCatById(t.categoryId);
                const catIndex = getCatList(t.type).findIndex(c => c.id === t.categoryId);
                const icon = cat ? cat.icon : '❓';
                const name = cat ? cat.name : '未分类';
                const sign = t.type === 'income' ? '+' : '-';

                html += `<div class="transaction-item" onclick="App.editTransaction('${t.id}')" data-id="${t.id}">
                    <div class="trans-icon ${getCatColor(catIndex >= 0 ? catIndex : 0)}">${icon}</div>
                    <div class="trans-info">
                        <div class="trans-category">${name}</div>
                        ${t.note ? `<div class="trans-note">${escapeHtml(t.note)}</div>` : ''}
                    </div>
                    <div class="trans-amount ${t.type}">${sign}¥${formatMoney(t.amount)}</div>
                </div>`;
            });

            html += '</div>';
        });

        container.innerHTML = html;
    }

    function escapeHtml(str) {
        const div = document.createElement('div');
        div.textContent = str;
        return div.innerHTML;
    }

    function filterTransactions() {
        renderHome();
    }

    // ===== Transaction CRUD =====
    function getCatList(type) {
        return type === 'expense' ? state.expenseCategories : state.incomeCategories;
    }

    function openAddModal() {
        state.editingTransId = null;
        state.currentTransType = 'expense';
        state.selectedCatId = null;

        document.getElementById('modalTitle').textContent = '记一笔';
        document.getElementById('transAmount').value = '';
        document.getElementById('transDate').value = new Date().toISOString().split('T')[0];
        document.getElementById('transNote').value = '';

        setTransType('expense');
        document.getElementById('transactionModal').classList.add('show');
        setTimeout(() => document.getElementById('transAmount').focus(), 300);
    }

    function editTransaction(id) {
        const t = state.transactions.find(tr => tr.id === id);
        if (!t) return;

        state.editingTransId = id;
        state.currentTransType = t.type;
        state.selectedCatId = t.categoryId;

        document.getElementById('modalTitle').textContent = '编辑记录';
        document.getElementById('transAmount').value = t.amount;
        document.getElementById('transDate').value = t.date;
        document.getElementById('transNote').value = t.note || '';

        setTransType(t.type);
        selectCat(t.categoryId);
        document.getElementById('transactionModal').classList.add('show');
    }

    function closeModal() {
        document.getElementById('transactionModal').classList.remove('show');
    }

    function setTransType(type) {
        state.currentTransType = type;
        state.selectedCatId = null;

        document.querySelectorAll('.type-btn').forEach(btn => {
            btn.classList.toggle('active', btn.dataset.type === type);
        });

        renderTransCategories();
    }

    function renderTransCategories() {
        const cats = getCatList(state.currentTransType);
        const grid = document.getElementById('transCategoryGrid');
        grid.innerHTML = cats.map((c, i) => `
            <div class="cat-btn ${state.selectedCatId === c.id ? 'selected' : ''}"
                 onclick="App.selectCat('${c.id}')">
                <span class="cat-emoji">${c.icon}</span>
                <span class="cat-label">${c.name}</span>
            </div>
        `).join('');
    }

    function selectCat(catId) {
        state.selectedCatId = catId;
        document.querySelectorAll('#transCategoryGrid .cat-btn').forEach(btn => {
            btn.classList.toggle('selected', btn.querySelector('.cat-label').textContent ===
                (getCatById(catId)?.name || ''));
        });
        // Re-render to update selection
        renderTransCategories();
    }

    function saveTransaction() {
        const amount = parseFloat(document.getElementById('transAmount').value);
        const date = document.getElementById('transDate').value;
        const note = document.getElementById('transNote').value.trim();

        if (!amount || amount <= 0) {
            showToast('请输入有效金额');
            return;
        }
        if (!state.selectedCatId) {
            showToast('请选择分类');
            return;
        }
        if (!date) {
            showToast('请选择日期');
            return;
        }

        if (state.editingTransId) {
            // Edit existing
            const idx = state.transactions.findIndex(t => t.id === state.editingTransId);
            if (idx >= 0) {
                state.transactions[idx] = {
                    ...state.transactions[idx],
                    type: state.currentTransType,
                    amount,
                    categoryId: state.selectedCatId,
                    date,
                    note,
                };
            }
            showToast('已更新');
        } else {
            // Add new
            state.transactions.push({
                id: genId(),
                type: state.currentTransType,
                amount,
                categoryId: state.selectedCatId,
                date,
                note,
            });
            showToast('已保存');
        }

        save();
        closeModal();
        renderHome();
    }

    // Long press to delete
    let longPressTimer = null;
    document.addEventListener('DOMContentLoaded', () => {
        document.getElementById('transactionsList').addEventListener('touchstart', (e) => {
            const item = e.target.closest('.transaction-item');
            if (!item) return;
            longPressTimer = setTimeout(() => {
                const id = item.dataset.id;
                if (confirm('确定删除这条记录吗？')) {
                    state.transactions = state.transactions.filter(t => t.id !== id);
                    save();
                    renderHome();
                    showToast('已删除');
                }
            }, 600);
        });

        document.getElementById('transactionsList').addEventListener('touchend', () => {
            clearTimeout(longPressTimer);
        });

        document.getElementById('transactionsList').addEventListener('touchmove', () => {
            clearTimeout(longPressTimer);
        });
    });

    // ===== Stats =====
    function switchStatsType(type) {
        state.statsType = type;
        document.querySelectorAll('.stats-type').forEach(btn => {
            btn.classList.toggle('active', btn.dataset.type === type);
        });
        renderStats();
    }

    function renderStats() {
        const date = state.currentMonth;
        const monthTrans = state.transactions.filter(t => isSameMonth(t.date, date) && t.type === state.statsType);
        const total = monthTrans.reduce((s, t) => s + t.amount, 0);
        const cats = getCatList(state.statsType);

        // Update total display
        document.getElementById('chartTotalValue').textContent = formatMoney(total);
        document.querySelector('.chart-total-label').textContent =
            state.statsType === 'expense' ? '总支出' : '总收入';
        document.getElementById('chartTotalValue').style.color =
            state.statsType === 'expense' ? 'var(--expense)' : 'var(--income)';

        // Category breakdown
        const catData = {};
        monthTrans.forEach(t => {
            if (!catData[t.categoryId]) catData[t.categoryId] = 0;
            catData[t.categoryId] += t.amount;
        });

        const sorted = Object.entries(catData)
            .map(([id, amount]) => ({ id, amount, cat: getCatById(id) }))
            .filter(item => item.cat)
            .sort((a, b) => b.amount - a.amount);

        // Draw pie chart
        drawPieChart(sorted, total);

        // Render breakdown list
        const breakdownEl = document.getElementById('categoryBreakdown');
        const colorList = ['#FF6B6B', '#4CAF50', '#2196F3', '#FF9800', '#9C27B0', '#00BCD4', '#E91E63', '#795548', '#607D8B', '#FF5722', '#3F51B5', '#009688'];

        breakdownEl.innerHTML = sorted.map((item, i) => {
            const pct = total > 0 ? ((item.amount / total) * 100).toFixed(1) : 0;
            const color = colorList[i % colorList.length];
            const catIndex = cats.findIndex(c => c.id === item.id);
            return `<div class="breakdown-item">
                <div class="breakdown-icon ${getCatColor(catIndex >= 0 ? catIndex : 0)}">${item.cat.icon}</div>
                <div class="breakdown-info">
                    <div class="breakdown-name">${item.cat.name}</div>
                    <div class="breakdown-bar"><div class="breakdown-bar-fill" style="width:${pct}%;background:${color}"></div></div>
                </div>
                <div class="breakdown-amount">
                    <div class="breakdown-value">¥${formatMoney(item.amount)}</div>
                    <div class="breakdown-percent">${pct}%</div>
                </div>
            </div>`;
        }).join('');

        if (sorted.length === 0) {
            breakdownEl.innerHTML = '<div class="empty-state"><p>暂无数据</p></div>';
        }

        // Bar chart - last 6 months
        drawBarChart();
    }

    function drawPieChart(data, total) {
        const canvas = document.getElementById('pieChart');
        const ctx = canvas.getContext('2d');
        const dpr = window.devicePixelRatio || 1;
        const size = 280;
        canvas.width = size * dpr;
        canvas.height = size * dpr;
        canvas.style.width = size + 'px';
        canvas.style.height = size + 'px';
        ctx.scale(dpr, dpr);

        const cx = size / 2;
        const cy = size / 2;
        const r = 100;
        const innerR = 60;

        ctx.clearRect(0, 0, size, size);

        const colors = ['#FF6B6B', '#4CAF50', '#2196F3', '#FF9800', '#9C27B0', '#00BCD4', '#E91E63', '#795548', '#607D8B', '#FF5722', '#3F51B5', '#009688'];

        if (data.length === 0) {
            ctx.beginPath();
            ctx.arc(cx, cy, r, 0, Math.PI * 2);
            ctx.fillStyle = '#E8E8E8';
            ctx.fill();
            ctx.beginPath();
            ctx.arc(cx, cy, innerR, 0, Math.PI * 2);
            ctx.fillStyle = '#FFFFFF';
            ctx.fill();
            return;
        }

        let startAngle = -Math.PI / 2;
        data.forEach((item, i) => {
            const sliceAngle = (item.amount / total) * Math.PI * 2;
            ctx.beginPath();
            ctx.moveTo(cx + innerR * Math.cos(startAngle), cy + innerR * Math.sin(startAngle));
            ctx.arc(cx, cy, r, startAngle, startAngle + sliceAngle);
            ctx.arc(cx, cy, innerR, startAngle + sliceAngle, startAngle, true);
            ctx.closePath();
            ctx.fillStyle = colors[i % colors.length];
            ctx.fill();
            startAngle += sliceAngle;
        });

        // Center hole (donut)
        ctx.beginPath();
        ctx.arc(cx, cy, innerR, 0, Math.PI * 2);
        ctx.fillStyle = '#FFFFFF';
        ctx.fill();
    }

    function drawBarChart() {
        const canvas = document.getElementById('barChart');
        const ctx = canvas.getContext('2d');
        const dpr = window.devicePixelRatio || 1;
        const w = 350;
        const h = 200;
        canvas.width = w * dpr;
        canvas.height = h * dpr;
        canvas.style.width = w + 'px';
        canvas.style.height = h + 'px';
        ctx.scale(dpr, dpr);

        ctx.clearRect(0, 0, w, h);

        // Get last 6 months data
        const months = [];
        const now = new Date(state.currentMonth);
        for (let i = 5; i >= 0; i--) {
            const d = new Date(now.getFullYear(), now.getMonth() - i, 1);
            const key = getMonthKey(d);
            const income = state.transactions.filter(t => isSameMonth(t.date, d) && t.type === 'income').reduce((s, t) => s + t.amount, 0);
            const expense = state.transactions.filter(t => isSameMonth(t.date, d) && t.type === 'expense').reduce((s, t) => s + t.amount, 0);
            months.push({ label: `${d.getMonth() + 1}月`, income, expense });
        }

        const maxVal = Math.max(...months.map(m => Math.max(m.income, m.expense)), 1);
        const padding = { top: 20, bottom: 30, left: 10, right: 10 };
        const chartW = w - padding.left - padding.right;
        const chartH = h - padding.top - padding.bottom;
        const barGroupW = chartW / 6;
        const barW = barGroupW * 0.3;

        // Draw bars
        months.forEach((m, i) => {
            const x = padding.left + i * barGroupW + barGroupW / 2;

            // Income bar
            const incH = (m.income / maxVal) * chartH;
            ctx.fillStyle = '#4CAF50';
            ctx.beginPath();
            ctx.roundRect(x - barW - 2, padding.top + chartH - incH, barW, incH, [4, 4, 0, 0]);
            ctx.fill();

            // Expense bar
            const expH = (m.expense / maxVal) * chartH;
            ctx.fillStyle = '#FF6B6B';
            ctx.beginPath();
            ctx.roundRect(x + 2, padding.top + chartH - expH, barW, expH, [4, 4, 0, 0]);
            ctx.fill();

            // Label
            ctx.fillStyle = '#6B7280';
            ctx.font = '11px sans-serif';
            ctx.textAlign = 'center';
            ctx.fillText(m.label, x, h - 8);
        });

        // Legend
        ctx.fillStyle = '#4CAF50';
        ctx.fillRect(w - 100, 4, 10, 10);
        ctx.fillStyle = '#6B7280';
        ctx.font = '10px sans-serif';
        ctx.textAlign = 'left';
        ctx.fillText('收入', w - 86, 13);

        ctx.fillStyle = '#FF6B6B';
        ctx.fillRect(w - 50, 4, 10, 10);
        ctx.fillStyle = '#6B7280';
        ctx.fillText('支出', w - 36, 13);
    }

    // ===== Budget =====
    function renderBudget() {
        const date = state.currentMonth;
        const monthTrans = state.transactions.filter(t => isSameMonth(t.date, date) && t.type === 'expense');
        const totalExpense = monthTrans.reduce((s, t) => s + t.amount, 0);
        const remaining = state.budget - totalExpense;

        const overview = document.getElementById('budgetOverview');
        if (state.budget > 0) {
            const pct = Math.min((totalExpense / state.budget) * 100, 100);
            overview.innerHTML = `
                <div class="budget-amount">¥${formatMoney(state.budget)}</div>
                <div class="budget-label">本月预算</div>
                <div class="budget-bar" style="margin-bottom:12px">
                    <div class="budget-fill ${pct > 90 ? 'danger' : pct > 70 ? 'warning' : ''}" style="width:${pct}%"></div>
                </div>
                <div class="budget-detail">
                    <span class="budget-detail-label">已花费</span>
                    <span class="budget-detail-value">¥${formatMoney(totalExpense)}</span>
                </div>
                <div class="budget-detail">
                    <span class="budget-detail-label">剩余</span>
                    <span class="budget-detail-value" style="color:${remaining >= 0 ? 'var(--income)' : 'var(--expense)'}">
                        ${remaining >= 0 ? '' : '-'}¥${formatMoney(Math.abs(remaining))}
                    </span>
                </div>
                <div class="budget-detail">
                    <span class="budget-detail-label">日均可用</span>
                    <span class="budget-detail-value">¥${formatMoney(Math.max(remaining / Math.max(1, daysLeftInMonth()), 0))}</span>
                </div>`;
        } else {
            overview.innerHTML = `
                <div class="budget-amount" style="color:var(--text-secondary)">未设置</div>
                <div class="budget-label">点击右上角设置月预算</div>`;
        }

        // Category budgets
        renderCategoryBudgets(monthTrans);
    }

    function daysLeftInMonth() {
        const now = new Date();
        const last = new Date(now.getFullYear(), now.getMonth() + 1, 0);
        return Math.max(1, last.getDate() - now.getDate());
    }

    function renderCategoryBudgets(monthTrans) {
        const container = document.getElementById('categoryBudgetsList');
        const entries = Object.entries(state.categoryBudgets);

        if (entries.length === 0) {
            container.innerHTML = '<div class="empty-state" style="padding:20px"><p>暂未设置分类预算</p></div>';
            return;
        }

        container.innerHTML = entries.map(([catId, limit]) => {
            const cat = getCatById(catId);
            if (!cat) return '';
            const spent = monthTrans.filter(t => t.categoryId === catId).reduce((s, t) => s + t.amount, 0);
            const pct = Math.min((spent / limit) * 100, 100);
            const catIndex = getCatList('expense').findIndex(c => c.id === catId);

            return `<div class="cat-budget-item">
                <div class="cat-budget-icon ${getCatColor(catIndex >= 0 ? catIndex : 0)}">${cat.icon}</div>
                <div class="cat-budget-info">
                    <div class="cat-budget-name">${cat.name}</div>
                    <div class="cat-budget-bar">
                        <div class="cat-budget-fill ${pct > 90 ? 'danger' : pct > 70 ? 'warning' : ''}"
                             style="width:${pct}%;background:${pct > 90 ? 'var(--expense)' : pct > 70 ? '#FFA726' : 'var(--primary)'}"></div>
                    </div>
                </div>
                <div class="cat-budget-amounts">
                    <div class="cat-budget-spent">¥${formatMoney(spent)}</div>
                    <div class="cat-budget-limit">/ ¥${formatMoney(limit)}</div>
                </div>
                <button class="cat-budget-delete" onclick="App.deleteCatBudget('${catId}')">&times;</button>
            </div>`;
        }).join('');
    }

    function editBudget() {
        document.getElementById('budgetAmount').value = state.budget || '';
        document.getElementById('budgetModal').classList.add('show');
        setTimeout(() => document.getElementById('budgetAmount').focus(), 300);
    }

    function closeBudgetModal() {
        document.getElementById('budgetModal').classList.remove('show');
    }

    function saveBudget() {
        const amount = parseFloat(document.getElementById('budgetAmount').value);
        state.budget = (amount > 0) ? amount : 0;
        save();
        closeBudgetModal();
        renderBudget();
        showToast(state.budget > 0 ? '预算已设置' : '预算已清除');
    }

    function addCategoryBudget() {
        const select = document.getElementById('catBudgetCategory');
        select.innerHTML = state.expenseCategories.map(c =>
            `<option value="${c.id}">${c.icon} ${c.name}</option>`
        ).join('');
        document.getElementById('catBudgetAmount').value = '';
        document.getElementById('catBudgetModal').classList.add('show');
    }

    function closeCatBudgetModal() {
        document.getElementById('catBudgetModal').classList.remove('show');
    }

    function saveCatBudget() {
        const catId = document.getElementById('catBudgetCategory').value;
        const amount = parseFloat(document.getElementById('catBudgetAmount').value);
        if (!catId || !amount || amount <= 0) {
            showToast('请填写完整信息');
            return;
        }
        state.categoryBudgets[catId] = amount;
        save();
        closeCatBudgetModal();
        renderBudget();
        showToast('分类预算已设置');
    }

    function deleteCatBudget(catId) {
        if (confirm('删除此分类预算？')) {
            delete state.categoryBudgets[catId];
            save();
            renderBudget();
            showToast('已删除');
        }
    }

    // ===== Settings =====
    function renderSettings() {
        // Profile stats
        const totalTrans = state.transactions.length;
        const days = new Set(state.transactions.map(t => t.date)).size;
        document.getElementById('profileStats').textContent =
            `共 ${totalTrans} 条记录 · ${days} 天`;

        // Theme grid
        const grid = document.getElementById('themeGrid');
        grid.innerHTML = THEME_COLORS.map(color => `
            <div class="theme-swatch ${state.themeColor === color ? 'active' : ''}"
                 style="background:${color}"
                 onclick="App.setThemeColor('${color}')"></div>
        `).join('');

        document.getElementById('opacitySlider').value = state.themeOpacity;

        // Category manager
        renderCategoryManager();
    }

    function renderCategoryManager() {
        const container = document.getElementById('categoryManager');
        const allCats = [
            ...state.expenseCategories.map(c => ({ ...c, type: 'expense' })),
            ...state.incomeCategories.map(c => ({ ...c, type: 'income' })),
        ];

        container.innerHTML = allCats.map(c => `
            <div class="category-item">
                <span class="cat-icon">${c.icon}</span>
                <span class="cat-name">${c.name} <small style="color:var(--text-secondary)">(${c.type === 'expense' ? '支出' : '收入'})</small></span>
                <button class="cat-delete" onclick="App.deleteCategory('${c.id}', '${c.type}')">&times;</button>
            </div>
        `).join('');
    }

    function addCategory() {
        const name = prompt('输入分类名称（2-4个字）：');
        if (!name || name.trim().length === 0) return;

        const icon = prompt('输入分类图标（emoji）：', '📌');
        if (!icon) return;

        const type = confirm('点击"确定"为支出分类，点击"取消"为收入分类') ? 'expense' : 'income';
        const id = 'custom_' + genId();

        const newCat = { id, name: name.trim(), icon };
        if (type === 'expense') {
            state.expenseCategories.push(newCat);
        } else {
            state.incomeCategories.push(newCat);
        }

        save();
        renderCategoryManager();
        showToast('分类已添加');
    }

    function deleteCategory(id, type) {
        if (confirm('确定删除此分类？相关记录不会被删除。')) {
            if (type === 'expense') {
                state.expenseCategories = state.expenseCategories.filter(c => c.id !== id);
            } else {
                state.incomeCategories = state.incomeCategories.filter(c => c.id !== id);
            }
            save();
            renderCategoryManager();
            showToast('已删除');
        }
    }

    // ===== Theme =====
    function setThemeColor(color) {
        state.themeColor = color;
        state.themeImage = null;
        document.documentElement.style.setProperty('--primary', color);
        document.documentElement.style.setProperty('--primary-light', lightenColor(color, 20));
        document.documentElement.style.setProperty('--primary-dark', darkenColor(color, 15));
        document.body.classList.remove('theme-bg');
        document.body.style.removeProperty('--bg-image');
        document.querySelector('meta[name="theme-color"]').content = color;
        save();
        renderSettings();
    }

    function uploadThemeImage() {
        document.getElementById('themeImageInput').click();
    }

    function handleThemeImage(event) {
        const file = event.target.files[0];
        if (!file) return;

        // Resize image to reduce storage
        const reader = new FileReader();
        reader.onload = (e) => {
            const img = new Image();
            img.onload = () => {
                const canvas = document.createElement('canvas');
                const maxW = 480;
                const ratio = Math.min(maxW / img.width, maxW / img.height, 1);
                canvas.width = img.width * ratio;
                canvas.height = img.height * ratio;
                const ctx = canvas.getContext('2d');
                ctx.drawImage(img, 0, 0, canvas.width, canvas.height);
                const dataUrl = canvas.toDataURL('image/jpeg', 0.6);
                state.themeImage = dataUrl;
                applyThemeImage();
                save();
                showToast('背景已更新');
            };
            img.src = e.target.result;
        };
        reader.readAsDataURL(file);
    }

    function applyThemeImage() {
        if (state.themeImage) {
            document.body.classList.add('theme-bg');
            document.body.style.setProperty('--bg-opacity', state.themeOpacity / 100);
            // Apply via pseudo-element
            const style = document.getElementById('themeBgStyle') || document.createElement('style');
            style.id = 'themeBgStyle';
            style.textContent = `body.theme-bg::before { background-image: url('${state.themeImage}'); }`;
            if (!style.parentNode) document.head.appendChild(style);
        }
    }

    function setThemeOpacity(val) {
        state.themeOpacity = parseInt(val);
        document.body.style.setProperty('--bg-opacity', state.themeOpacity / 100);
        save();
    }

    function lightenColor(hex, percent) {
        const num = parseInt(hex.slice(1), 16);
        const r = Math.min(255, (num >> 16) + Math.round(255 * percent / 100));
        const g = Math.min(255, ((num >> 8) & 0x00FF) + Math.round(255 * percent / 100));
        const b = Math.min(255, (num & 0x0000FF) + Math.round(255 * percent / 100));
        return `#${(r << 16 | g << 8 | b).toString(16).padStart(6, '0')}`;
    }

    function darkenColor(hex, percent) {
        const num = parseInt(hex.slice(1), 16);
        const r = Math.max(0, (num >> 16) - Math.round(255 * percent / 100));
        const g = Math.max(0, ((num >> 8) & 0x00FF) - Math.round(255 * percent / 100));
        const b = Math.max(0, (num & 0x0000FF) - Math.round(255 * percent / 100));
        return `#${(r << 16 | g << 8 | b).toString(16).padStart(6, '0')}`;
    }

    // ===== Data Management =====
    function exportData() {
        const data = {
            version: 1,
            exportDate: new Date().toISOString(),
            transactions: state.transactions,
            expenseCategories: state.expenseCategories,
            incomeCategories: state.incomeCategories,
            budget: state.budget,
            categoryBudgets: state.categoryBudgets,
        };

        const blob = new Blob([JSON.stringify(data, null, 2)], { type: 'application/json' });
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `记账本_${getMonthKey(new Date())}.json`;
        a.click();
        URL.revokeObjectURL(url);
        showToast('数据已导出');
    }

    function importData() {
        document.getElementById('importFileInput').click();
    }

    function handleImport(event) {
        const file = event.target.files[0];
        if (!file) return;

        const reader = new FileReader();
        reader.onload = (e) => {
            try {
                const data = JSON.parse(e.target.result);
                if (!data.transactions) throw new Error('Invalid format');

                if (confirm(`发现 ${data.transactions.length} 条记录，是否导入？（将与现有数据合并）`)) {
                    // Merge - avoid duplicates by id
                    const existingIds = new Set(state.transactions.map(t => t.id));
                    const newTrans = data.transactions.filter(t => !existingIds.has(t.id));
                    state.transactions.push(...newTrans);

                    if (data.expenseCategories) state.expenseCategories = data.expenseCategories;
                    if (data.incomeCategories) state.incomeCategories = data.incomeCategories;
                    if (data.budget) state.budget = data.budget;
                    if (data.categoryBudgets) state.categoryBudgets = { ...state.categoryBudgets, ...data.categoryBudgets };

                    save();
                    renderHome();
                    showToast(`已导入 ${newTrans.length} 条新记录`);
                }
            } catch (err) {
                showToast('导入失败：文件格式不正确');
            }
        };
        reader.readAsText(file);
        event.target.value = '';
    }

    function clearAllData() {
        if (confirm('确定要清空所有数据吗？此操作不可恢复！')) {
            if (confirm('再次确认：删除所有记账数据？')) {
                state.transactions = [];
                state.budget = 0;
                state.categoryBudgets = {};
                save();
                renderHome();
                showToast('数据已清空');
            }
        }
    }

    // ===== Init =====
    function init() {
        load();

        // Apply saved theme
        if (state.themeColor !== '#6C63FF') {
            document.documentElement.style.setProperty('--primary', state.themeColor);
            document.documentElement.style.setProperty('--primary-light', lightenColor(state.themeColor, 20));
            document.documentElement.style.setProperty('--primary-dark', darkenColor(state.themeColor, 15));
        }
        if (state.themeImage) {
            applyThemeImage();
        }

        // Set today's date
        renderHome();
    }

    // Start
    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', init);
    } else {
        init();
    }

    // ===== Public API =====
    return {
        switchPage,
        prevMonth,
        nextMonth,
        filterTransactions,
        openAddModal,
        editTransaction,
        closeModal,
        setTransType,
        selectCat,
        saveTransaction,
        switchStatsType,
        editBudget,
        closeBudgetModal,
        saveBudget,
        addCategoryBudget,
        closeCatBudgetModal,
        saveCatBudget,
        deleteCatBudget,
        setThemeColor,
        uploadThemeImage,
        handleThemeImage,
        setThemeOpacity,
        addCategory,
        deleteCategory,
        exportData,
        importData,
        handleImport,
        clearAllData,
    };
})();
