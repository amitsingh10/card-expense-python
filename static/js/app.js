/**
 * Main application client controller for Expense Tracker
 */
document.addEventListener('DOMContentLoaded', () => {
  // Application State
  const state = {
    user: null,
    categories: [],
    transactions: [],
    cards: [],
    summary: null,
    currentPeriod: 'month',
    activeView: 'dashboard',
    customStartDate: '',
    customEndDate: '',
    filterType: 'ALL',
    filterCategory: '',
    searchQuery: '',
    formType: 'EXPENSE',
    donutChart: null,
    barChart: null,
  };

  // DOM Elements - Sections
  const authSection = document.getElementById('authSection');
  const appSection = document.getElementById('appSection');

  // DOM Elements - Auth
  const tabLoginBtn = document.getElementById('tabLoginBtn');
  const tabRegisterBtn = document.getElementById('tabRegisterBtn');
  const loginForm = document.getElementById('loginForm');
  const registerForm = document.getElementById('registerForm');
  const authErrorBanner = document.getElementById('authErrorBanner');
  const authErrorMsg = document.getElementById('authErrorMsg');
  const quickDemoBtn = document.getElementById('quickDemoBtn');
  const quickAdminBtn = document.getElementById('quickAdminBtn');
  const logoutBtn = document.getElementById('logoutBtn');

  // DOM Elements - Themes
  const themePaletteBtn = document.getElementById('themePaletteBtn');
  const themePaletteMenu = document.getElementById('themePaletteMenu');
  const themeModeToggleBtn = document.getElementById('themeModeToggleBtn');
  const themeSunIcon = document.getElementById('themeSunIcon');
  const themeMoonIcon = document.getElementById('themeMoonIcon');
  const accentBtns = document.querySelectorAll('.accent-btn');

  // DOM Elements - Admin Panel
  const adminPanelOpenBtn = document.getElementById('adminPanelOpenBtn');
  const userRoleBadge = document.getElementById('userRoleBadge');
  const adminModal = document.getElementById('adminModal');
  const closeAdminModalBtn = document.getElementById('closeAdminModalBtn');
  const doneAdminModalBtn = document.getElementById('doneAdminModalBtn');
  const adminMetricUsers = document.getElementById('adminMetricUsers');
  const adminMetricTx = document.getElementById('adminMetricTx');
  const adminMetricCreditsVol = document.getElementById('adminMetricCreditsVol');
  const adminMetricExpensesVol = document.getElementById('adminMetricExpensesVol');
  const adminUserCountBadge = document.getElementById('adminUserCountBadge');
  const adminUsersTableBody = document.getElementById('adminUsersTableBody');

  // DOM Elements - Navigation Views
  const navTabDashboard = document.getElementById('navTabDashboard');
  const navTabCards = document.getElementById('navTabCards');
  const navCardsBadge = document.getElementById('navCardsBadge');
  const cardsTotalCountBadge = document.getElementById('cardsTotalCountBadge');
  const dashboardView = document.getElementById('dashboardView');
  const cardsView = document.getElementById('cardsView');

  // DOM Elements - Credit Cards View
  const openAddCardModalBtn = document.getElementById('openAddCardModalBtn');
  const emptyAddCardBtn = document.getElementById('emptyAddCardBtn');
  const cardsGridContainer = document.getElementById('cardsGridContainer');
  const noCardsNotice = document.getElementById('noCardsNotice');

  // DOM Elements - Add Card Modal
  const addCardModal = document.getElementById('addCardModal');
  const closeAddCardModalBtn = document.getElementById('closeAddCardModalBtn');
  const cancelAddCardBtn = document.getElementById('cancelAddCardBtn');
  const addCardForm = document.getElementById('addCardForm');
  const addCardErrorBanner = document.getElementById('addCardErrorBanner');
  const addCardErrorMsg = document.getElementById('addCardErrorMsg');

  // DOM Elements - Cash Advance Modal
  const cashAdvanceModal = document.getElementById('cashAdvanceModal');
  const closeCashAdvanceModalBtn = document.getElementById('closeCashAdvanceModalBtn');
  const cancelCashAdvanceBtn = document.getElementById('cancelCashAdvanceBtn');
  const cashAdvanceForm = document.getElementById('cashAdvanceForm');
  const caCardSelect = document.getElementById('caCardSelect');
  const caAmountInput = document.getElementById('caAmountInput');
  const caDestInput = document.getElementById('caDestInput');
  const caFeePctInput = document.getElementById('caFeePctInput');
  const caRemainingBadge = document.getElementById('caRemainingBadge');
  const caCalcPrincipal = document.getElementById('caCalcPrincipal');
  const caCalcFee = document.getElementById('caCalcFee');
  const caCalcTotal = document.getElementById('caCalcTotal');
  const caCalcRemaining = document.getElementById('caCalcRemaining');
  const caCommentPreview = document.getElementById('caCommentPreview');
  const cashAdvanceErrorBanner = document.getElementById('cashAdvanceErrorBanner');
  const cashAdvanceErrorMsg = document.getElementById('cashAdvanceErrorMsg');

  // DOM Elements - Card Analysis Modal
  const cardAnalysisModal = document.getElementById('cardAnalysisModal');
  const closeCardAnalysisModalBtn = document.getElementById('closeCardAnalysisModalBtn');
  const doneCardAnalysisModalBtn = document.getElementById('doneCardAnalysisModalBtn');
  const analysisCardBadgeIcon = document.getElementById('analysisCardBadgeIcon');
  const analysisCardTitle = document.getElementById('analysisCardTitle');
  const analysisCardSubtitle = document.getElementById('analysisCardSubtitle');
  const analysisRemainingCredit = document.getElementById('analysisRemainingCredit');
  const analysisOutstandingBalance = document.getElementById('analysisOutstandingBalance');
  const analysisCreditLimit = document.getElementById('analysisCreditLimit');
  const analysisDueDate = document.getElementById('analysisDueDate');
  const analysisCyclesTableBody = document.getElementById('analysisCyclesTableBody');
  const analysisCategoryBreakdownContainer = document.getElementById('analysisCategoryBreakdownContainer');
  const analysisCardTransactionsContainer = document.getElementById('analysisCardTransactionsContainer');

  // DOM Elements - Admin Modal & Theming
  const adminTabOverviewBtn = document.getElementById('adminTabOverviewBtn');
  const adminTabThemeBtn = document.getElementById('adminTabThemeBtn');
  const adminOverviewSection = document.getElementById('adminOverviewSection');
  const adminThemeSection = document.getElementById('adminThemeSection');
  const adminThemeForm = document.getElementById('adminThemeForm');
  const adminThemeColorPicker = document.getElementById('adminThemeColorPicker');
  const adminThemeColorText = document.getElementById('adminThemeColorText');
  const adminFontColorPicker = document.getElementById('adminFontColorPicker');
  const adminFontColorText = document.getElementById('adminFontColorText');
  const adminThemeModeSelect = document.getElementById('adminThemeModeSelect');
  const adminCashAdvanceFeePctInput = document.getElementById('adminCashAdvanceFeePctInput');
  const adminCashAdvanceMinFeeInput = document.getElementById('adminCashAdvanceMinFeeInput');

  // DOM Elements - Header & User
  const userNameDisplay = document.getElementById('userNameDisplay');
  const userAvatar = document.getElementById('userAvatar');
  const headerInitialBalance = document.getElementById('headerInitialBalance');
  const openBalanceModalBtn = document.getElementById('openBalanceModalBtn');

  // DOM Elements - Period
  const periodBtns = document.querySelectorAll('.period-btn');
  const periodBadge = document.getElementById('periodBadge');
  const periodSubtitle = document.getElementById('periodSubtitle');
  const customDateContainer = document.getElementById('customDateContainer');
  const customStartDate = document.getElementById('customStartDate');
  const customEndDate = document.getElementById('customEndDate');
  const applyCustomDateBtn = document.getElementById('applyCustomDateBtn');

  // DOM Elements - Metric Cards
  const metricOpeningBalance = document.getElementById('metricOpeningBalance');
  const metricTotalCredits = document.getElementById('metricTotalCredits');
  const metricCreditsCount = document.getElementById('metricCreditsCount');
  const metricTotalExpenses = document.getElementById('metricTotalExpenses');
  const metricExpensesCount = document.getElementById('metricExpensesCount');
  const metricClosingBalance = document.getElementById('metricClosingBalance');
  const metricNetChange = document.getElementById('metricNetChange');

  // DOM Elements - Transaction Form
  const transactionForm = document.getElementById('transactionForm');
  const formTypeExpense = document.getElementById('formTypeExpense');
  const formTypeCredit = document.getElementById('formTypeCredit');
  const txAmount = document.getElementById('txAmount');
  const txDate = document.getElementById('txDate');
  const txCategory = document.getElementById('txCategory');
  const txCard = document.getElementById('txCard');
  const txDescription = document.getElementById('txDescription');
  const addTxBtnLabel = document.getElementById('addTxBtnLabel');

  // DOM Elements - Filters & List
  const filterSearchInput = document.getElementById('filterSearchInput');
  const filterTypeBtns = document.querySelectorAll('.filter-type-btn');
  const filterCategorySelect = document.getElementById('filterCategorySelect');
  const resetFiltersBtn = document.getElementById('resetFiltersBtn');
  const transactionsListContainer = document.getElementById('transactionsListContainer');
  const txCountBadge = document.getElementById('txCountBadge');
  const noTransactionsNotice = document.getElementById('noTransactionsNotice');

  // DOM Elements - Modals
  const balanceModal = document.getElementById('balanceModal');
  const closeBalanceModalBtn = document.getElementById('closeBalanceModalBtn');
  const cancelBalanceModalBtn = document.getElementById('cancelBalanceModalBtn');
  const updateBalanceForm = document.getElementById('updateBalanceForm');
  const modalInitialBalance = document.getElementById('modalInitialBalance');

  // -------------------------------------------------------------------------
  // Helpers
  // -------------------------------------------------------------------------
  function formatCurrency(amount) {
    const num = Number(amount) || 0;
    return new Intl.NumberFormat('en-IN', {
      style: 'currency',
      currency: 'INR',
      minimumFractionDigits: 2,
      maximumFractionDigits: 2,
    }).format(num);
  }

  function getTodayString() {
    const today = new Date();
    const yyyy = today.getFullYear();
    const mm = String(today.getMonth() + 1).padStart(2, '0');
    const dd = String(today.getDate()).padStart(2, '0');
    return `${yyyy}-${mm}-${dd}`;
  }

  function showToast(message, type = 'success') {
    const container = document.getElementById('toastContainer');
    const toast = document.createElement('div');
    const isError = type === 'error';
    const bgClass = isError ? 'bg-rose-900/90 border-rose-500 text-rose-200' : 'bg-slate-800/90 border-emerald-500 text-slate-100';
    const iconName = isError ? 'alert-triangle' : 'check-circle';

    toast.className = `flex items-center gap-2.5 px-4 py-3 rounded-xl border text-xs shadow-xl toast-enter pointer-events-auto backdrop-blur-md ${bgClass}`;
    toast.innerHTML = `
      <i data-lucide="${iconName}" class="w-4 h-4 shrink-0 ${isError ? 'text-rose-400' : 'text-emerald-400'}"></i>
      <span class="font-medium">${message}</span>
    `;
    container.appendChild(toast);
    lucide.createIcons();

    setTimeout(() => {
      toast.classList.replace('toast-enter', 'toast-exit');
      setTimeout(() => toast.remove(), 250);
    }, 3500);
  }

  function showAuthError(msg) {
    authErrorMsg.textContent = msg;
    authErrorBanner.classList.remove('hidden');
    lucide.createIcons();
  }

  function hideAuthError() {
    authErrorBanner.classList.add('hidden');
  }

  // -------------------------------------------------------------------------
  // Auth Flow
  // -------------------------------------------------------------------------
  tabLoginBtn.addEventListener('click', () => {
    tabLoginBtn.className = 'flex-1 py-2 text-sm font-semibold rounded-lg transition-all text-white bg-indigo-600 shadow-sm';
    tabRegisterBtn.className = 'flex-1 py-2 text-sm font-semibold rounded-lg transition-all text-slate-400 hover:text-slate-200';
    loginForm.classList.remove('hidden');
    registerForm.classList.add('hidden');
    hideAuthError();
  });

  tabRegisterBtn.addEventListener('click', () => {
    tabRegisterBtn.className = 'flex-1 py-2 text-sm font-semibold rounded-lg transition-all text-white bg-indigo-600 shadow-sm';
    tabLoginBtn.className = 'flex-1 py-2 text-sm font-semibold rounded-lg transition-all text-slate-400 hover:text-slate-200';
    registerForm.classList.remove('hidden');
    loginForm.classList.add('hidden');
    hideAuthError();
  });

  loginForm.addEventListener('submit', async (e) => {
    e.preventDefault();
    hideAuthError();
    const email = document.getElementById('loginEmail').value;
    const password = document.getElementById('loginPassword').value;

    try {
      const res = await API.auth.login(email, password);
      showToast(`Welcome back, ${res.user.name}!`);
      state.user = res.user;
      initAppSession();
    } catch (err) {
      showAuthError(err.message || 'Login failed. Please verify credentials.');
    }
  });

  registerForm.addEventListener('submit', async (e) => {
    e.preventDefault();
    hideAuthError();
    const name = document.getElementById('registerName').value;
    const email = document.getElementById('registerEmail').value;
    const password = document.getElementById('registerPassword').value;
    const initialBalance = parseFloat(document.getElementById('registerInitialBalance').value) || 0.0;

    try {
      const res = await API.auth.register(name, email, password, initialBalance);
      showToast('Account created successfully!');
      state.user = res.user;
      initAppSession();
    } catch (err) {
      showAuthError(err.message || 'Registration failed.');
    }
  });

  quickDemoBtn.addEventListener('click', () => {
    tabLoginBtn.click();
    document.getElementById('loginEmail').value = 'demo@expensetracker.com';
    document.getElementById('loginPassword').value = 'password123';
  });

  if (quickAdminBtn) {
    quickAdminBtn.addEventListener('click', () => {
      tabLoginBtn.click();
      document.getElementById('loginEmail').value = 'admin@expensetracker.com';
      document.getElementById('loginPassword').value = 'admin123456';
    });
  }

  logoutBtn.addEventListener('click', async () => {
    try {
      await API.auth.logout();
      state.user = null;
      showToast('Logged out successfully.');
      showAuthScreen();
    } catch (err) {
      console.error(err);
    }
  });

  function showAuthScreen() {
    appSection.classList.add('hidden');
    authSection.classList.remove('hidden');
    lucide.createIcons();
  }

  function showAppScreen() {
    authSection.classList.add('hidden');
    appSection.classList.remove('hidden');
    lucide.createIcons();
  }

  // -------------------------------------------------------------------------
  // Dashboard & Data Loading
  // -------------------------------------------------------------------------
  async function checkInitialSession() {
    try {
      const res = await API.auth.me();
      if (res && res.user) {
        state.user = res.user;
        initAppSession();
      } else {
        showAuthScreen();
      }
    } catch (err) {
      showAuthScreen();
    }
  }

  async function initAppSession() {
    showAppScreen();

    // Set user profile info
    userNameDisplay.textContent = state.user.name;
    userAvatar.textContent = state.user.name.charAt(0);
    headerInitialBalance.textContent = formatCurrency(state.user.initial_balance);
    modalInitialBalance.value = state.user.initial_balance.toFixed(2);

    // Admin privileges check
    if (state.user.is_admin) {
      adminPanelOpenBtn.classList.remove('hidden');
      adminPanelOpenBtn.classList.add('inline-flex');
      if (userRoleBadge) {
        userRoleBadge.textContent = 'Admin';
        userRoleBadge.className = 'text-[9px] text-amber-400 font-bold uppercase';
      }
    } else {
      adminPanelOpenBtn.classList.add('hidden');
      adminPanelOpenBtn.classList.remove('inline-flex');
      if (userRoleBadge) {
        userRoleBadge.textContent = 'Standard';
        userRoleBadge.className = 'text-[9px] text-indigo-400 font-semibold uppercase';
      }
    }

    // Default form date
    txDate.value = getTodayString();

    // Fetch categories, cards, summary, and transactions
    await Promise.all([
      loadCategories(),
      loadCards(),
      refreshDashboard(),
    ]);
    updateFormCategories();
  }

  async function loadCategories() {
    try {
      const res = await API.categories.list();
      state.categories = res.categories || [];
      populateCategoryFilter();
    } catch (err) {
      console.error('Failed to load categories', err);
    }
  }

  function populateCategoryFilter() {
    filterCategorySelect.innerHTML = '<option value="">All Categories</option>';
    state.categories.forEach((cat) => {
      const opt = document.createElement('option');
      opt.value = cat.id;
      opt.textContent = `${cat.type === 'EXPENSE' ? '📉' : '📈'} ${cat.name}`;
      filterCategorySelect.appendChild(opt);
    });
  }

  function updateFormCategories() {
    const filtered = state.categories.filter((c) => c.type === state.formType);
    txCategory.innerHTML = '';
    filtered.forEach((cat) => {
      const opt = document.createElement('option');
      opt.value = cat.id;
      opt.textContent = cat.name;
      txCategory.appendChild(opt);
    });
  }

  async function refreshDashboard() {
    await Promise.all([loadSummary(), loadTransactions(), loadCards()]);
  }

  async function loadSummary() {
    try {
      const res = await API.summary.get(
        state.currentPeriod,
        state.currentPeriod === 'custom' ? state.customStartDate : null,
        state.currentPeriod === 'custom' ? state.customEndDate : null
      );
      state.summary = res.summary;
      renderMetricCards(res.summary);
      renderCharts(res.summary);
    } catch (err) {
      console.error('Failed to load summary', err);
      showToast('Could not load summary data', 'error');
    }
  }

  function renderMetricCards(s) {
    if (!s) return;

    // 1. Opening Balance
    metricOpeningBalance.textContent = formatCurrency(s.opening_balance);

    // 2. Credits
    metricTotalCredits.textContent = `+${formatCurrency(s.total_credits)}`;
    metricCreditsCount.textContent = `${s.count_credits} incoming transaction${s.count_credits === 1 ? '' : 's'}`;

    // 3. Expenses
    metricTotalExpenses.textContent = `-${formatCurrency(s.total_expenses)}`;
    metricExpensesCount.textContent = `${s.count_expenses} outgoing transaction${s.count_expenses === 1 ? '' : 's'}`;

    // 4. Closing Balance
    metricClosingBalance.textContent = formatCurrency(s.closing_balance);
    const netSign = s.net_change >= 0 ? '+' : '';
    metricNetChange.textContent = `Net period change: ${netSign}${formatCurrency(s.net_change)}`;

    // Period range text subtitle
    if (s.start_date && s.end_date) {
      periodSubtitle.textContent = `Showing range: ${s.start_date} to ${s.end_date}`;
    } else {
      periodSubtitle.textContent = 'Showing all-time cumulative balances';
    }
  }

  async function loadTransactions() {
    try {
      const filters = {};
      if (state.filterType !== 'ALL') {
        filters.type = state.filterType;
      }
      if (state.filterCategory) {
        filters.category_id = state.filterCategory;
      }
      if (state.searchQuery) {
        filters.search = state.searchQuery;
      }

      // If viewing a constrained period, restrict transactions to date boundaries
      if (state.summary && state.summary.start_date && state.summary.end_date) {
        filters.start_date = state.summary.start_date;
        filters.end_date = state.summary.end_date;
      }

      const res = await API.transactions.list(filters);
      state.transactions = res.transactions || [];
      renderTransactionsList(state.transactions);
    } catch (err) {
      console.error('Failed to load transactions', err);
    }
  }

  function renderTransactionsList(list) {
    transactionsListContainer.innerHTML = '';
    txCountBadge.textContent = `${list.length} item${list.length === 1 ? '' : 's'}`;

    if (!list || list.length === 0) {
      noTransactionsNotice.classList.remove('hidden');
      return;
    }
    noTransactionsNotice.classList.add('hidden');

    list.forEach((tx) => {
      const isExpense = tx.type === 'EXPENSE';
      const item = document.createElement('div');
      item.className = 'py-3.5 px-2 hover:bg-slate-800/40 rounded-xl transition flex items-center justify-between gap-3 group';

      item.innerHTML = `
        <div class="flex items-center gap-3 min-w-0">
          <div class="w-9 h-9 rounded-xl flex items-center justify-center shrink-0" style="background-color: ${tx.category_color}25; color: ${tx.category_color}; border: 1px solid ${tx.category_color}40;">
            <i data-lucide="${tx.category_icon || 'tag'}" class="w-4 h-4"></i>
          </div>
          <div class="min-w-0">
            <div class="flex items-center gap-2">
              <span class="text-xs font-bold text-white truncate">${tx.description}</span>
              <span class="text-[10px] px-2 py-0.5 rounded-full font-medium" style="background-color: ${tx.category_color}20; color: ${tx.category_color};">
                ${tx.category_name}
              </span>
            </div>
            <div class="text-[11px] text-slate-400 mt-0.5">
              <span>${tx.date}</span>
              <span class="mx-1">•</span>
              <span class="${isExpense ? 'text-rose-400/80' : 'text-emerald-400/80'} uppercase text-[10px] font-semibold">${tx.type}</span>
            </div>
          </div>
        </div>

        <div class="flex items-center gap-3 shrink-0">
          <span class="text-sm font-extrabold ${isExpense ? 'text-rose-400' : 'text-emerald-400'}">
            ${isExpense ? '-' : '+'}${formatCurrency(tx.amount)}
          </span>
          <button data-id="${tx.id}" class="delete-tx-btn p-1.5 rounded-lg text-slate-500 hover:text-rose-400 hover:bg-rose-500/10 transition opacity-0 group-hover:opacity-100" title="Delete transaction">
            <i data-lucide="trash-2" class="w-3.5 h-3.5 pointer-events-none"></i>
          </button>
        </div>
      `;

      transactionsListContainer.appendChild(item);
    });

    lucide.createIcons();

    // Attach delete listeners
    document.querySelectorAll('.delete-tx-btn').forEach((btn) => {
      btn.addEventListener('click', async (e) => {
        const id = e.currentTarget.getAttribute('data-id');
        if (confirm('Are you sure you want to delete this transaction?')) {
          try {
            await API.transactions.delete(id);
            showToast('Transaction deleted');
            await refreshDashboard();
          } catch (err) {
            showToast('Failed to delete transaction', 'error');
          }
        }
      });
    });
  }

  // -------------------------------------------------------------------------
  // Visual Analytics Charts (Chart.js)
  // -------------------------------------------------------------------------
  function renderCharts(summary) {
    if (!summary) return;

    // 1. Category Donut Chart
    const donutCtx = document.getElementById('categoryDonutChart').getContext('2d');
    const noChartNotice = document.getElementById('noChartDataNotice');

    if (state.donutChart) {
      state.donutChart.destroy();
    }

    const categories = summary.category_breakdown || [];
    if (categories.length === 0) {
      noChartNotice.classList.remove('hidden');
    } else {
      noChartNotice.classList.add('hidden');
      const labels = categories.map((c) => c.name);
      const data = categories.map((c) => c.total);
      const bgColors = categories.map((c) => c.color);

      state.donutChart = new Chart(donutCtx, {
        type: 'doughnut',
        data: {
          labels,
          datasets: [
            {
              data,
              backgroundColor: bgColors,
              borderColor: '#0f172a',
              borderWidth: 2,
              hoverOffset: 6,
            },
          ],
        },
        options: {
          responsive: true,
          maintainAspectRatio: false,
          plugins: {
            legend: {
              position: 'right',
              labels: {
                color: '#cbd5e1',
                font: { size: 10, family: 'Plus Jakarta Sans' },
                boxWidth: 12,
                padding: 10,
              },
            },
            tooltip: {
              callbacks: {
                label: (context) => {
                  const val = context.raw || 0;
                  const item = categories[context.dataIndex];
                  return ` ${context.label}: ${formatCurrency(val)} (${item.percentage}%)`;
                },
              },
            },
          },
          cutout: '65%',
        },
      });
    }

    // 2. Timeline Activity Bar Chart
    const barCtx = document.getElementById('trendBarChart').getContext('2d');
    if (state.barChart) {
      state.barChart.destroy();
    }

    const timeline = summary.timeline || [];
    const dates = timeline.map((t) => t.date);
    const expenses = timeline.map((t) => t.expenses);
    const credits = timeline.map((t) => t.credits);

    state.barChart = new Chart(barCtx, {
      type: 'bar',
      data: {
        labels: dates,
        datasets: [
          {
            label: 'Credits (+)',
            data: credits,
            backgroundColor: '#10b981',
            borderRadius: 4,
          },
          {
            label: 'Expenses (-)',
            data: expenses,
            backgroundColor: '#f43f5e',
            borderRadius: 4,
          },
        ],
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        scales: {
          x: {
            grid: { display: false },
            ticks: { color: '#64748b', font: { size: 9 } },
          },
          y: {
            grid: { color: 'rgba(51, 65, 85, 0.4)' },
            ticks: {
              color: '#64748b',
              font: { size: 9 },
              callback: (val) => `₹${val}`,
            },
          },
        },
        plugins: {
          legend: {
            position: 'top',
            labels: {
              color: '#cbd5e1',
              font: { size: 10, family: 'Plus Jakarta Sans' },
              boxWidth: 10,
            },
          },
        },
      },
    });
  }

  // -------------------------------------------------------------------------
  // Period Controls
  // -------------------------------------------------------------------------
  periodBtns.forEach((btn) => {
    btn.addEventListener('click', () => {
      periodBtns.forEach((b) => {
        b.className = 'period-btn px-3 py-1.5 text-xs font-semibold rounded-lg transition text-slate-400 hover:text-slate-200';
      });
      btn.className = 'period-btn px-3 py-1.5 text-xs font-semibold rounded-lg transition bg-indigo-600 text-white shadow-sm';

      const period = btn.getAttribute('data-period');
      state.currentPeriod = period;

      const labels = {
        month: 'This Month',
        week: 'This Week',
        last_month: 'Last Month',
        all: 'All Time',
        custom: 'Custom Range',
      };
      periodBadge.textContent = labels[period] || period;

      if (period === 'custom') {
        customDateContainer.classList.remove('hidden');
      } else {
        customDateContainer.classList.add('hidden');
        refreshDashboard();
      }
    });
  });

  applyCustomDateBtn.addEventListener('click', () => {
    if (!customStartDate.value || !customEndDate.value) {
      showToast('Please select both start and end dates', 'error');
      return;
    }
    state.customStartDate = customStartDate.value;
    state.customEndDate = customEndDate.value;
    refreshDashboard();
  });

  // -------------------------------------------------------------------------
  // Transaction Form Handling
  // -------------------------------------------------------------------------
  formTypeExpense.addEventListener('click', () => {
    state.formType = 'EXPENSE';
    formTypeExpense.className = 'py-2 text-xs font-bold rounded-lg transition text-white bg-rose-600 shadow-sm flex items-center justify-center gap-1.5';
    formTypeCredit.className = 'py-2 text-xs font-bold rounded-lg transition text-slate-400 hover:text-slate-200 flex items-center justify-center gap-1.5';
    addTxBtnLabel.textContent = 'Record Expense';
    updateFormCategories();
  });

  formTypeCredit.addEventListener('click', () => {
    state.formType = 'CREDIT';
    formTypeCredit.className = 'py-2 text-xs font-bold rounded-lg transition text-white bg-emerald-600 shadow-sm flex items-center justify-center gap-1.5';
    formTypeExpense.className = 'py-2 text-xs font-bold rounded-lg transition text-slate-400 hover:text-slate-200 flex items-center justify-center gap-1.5';
    addTxBtnLabel.textContent = 'Record Credit';
    updateFormCategories();
  });

  transactionForm.addEventListener('submit', async (e) => {
    e.preventDefault();
    const amount = parseFloat(txAmount.value);
    const category_id = parseInt(txCategory.value, 10);
    const date = txDate.value;
    const description = txDescription.value.trim();
    const card_id = txCard && txCard.value ? parseInt(txCard.value, 10) : null;

    if (!amount || amount <= 0) {
      showToast('Amount must be greater than zero', 'error');
      return;
    }
    if (!category_id) {
      showToast('Please select a category', 'error');
      return;
    }

    try {
      await API.transactions.create({
        type: state.formType,
        amount,
        category_id,
        date,
        description,
        card_id: card_id || undefined,
      });

      showToast(`${state.formType === 'EXPENSE' ? 'Expense' : 'Credit'} recorded successfully!`);

      // Reset form fields
      txAmount.value = '';
      txDescription.value = '';
      if (txCard) txCard.value = '';
      txDate.value = getTodayString();

      // Refresh dashboard, cards & charts
      await refreshDashboard();
    } catch (err) {
      showToast(err.message || 'Failed to record transaction', 'error');
    }
  });

  // -------------------------------------------------------------------------
  // Search & Filters Handling
  // -------------------------------------------------------------------------
  filterSearchInput.addEventListener('input', (e) => {
    state.searchQuery = e.target.value;
    loadTransactions();
  });

  filterTypeBtns.forEach((btn) => {
    btn.addEventListener('click', () => {
      filterTypeBtns.forEach((b) => {
        b.className = 'filter-type-btn flex-1 py-1.5 rounded-lg font-semibold transition text-slate-400 hover:text-white';
      });
      btn.className = 'filter-type-btn flex-1 py-1.5 rounded-lg font-semibold transition text-white bg-indigo-600';

      state.filterType = btn.getAttribute('data-type');
      loadTransactions();
    });
  });

  filterCategorySelect.addEventListener('change', (e) => {
    state.filterCategory = e.target.value;
    loadTransactions();
  });

  resetFiltersBtn.addEventListener('click', () => {
    filterSearchInput.value = '';
    state.searchQuery = '';
    state.filterType = 'ALL';
    state.filterCategory = '';
    filterCategorySelect.value = '';

    filterTypeBtns.forEach((b) => {
      b.className = b.getAttribute('data-type') === 'ALL'
        ? 'filter-type-btn flex-1 py-1.5 rounded-lg font-semibold transition text-white bg-indigo-600'
        : 'filter-type-btn flex-1 py-1.5 rounded-lg font-semibold transition text-slate-400 hover:text-white';
    });

    loadTransactions();
  });

  // -------------------------------------------------------------------------
  // Update Baseline Balance Modal
  // -------------------------------------------------------------------------
  openBalanceModalBtn.addEventListener('click', () => {
    modalInitialBalance.value = state.user.initial_balance.toFixed(2);
    balanceModal.classList.remove('hidden');
    lucide.createIcons();
  });

  function closeBalanceModal() {
    balanceModal.classList.add('hidden');
  }

  closeBalanceModalBtn.addEventListener('click', closeBalanceModal);
  cancelBalanceModalBtn.addEventListener('click', closeBalanceModal);

  updateBalanceForm.addEventListener('submit', async (e) => {
    e.preventDefault();
    const newBal = parseFloat(modalInitialBalance.value);
    if (isNaN(newBal)) {
      showToast('Please enter a valid balance', 'error');
      return;
    }

    try {
      const res = await API.auth.updateInitialBalance(newBal);
      state.user = res.user;
      headerInitialBalance.textContent = formatCurrency(res.user.initial_balance);
      closeBalanceModal();
      showToast('Baseline balance updated!');
      await refreshDashboard();
    } catch (err) {
      showToast(err.message || 'Failed to update balance', 'error');
    }
  });

  // -------------------------------------------------------------------------
  // Theme & Accent Palette Switching
  // -------------------------------------------------------------------------
  const ACCENT_PALETTES = {
    indigo: { primary: '#6366f1', hover: '#4f46e5', glow: 'rgba(99, 102, 241, 0.25)' },
    emerald: { primary: '#10b981', hover: '#059669', glow: 'rgba(16, 185, 129, 0.25)' },
    ocean: { primary: '#0284c7', hover: '#0369a1', glow: 'rgba(2, 132, 199, 0.25)' },
    rose: { primary: '#f43f5e', hover: '#e11d48', glow: 'rgba(244, 63, 94, 0.25)' },
    amber: { primary: '#f59e0b', hover: '#d97706', glow: 'rgba(245, 158, 11, 0.25)' },
    purple: { primary: '#8b5cf6', hover: '#7c3aed', glow: 'rgba(139, 92, 246, 0.25)' },
  };

  function getContrastYIQ(hexcolor) {
    if (!hexcolor || typeof hexcolor !== 'string') return '#ffffff';
    const cleanHex = hexcolor.replace('#', '');
    if (cleanHex.length !== 6) return '#ffffff';
    const r = parseInt(cleanHex.substr(0, 2), 16);
    const g = parseInt(cleanHex.substr(2, 2), 16);
    const b = parseInt(cleanHex.substr(4, 2), 16);
    const yiq = (r * 299 + g * 587 + b * 114) / 1000;
    return yiq >= 150 ? '#0f172a' : '#ffffff';
  }

  function applyAdminThemeSettings(settings) {
    if (!settings) return;
    const themeColor = settings.admin_theme_color || '#6366f1';
    const fontColor = settings.admin_font_color || '#f8fafc';
    const accentTextColor = getContrastYIQ(themeColor);

    document.documentElement.style.setProperty('--admin-theme-color', themeColor);
    document.documentElement.style.setProperty('--admin-font-color', fontColor);
    document.documentElement.style.setProperty('--accent-primary', themeColor);
    document.documentElement.style.setProperty('--accent-hover', themeColor + 'ee');
    document.documentElement.style.setProperty('--accent-glow', themeColor + '33');
    document.documentElement.style.setProperty('--accent-text', accentTextColor);
    document.documentElement.style.setProperty('--app-text', fontColor);

    const styleEl = document.getElementById('adminAppThemeVariables');
    if (styleEl) {
      styleEl.textContent = `
        :root {
          --admin-theme-color: ${themeColor};
          --admin-font-color: ${fontColor};
          --accent-primary: ${themeColor};
          --accent-hover: ${themeColor}ee;
          --accent-glow: ${themeColor}33;
          --accent-text: ${accentTextColor};
          --app-text: ${fontColor};
        }
      `;
    }
  }

  async function initTheme() {
    const savedMode = localStorage.getItem('theme_mode');
    const savedAccent = localStorage.getItem('theme_accent');

    try {
      const res = await API.settings.getTheme();
      if (res && res.settings) {
        applyAdminThemeSettings(res.settings);
        if (!savedMode && res.settings.admin_theme_mode) {
          applyThemeMode(res.settings.admin_theme_mode);
        }
      }
    } catch (e) {
      console.warn('Could not fetch server theme settings', e);
    }

    if (savedMode) {
      applyThemeMode(savedMode);
    }
    if (savedAccent) {
      applyThemeAccent(savedAccent);
    }
  }

  function applyThemeMode(mode) {
    if (mode === 'light') {
      document.documentElement.classList.add('light-mode');
      document.body.classList.add('light-mode');
      if (themeSunIcon) themeSunIcon.classList.remove('hidden');
      if (themeMoonIcon) themeMoonIcon.classList.add('hidden');
    } else {
      document.documentElement.classList.remove('light-mode');
      document.body.classList.remove('light-mode');
      if (themeSunIcon) themeSunIcon.classList.add('hidden');
      if (themeMoonIcon) themeMoonIcon.classList.remove('hidden');
    }
    localStorage.setItem('theme_mode', mode);
  }

  function applyThemeAccent(accent) {
    document.documentElement.setAttribute('data-accent', accent);
    localStorage.setItem('theme_accent', accent);

    const p = ACCENT_PALETTES[accent];
    if (p) {
      document.documentElement.style.setProperty('--accent-primary', p.primary);
      document.documentElement.style.setProperty('--accent-hover', p.hover);
      document.documentElement.style.setProperty('--accent-glow', p.glow);
      document.documentElement.style.setProperty('--accent-text', getContrastYIQ(p.primary));
    }
  }

  if (themeModeToggleBtn) {
    themeModeToggleBtn.addEventListener('click', () => {
      const isLight = document.documentElement.classList.contains('light-mode');
      applyThemeMode(isLight ? 'dark' : 'light');
      showToast(`Switched to ${isLight ? 'Dark' : 'Light'} theme`);
    });
  }

  if (themePaletteBtn && themePaletteMenu) {
    themePaletteBtn.addEventListener('click', (e) => {
      e.stopPropagation();
      themePaletteMenu.classList.toggle('hidden');
    });

    document.addEventListener('click', (e) => {
      if (!themePaletteMenu.contains(e.target) && e.target !== themePaletteBtn) {
        themePaletteMenu.classList.add('hidden');
      }
    });

    accentBtns.forEach((btn) => {
      btn.addEventListener('click', () => {
        const accent = btn.getAttribute('data-accent');
        applyThemeAccent(accent);
        themePaletteMenu.classList.add('hidden');
        showToast(`Theme changed to ${accent.charAt(0).toUpperCase() + accent.slice(1)}`);
      });
    });
  }

  // -------------------------------------------------------------------------
  // Admin Panel Handling
  // -------------------------------------------------------------------------
  if (adminPanelOpenBtn) {
    adminPanelOpenBtn.addEventListener('click', async () => {
      adminModal.classList.remove('hidden');
      lucide.createIcons();
      await loadAdminData();
    });
  }

  function closeAdminModal() {
    adminModal.classList.add('hidden');
  }

  if (closeAdminModalBtn) closeAdminModalBtn.addEventListener('click', closeAdminModal);
  if (doneAdminModalBtn) doneAdminModalBtn.addEventListener('click', closeAdminModal);

  async function loadAdminData() {
    try {
      const [metricsRes, usersRes] = await Promise.all([
        API.admin.metrics(),
        API.admin.users(),
      ]);

      const m = metricsRes.metrics || {};
      adminMetricUsers.textContent = m.total_users || 0;
      adminMetricTx.textContent = m.total_transactions || 0;
      adminMetricCreditsVol.textContent = formatCurrency(m.total_credits_volume || 0);
      adminMetricExpensesVol.textContent = formatCurrency(m.total_expenses_volume || 0);

      renderAdminUsersTable(usersRes.users || []);
    } catch (err) {
      showToast(err.message || 'Failed to load admin data', 'error');
    }
  }

  function renderAdminUsersTable(users) {
    adminUsersTableBody.innerHTML = '';
    adminUserCountBadge.textContent = `${users.length} account${users.length === 1 ? '' : 's'}`;

    users.forEach((u) => {
      const isSelf = state.user && state.user.id === u.id;
      const tr = document.createElement('tr');
      tr.className = 'hover:bg-slate-800/40 transition';

      tr.innerHTML = `
        <td class="py-3 px-4">
          <div class="font-bold text-white flex items-center gap-1.5">
            <span>${u.name}</span>
            ${isSelf ? '<span class="text-[9px] px-1.5 py-0.2 rounded bg-indigo-500/20 text-indigo-300 font-semibold">(You)</span>' : ''}
          </div>
          <div class="text-[11px] text-slate-400 font-mono">${u.email}</div>
        </td>
        <td class="py-3 px-4 font-semibold text-slate-200">
          ${formatCurrency(u.initial_balance)}
        </td>
        <td class="py-3 px-4">
          <div class="text-xs text-slate-300 font-medium">${u.transaction_count} txs</div>
          <div class="text-[10px] text-emerald-400 font-mono">+${formatCurrency(u.total_credits)}</div>
          <div class="text-[10px] text-rose-400 font-mono">-${formatCurrency(u.total_expenses)}</div>
        </td>
        <td class="py-3 px-4">
          <span class="inline-flex items-center px-2 py-0.5 rounded-full text-[10px] font-bold ${
            u.is_admin
              ? 'bg-amber-500/20 text-amber-300 border border-amber-500/30'
              : 'bg-slate-800 text-slate-400 border border-slate-700'
          }">
            ${u.is_admin ? 'Admin' : 'User'}
          </span>
        </td>
        <td class="py-3 px-4 text-slate-400 text-[11px]">
          ${u.created_at ? u.created_at.split(' ')[0] : '-'}
        </td>
        <td class="py-3 px-4 text-right">
          <div class="inline-flex items-center gap-2">
            ${
              !isSelf
                ? `
              <button data-id="${u.id}" class="admin-toggle-role-btn px-2 py-1 rounded-md text-[11px] font-medium bg-slate-800 hover:bg-slate-700 text-slate-200 border border-slate-700 transition" title="Toggle Admin status">
                ${u.is_admin ? 'Demote' : 'Make Admin'}
              </button>
              <button data-id="${u.id}" class="admin-delete-user-btn p-1.5 rounded-md text-slate-400 hover:text-rose-400 hover:bg-rose-500/10 transition" title="Delete User">
                <i data-lucide="trash-2" class="w-3.5 h-3.5 pointer-events-none"></i>
              </button>
            `
                : '<span class="text-[11px] text-slate-500 italic">Self</span>'
            }
          </div>
        </td>
      `;

      adminUsersTableBody.appendChild(tr);
    });

    lucide.createIcons();

    // Attach role toggle listeners
    document.querySelectorAll('.admin-toggle-role-btn').forEach((btn) => {
      btn.addEventListener('click', async (e) => {
        const userId = e.currentTarget.getAttribute('data-id');
        try {
          await API.admin.toggleRole(userId);
          showToast('User role updated!');
          await loadAdminData();
        } catch (err) {
          showToast(err.message || 'Failed to update role', 'error');
        }
      });
    });

    // Attach delete user listeners
    document.querySelectorAll('.admin-delete-user-btn').forEach((btn) => {
      btn.addEventListener('click', async (e) => {
        const userId = e.currentTarget.getAttribute('data-id');
        if (confirm('Are you sure you want to delete this user and all their transactions?')) {
          try {
            await API.admin.deleteUser(userId);
            showToast('User account deleted');
            await loadAdminData();
          } catch (err) {
            showToast(err.message || 'Failed to delete user', 'error');
          }
        }
      });
    });
  }

  // -------------------------------------------------------------------------
  // Navigation View Switching (Dashboard vs Credit Cards)
  // -------------------------------------------------------------------------
  function switchView(view) {
    state.activeView = view;
    if (view === 'cards') {
      dashboardView.classList.add('hidden');
      cardsView.classList.remove('hidden');
      navTabCards.className = 'flex items-center gap-2 px-3 py-1.5 rounded-lg text-xs font-semibold bg-indigo-600 text-white shadow-sm transition';
      navTabDashboard.className = 'flex items-center gap-2 px-3 py-1.5 rounded-lg text-xs font-semibold text-slate-400 hover:text-slate-200 transition';
      loadCards();
    } else {
      cardsView.classList.add('hidden');
      dashboardView.classList.remove('hidden');
      navTabDashboard.className = 'flex items-center gap-2 px-3 py-1.5 rounded-lg text-xs font-semibold bg-indigo-600 text-white shadow-sm transition';
      navTabCards.className = 'flex items-center gap-2 px-3 py-1.5 rounded-lg text-xs font-semibold text-slate-400 hover:text-slate-200 transition';
      refreshDashboard();
    }
    lucide.createIcons();
  }

  if (navTabDashboard) navTabDashboard.addEventListener('click', () => switchView('dashboard'));
  if (navTabCards) navTabCards.addEventListener('click', () => switchView('cards'));

  // -------------------------------------------------------------------------
  // Credit Cards Portfolio Management
  // -------------------------------------------------------------------------
  async function loadCards() {
    try {
      const res = await API.cards.list();
      state.cards = res.cards || [];

      // Update badges
      if (navCardsBadge) navCardsBadge.textContent = state.cards.length;
      if (cardsTotalCountBadge) {
        cardsTotalCountBadge.textContent = `${state.cards.length} Active Card${state.cards.length === 1 ? '' : 's'}`;
      }

      // Populate txCard dropdown in Add Transaction form
      if (txCard) {
        const curSelected = txCard.value;
        txCard.innerHTML = '<option value="">Cash / Bank Account</option>';
        state.cards.forEach((c) => {
          const opt = document.createElement('option');
          opt.value = c.id;
          opt.textContent = `💳 ${c.card_name} (${c.issuer} •••• ${c.last_four})`;
          txCard.appendChild(opt);
        });
        if (curSelected) txCard.value = curSelected;
      }

      // Populate caCardSelect in Cash Advance modal
      if (caCardSelect) {
        const curCaVal = caCardSelect.value;
        caCardSelect.innerHTML = '';
        state.cards.forEach((c) => {
          const opt = document.createElement('option');
          opt.value = c.id;
          opt.textContent = `${c.card_name} (${c.issuer} •••• ${c.last_four}) — Avail: ${formatCurrency(c.remaining_credit)}`;
          caCardSelect.appendChild(opt);
        });
        if (curCaVal && state.cards.some((c) => String(c.id) === String(curCaVal))) {
          caCardSelect.value = curCaVal;
        }
      }

      renderCardsGrid();
    } catch (err) {
      console.error('Failed to load credit cards', err);
    }
  }

  function renderCardsGrid() {
    if (!cardsGridContainer || !noCardsNotice) return;

    if (!state.cards || state.cards.length === 0) {
      cardsGridContainer.classList.add('hidden');
      noCardsNotice.classList.remove('hidden');
      cardsGridContainer.innerHTML = '';
      return;
    }

    noCardsNotice.classList.add('hidden');
    cardsGridContainer.classList.remove('hidden');
    cardsGridContainer.innerHTML = '';

    state.cards.forEach((card) => {
      const cardEl = document.createElement('div');
      cardEl.className = 'glass-card rounded-2xl p-5 shadow-xl border border-slate-800 flex flex-col justify-between space-y-4 hover:border-slate-700 transition relative overflow-hidden group';

      const color = card.color || '#6366f1';
      const utilPct = card.utilization_pct || 0;
      const utilColor = utilPct > 80 ? 'bg-rose-500' : utilPct > 50 ? 'bg-amber-500' : 'bg-emerald-500';

      cardEl.innerHTML = `
        <div>
          <div class="flex items-center justify-between mb-3">
            <div class="flex items-center gap-2.5">
              <div class="w-9 h-9 rounded-xl flex items-center justify-center font-bold text-white shadow-md shrink-0" style="background-color: ${color};">
                <i data-lucide="credit-card" class="w-4 h-4"></i>
              </div>
              <div class="min-w-0">
                <h3 class="text-sm font-bold text-white leading-tight truncate">${card.card_name}</h3>
                <span class="text-[10px] text-slate-400 font-semibold uppercase tracking-wider">${card.issuer}</span>
              </div>
            </div>
            <div class="flex items-center gap-1.5 shrink-0">
              <span class="text-[10px] px-2 py-0.5 rounded-full font-mono font-bold bg-slate-800/80 text-slate-300 border border-slate-700">
                •••• ${card.last_four}
              </span>
              <button data-id="${card.id}" class="delete-card-btn p-1.5 rounded-lg text-slate-500 hover:text-rose-400 hover:bg-rose-500/10 transition opacity-0 group-hover:opacity-100" title="Delete Card">
                <i data-lucide="trash-2" class="w-3.5 h-3.5 pointer-events-none"></i>
              </button>
            </div>
          </div>

          <!-- Remaining Available Credit Display -->
          <div class="p-3.5 rounded-xl bg-slate-900/90 border border-slate-800 space-y-1">
            <span class="text-[10px] font-semibold text-slate-400 uppercase tracking-wider">Remaining Available Credit</span>
            <div class="text-2xl font-black text-emerald-400 tracking-tight">
              ${formatCurrency(card.remaining_credit)}
            </div>
            <div class="flex items-center justify-between text-[11px] text-slate-400 pt-1 border-t border-slate-800/60">
              <span>Limit: <strong class="text-slate-200">${formatCurrency(card.credit_limit)}</strong></span>
              <span>Used: <strong class="text-rose-400">${formatCurrency(card.outstanding_balance)}</strong></span>
            </div>
          </div>

          <!-- Utilization Bar -->
          <div class="mt-3 space-y-1">
            <div class="flex items-center justify-between text-[10px] text-slate-400">
              <span>Credit Utilization</span>
              <span class="font-bold text-slate-300">${utilPct}%</span>
            </div>
            <div class="w-full bg-slate-800 rounded-full h-1.5 overflow-hidden">
              <div class="${utilColor} h-1.5 rounded-full transition-all duration-300" style="width: ${Math.min(100, utilPct)}%"></div>
            </div>
          </div>

          <!-- Billing Info Badges -->
          <div class="grid grid-cols-2 gap-2 mt-3 text-[10px]">
            <div class="p-2 rounded-lg bg-slate-900/60 border border-slate-800/80">
              <span class="text-slate-500 block">Statement Day</span>
              <span class="font-bold text-slate-300">${card.statement_closing_day}th of month</span>
            </div>
            <div class="p-2 rounded-lg bg-slate-900/60 border border-slate-800/80">
              <span class="text-slate-500 block">Payment Due</span>
              <span class="font-bold text-indigo-300">${card.payment_due_day}th of month</span>
            </div>
          </div>
        </div>

        <!-- Card Actions -->
        <div class="pt-3 border-t border-slate-800/80 grid grid-cols-2 gap-2">
          <button data-id="${card.id}" class="open-cash-advance-btn py-2 px-3 bg-amber-500/15 hover:bg-amber-500/25 text-amber-300 border border-amber-500/30 font-semibold rounded-xl text-[11px] flex items-center justify-center gap-1.5 transition">
            <i data-lucide="zap" class="w-3.5 h-3.5 pointer-events-none"></i>
            <span>Cash Advance</span>
          </button>
          <button data-id="${card.id}" class="open-bill-analysis-btn py-2 px-3 bg-indigo-600/20 hover:bg-indigo-600/30 text-indigo-300 border border-indigo-500/30 font-semibold rounded-xl text-[11px] flex items-center justify-center gap-1.5 transition">
            <i data-lucide="bar-chart-2" class="w-3.5 h-3.5 pointer-events-none"></i>
            <span>Bill Analysis</span>
          </button>
        </div>
      `;

      cardsGridContainer.appendChild(cardEl);
    });

    lucide.createIcons();

    // Attach card event listeners
    document.querySelectorAll('.open-cash-advance-btn').forEach((btn) => {
      btn.addEventListener('click', (e) => {
        const id = parseInt(e.currentTarget.getAttribute('data-id'), 10);
        openCashAdvanceModal(id);
      });
    });

    document.querySelectorAll('.open-bill-analysis-btn').forEach((btn) => {
      btn.addEventListener('click', (e) => {
        const id = parseInt(e.currentTarget.getAttribute('data-id'), 10);
        openCardAnalysisModal(id);
      });
    });

    document.querySelectorAll('.delete-card-btn').forEach((btn) => {
      btn.addEventListener('click', async (e) => {
        const id = parseInt(e.currentTarget.getAttribute('data-id'), 10);
        if (confirm('Are you sure you want to delete this credit card?')) {
          try {
            await API.cards.delete(id);
            showToast('Credit card removed.');
            await loadCards();
          } catch (err) {
            showToast(err.message || 'Failed to delete credit card', 'error');
          }
        }
      });
    });
  }

  // -------------------------------------------------------------------------
  // Add Credit Card Modal
  // -------------------------------------------------------------------------
  function openAddCardModal() {
    hideAddCardError();
    addCardForm.reset();
    document.getElementById('cardClosingDay').value = '15';
    document.getElementById('cardDueDay').value = '5';
    document.getElementById('cardFeePct').value = '2.5';
    addCardModal.classList.remove('hidden');
    lucide.createIcons();
  }

  function closeAddCardModal() {
    addCardModal.classList.add('hidden');
    hideAddCardError();
  }

  function showAddCardError(msg) {
    addCardErrorMsg.textContent = msg;
    addCardErrorBanner.classList.remove('hidden');
  }

  function hideAddCardError() {
    addCardErrorBanner.classList.add('hidden');
  }

  if (openAddCardModalBtn) openAddCardModalBtn.addEventListener('click', openAddCardModal);
  if (emptyAddCardBtn) emptyAddCardBtn.addEventListener('click', openAddCardModal);
  if (closeAddCardModalBtn) closeAddCardModalBtn.addEventListener('click', closeAddCardModal);
  if (cancelAddCardBtn) cancelAddCardBtn.addEventListener('click', closeAddCardModal);

  if (addCardForm) {
    addCardForm.addEventListener('submit', async (e) => {
      e.preventDefault();
      hideAddCardError();

      const card_name = document.getElementById('cardName').value.trim();
      const issuer = document.getElementById('cardIssuer').value.trim();
      const last_four = document.getElementById('cardLastFour').value.trim();
      const credit_limit = parseFloat(document.getElementById('cardCreditLimit').value);
      const statement_closing_day = parseInt(document.getElementById('cardClosingDay').value, 10);
      const payment_due_day = parseInt(document.getElementById('cardDueDay').value, 10);
      const cash_advance_fee_pct = parseFloat(document.getElementById('cardFeePct').value) || 2.5;
      const color = document.getElementById('cardColorSelect').value;

      if (!card_name) return showAddCardError('Card name/label is required.');
      if (!issuer) return showAddCardError('Card issuer is required.');
      if (!/^\d{4}$/.test(last_four)) return showAddCardError('Last four digits must be exactly 4 numeric digits.');
      if (!credit_limit || credit_limit <= 0) return showAddCardError('Credit limit must be greater than zero.');
      if (statement_closing_day < 1 || statement_closing_day > 31) return showAddCardError('Statement closing day must be between 1 and 31.');
      if (payment_due_day < 1 || payment_due_day > 31) return showAddCardError('Payment due day must be between 1 and 31.');

      try {
        await API.cards.create({
          card_name,
          issuer,
          last_four,
          credit_limit,
          statement_closing_day,
          payment_due_day,
          cash_advance_fee_pct,
          color,
        });

        showToast('Credit card added successfully!');
        closeAddCardModal();
        await loadCards();
      } catch (err) {
        showAddCardError(err.message || 'Failed to add credit card.');
      }
    });
  }

  // -------------------------------------------------------------------------
  // Cash Advance Modal Handling
  // -------------------------------------------------------------------------
  function openCashAdvanceModal(cardId) {
    hideCashAdvanceError();
    cashAdvanceForm.reset();

    if (!state.cards || state.cards.length === 0) {
      showToast('Please add a credit card first.', 'error');
      return;
    }

    if (cardId) {
      caCardSelect.value = cardId;
    } else if (state.cards[0]) {
      caCardSelect.value = state.cards[0].id;
    }

    const card = state.cards.find((c) => String(c.id) === String(caCardSelect.value)) || state.cards[0];
    if (card) {
      if (caFeePctInput) caFeePctInput.value = card.cash_advance_fee_pct || 2.5;
      if (caDestInput) caDestInput.value = 'Savings account';
    }

    updateCashAdvancePreview();
    cashAdvanceModal.classList.remove('hidden');
    lucide.createIcons();
  }

  function closeCashAdvanceModal() {
    cashAdvanceModal.classList.add('hidden');
    hideCashAdvanceError();
  }

  function showCashAdvanceError(msg) {
    cashAdvanceErrorMsg.textContent = msg;
    cashAdvanceErrorBanner.classList.remove('hidden');
  }

  function hideCashAdvanceError() {
    cashAdvanceErrorBanner.classList.add('hidden');
  }

  function updateCashAdvancePreview() {
    const cardId = parseInt(caCardSelect.value, 10);
    const card = state.cards.find((c) => c.id === cardId);
    if (!card) return;

    const amount = parseFloat(caAmountInput.value) || 0;
    const dest = (caDestInput.value || '').trim() || 'Savings account';
    const feePct = caFeePctInput ? parseFloat(caFeePctInput.value) || card.cash_advance_fee_pct || 2.5 : 2.5;
    const minFee = card.cash_advance_min_fee || 250.0;

    const calcFee = amount > 0 ? Math.max(minFee, amount * (feePct / 100)) : 0;
    const totalCharged = amount + calcFee;
    const remainingAfter = Math.max(0, card.remaining_credit - totalCharged);

    caRemainingBadge.textContent = `Available: ${formatCurrency(card.remaining_credit)}`;
    caCalcPrincipal.textContent = formatCurrency(amount);
    caCalcFee.textContent = `+${formatCurrency(calcFee)} (${feePct}% fee)`;
    caCalcTotal.textContent = formatCurrency(totalCharged);

    if (caCalcRemaining) {
      caCalcRemaining.textContent = formatCurrency(remainingAfter);
    }

    caCommentPreview.textContent = `Cash advance fee – transfer from ${card.issuer} ending ${card.last_four} to ${dest}`;
  }

  if (closeCashAdvanceModalBtn) closeCashAdvanceModalBtn.addEventListener('click', closeCashAdvanceModal);
  if (cancelCashAdvanceBtn) cancelCashAdvanceBtn.addEventListener('click', closeCashAdvanceModal);
  if (caCardSelect) caCardSelect.addEventListener('change', updateCashAdvancePreview);
  if (caAmountInput) caAmountInput.addEventListener('input', updateCashAdvancePreview);
  if (caDestInput) caDestInput.addEventListener('input', updateCashAdvancePreview);
  if (caFeePctInput) caFeePctInput.addEventListener('input', updateCashAdvancePreview);

  if (cashAdvanceForm) {
    cashAdvanceForm.addEventListener('submit', async (e) => {
      e.preventDefault();
      hideCashAdvanceError();

      const cardId = parseInt(caCardSelect.value, 10);
      const card = state.cards.find((c) => c.id === cardId);
      if (!card) return showCashAdvanceError('Please select a credit card.');

      const amount = parseFloat(caAmountInput.value);
      const destination_account = caDestInput.value.trim();
      const fee_pct = caFeePctInput ? parseFloat(caFeePctInput.value) : undefined;

      if (!amount || amount <= 0) return showCashAdvanceError('Amount must be greater than zero.');
      if (!destination_account) return showCashAdvanceError('Destination account is required.');

      try {
        await API.cards.cashAdvance(cardId, {
          amount,
          destination_account,
          fee_pct,
          date: getTodayString(),
        });

        showToast('Cash advance processed! Extra fee added to expenses.');
        closeCashAdvanceModal();
        await Promise.all([loadCards(), refreshDashboard()]);
      } catch (err) {
        showCashAdvanceError(err.message || 'Failed to process cash advance.');
      }
    });
  }

  // -------------------------------------------------------------------------
  // Card Bill Analysis & Spending Detail Modal
  // -------------------------------------------------------------------------
  async function openCardAnalysisModal(cardId) {
    try {
      const res = await API.cards.get(cardId);
      const data = res.analysis;
      if (!data) return;

      const card = data.card;
      analysisCardTitle.textContent = `${card.card_name} – Bill Analysis`;
      analysisCardSubtitle.textContent = `${card.issuer} ending ${card.last_four} • Statement Cycle & Spending Analytics`;
      analysisCardBadgeIcon.style.backgroundColor = card.color || '#6366f1';

      analysisRemainingCredit.textContent = formatCurrency(card.remaining_credit);
      analysisOutstandingBalance.textContent = formatCurrency(card.outstanding_balance);
      analysisCreditLimit.textContent = formatCurrency(card.credit_limit);
      analysisDueDate.textContent = data.current_cycle ? `${data.current_cycle.due_date}` : '-';

      // 1. Statement cycles table
      analysisCyclesTableBody.innerHTML = '';
      (data.statement_cycles || []).forEach((cycle) => {
        const tr = document.createElement('tr');
        tr.className = cycle.is_current ? 'bg-indigo-500/10 hover:bg-indigo-500/15 transition' : 'hover:bg-slate-800/40 transition';

        tr.innerHTML = `
          <td class="py-2.5 px-3">
            <span class="font-bold text-white flex items-center gap-1.5">
              ${cycle.cycle_name}
              ${cycle.is_current ? '<span class="text-[9px] px-1.5 py-0.2 rounded bg-indigo-500/30 text-indigo-300 font-bold uppercase">Active</span>' : ''}
            </span>
          </td>
          <td class="py-2.5 px-3 text-slate-400 text-[10px]">${cycle.start_date} → ${cycle.end_date}</td>
          <td class="py-2.5 px-3 text-rose-400 font-mono">${formatCurrency(cycle.total_spent)}</td>
          <td class="py-2.5 px-3 text-emerald-400 font-mono">${formatCurrency(cycle.payments_made)}</td>
          <td class="py-2.5 px-3 font-bold text-white font-mono">${formatCurrency(cycle.total_billed)}</td>
          <td class="py-2.5 px-3 text-amber-300 font-mono">${formatCurrency(cycle.minimum_amount_due)}</td>
          <td class="py-2.5 px-3 font-bold text-indigo-300 font-mono">${formatCurrency(cycle.full_amount_due)}</td>
          <td class="py-2.5 px-3 text-slate-300 font-mono">${cycle.due_date}</td>
        `;
        analysisCyclesTableBody.appendChild(tr);
      });

      // 2. Spending breakdown by category for this card
      analysisCategoryBreakdownContainer.innerHTML = '';
      const categories = data.spending_by_category || [];
      if (categories.length === 0) {
        analysisCategoryBreakdownContainer.innerHTML = `
          <div class="col-span-2 py-6 text-center text-xs text-slate-500">
            No spending recorded on this card yet.
          </div>
        `;
      } else {
        categories.forEach((cat) => {
          const catItem = document.createElement('div');
          catItem.className = 'p-3 rounded-xl bg-slate-900/80 border border-slate-800/80 space-y-1.5';
          catItem.innerHTML = `
            <div class="flex items-center justify-between">
              <div class="flex items-center gap-2">
                <div class="w-6 h-6 rounded-lg flex items-center justify-center shrink-0" style="background-color: ${cat.color}20; color: ${cat.color};">
                  <i data-lucide="${cat.icon || 'tag'}" class="w-3.5 h-3.5"></i>
                </div>
                <span class="text-xs font-bold text-white">${cat.name}</span>
              </div>
              <span class="text-xs font-bold text-white font-mono">${formatCurrency(cat.total)}</span>
            </div>
            <div class="w-full bg-slate-800 rounded-full h-1 overflow-hidden">
              <div class="h-1 rounded-full transition-all duration-300" style="width: ${cat.percentage}%; background-color: ${cat.color};"></div>
            </div>
            <div class="flex items-center justify-between text-[10px] text-slate-400">
              <span>${cat.count} transaction${cat.count === 1 ? '' : 's'}</span>
              <span>${cat.percentage}% of card spend</span>
            </div>
          `;
          analysisCategoryBreakdownContainer.appendChild(catItem);
        });
      }

      // 3. Card transaction list
      analysisCardTransactionsContainer.innerHTML = '';
      const txs = data.transactions || [];
      if (txs.length === 0) {
        analysisCardTransactionsContainer.innerHTML = `
          <div class="py-6 text-center text-xs text-slate-500">
            No transactions found for this card.
          </div>
        `;
      } else {
        txs.forEach((tx) => {
          const isExpense = tx.type === 'EXPENSE';
          const item = document.createElement('div');
          item.className = 'py-2.5 px-3 flex items-center justify-between gap-3 text-xs hover:bg-slate-800/40 transition';
          item.innerHTML = `
            <div class="flex items-center gap-2.5 min-w-0">
              <div class="w-7 h-7 rounded-lg flex items-center justify-center shrink-0" style="background-color: ${tx.category_color}25; color: ${tx.category_color};">
                <i data-lucide="${tx.category_icon || 'tag'}" class="w-3.5 h-3.5"></i>
              </div>
              <div class="min-w-0">
                <div class="flex items-center gap-1.5">
                  <span class="font-bold text-white truncate text-[11px]">${tx.description}</span>
                  ${tx.is_cash_advance ? '<span class="text-[9px] px-1.5 py-0.2 rounded bg-amber-500/20 text-amber-300 font-bold uppercase">Advance</span>' : ''}
                </div>
                <div class="text-[10px] text-slate-400">${tx.date} • ${tx.category_name}</div>
              </div>
            </div>
            <span class="font-extrabold font-mono shrink-0 ${isExpense ? 'text-rose-400' : 'text-emerald-400'}">
              ${isExpense ? '-' : '+'}${formatCurrency(tx.amount)}
            </span>
          `;
          analysisCardTransactionsContainer.appendChild(item);
        });
      }

      cardAnalysisModal.classList.remove('hidden');
      lucide.createIcons();
    } catch (err) {
      showToast(err.message || 'Failed to load card bill analysis', 'error');
    }
  }

  function closeCardAnalysisModal() {
    cardAnalysisModal.classList.add('hidden');
  }

  if (closeCardAnalysisModalBtn) closeCardAnalysisModalBtn.addEventListener('click', closeCardAnalysisModal);
  if (doneCardAnalysisModalBtn) doneCardAnalysisModalBtn.addEventListener('click', closeCardAnalysisModal);

  // -------------------------------------------------------------------------
  // Admin App-Wide Theming & Settings
  // -------------------------------------------------------------------------
  if (adminTabOverviewBtn && adminTabThemeBtn) {
    adminTabOverviewBtn.addEventListener('click', () => {
      adminTabOverviewBtn.className = 'py-2.5 px-3 border-b-2 border-indigo-500 text-white transition flex items-center gap-1.5';
      adminTabThemeBtn.className = 'py-2.5 px-3 border-b-2 border-transparent text-slate-400 hover:text-slate-200 transition flex items-center gap-1.5';
      adminOverviewSection.classList.remove('hidden');
      adminThemeSection.classList.add('hidden');
    });

    adminTabThemeBtn.addEventListener('click', async () => {
      adminTabThemeBtn.className = 'py-2.5 px-3 border-b-2 border-indigo-500 text-white transition flex items-center gap-1.5';
      adminTabOverviewBtn.className = 'py-2.5 px-3 border-b-2 border-transparent text-slate-400 hover:text-slate-200 transition flex items-center gap-1.5';
      adminThemeSection.classList.remove('hidden');
      adminOverviewSection.classList.add('hidden');
      await loadAdminThemeFormValues();
    });
  }

  function updateAdminLivePreview() {
    const headline = document.getElementById('adminPreviewHeadline');
    const button = document.getElementById('adminPreviewButton');
    const themeVal = adminThemeColorText ? adminThemeColorText.value.trim() : '#6366f1';
    const fontVal = adminFontColorText ? adminFontColorText.value.trim() : '#f8fafc';

    if (headline) headline.style.color = fontVal;
    if (button) {
      button.style.backgroundColor = themeVal;
      button.style.color = getContrastYIQ(themeVal);
    }
  }

  // Admin Color Pickers Sync
  if (adminThemeColorPicker && adminThemeColorText) {
    adminThemeColorPicker.addEventListener('input', (e) => {
      adminThemeColorText.value = e.target.value.toLowerCase();
      updateAdminLivePreview();
    });
    adminThemeColorText.addEventListener('input', (e) => {
      const val = e.target.value.trim();
      if (/^#[0-9A-Fa-f]{6}$/.test(val)) {
        adminThemeColorPicker.value = val;
      }
      updateAdminLivePreview();
    });
  }

  if (adminFontColorPicker && adminFontColorText) {
    adminFontColorPicker.addEventListener('input', (e) => {
      adminFontColorText.value = e.target.value.toLowerCase();
      updateAdminLivePreview();
    });
    adminFontColorText.addEventListener('input', (e) => {
      const val = e.target.value.trim();
      if (/^#[0-9A-Fa-f]{6}$/.test(val)) {
        adminFontColorPicker.value = val;
      }
      updateAdminLivePreview();
    });
  }

  // Admin Preset Palette Buttons
  document.querySelectorAll('.admin-preset-btn').forEach((btn) => {
    btn.addEventListener('click', () => {
      const themeVal = btn.getAttribute('data-theme');
      const fontVal = btn.getAttribute('data-font');

      if (adminThemeColorPicker) adminThemeColorPicker.value = themeVal;
      if (adminThemeColorText) adminThemeColorText.value = themeVal;
      if (adminFontColorPicker) adminFontColorPicker.value = fontVal;
      if (adminFontColorText) adminFontColorText.value = fontVal;

      updateAdminLivePreview();

      // Live dynamic preview directly in the app
      document.documentElement.style.setProperty('--accent-primary', themeVal);
      document.documentElement.style.setProperty('--accent-hover', themeVal + 'ee');
      document.documentElement.style.setProperty('--accent-glow', themeVal + '33');
      document.documentElement.style.setProperty('--app-text', fontVal);

      showToast(`Selected ${btn.querySelector('.font-bold').textContent} preset!`);
    });
  });

  async function loadAdminThemeFormValues() {
    try {
      const res = await API.settings.getTheme();
      const s = res.settings || {};
      if (s.admin_theme_color) {
        adminThemeColorPicker.value = s.admin_theme_color;
        adminThemeColorText.value = s.admin_theme_color;
      }
      if (s.admin_font_color) {
        adminFontColorPicker.value = s.admin_font_color;
        adminFontColorText.value = s.admin_font_color;
      }
      if (s.admin_theme_mode) {
        adminThemeModeSelect.value = s.admin_theme_mode;
      }
      if (s.cash_advance_fee_pct) {
        adminCashAdvanceFeePctInput.value = s.cash_advance_fee_pct;
      }
      if (s.cash_advance_min_fee) {
        adminCashAdvanceMinFeeInput.value = s.cash_advance_min_fee;
      }
      updateAdminLivePreview();
    } catch (err) {
      console.error('Could not load theme form values', err);
    }
  }

  if (adminThemeForm) {
    adminThemeForm.addEventListener('submit', async (e) => {
      e.preventDefault();
      const themeColor = adminThemeColorText.value.trim();
      const fontColor = adminFontColorText.value.trim();
      const themeMode = adminThemeModeSelect.value;
      const feePct = parseFloat(adminCashAdvanceFeePctInput.value);
      const minFee = parseFloat(adminCashAdvanceMinFeeInput.value);

      try {
        const res = await API.settings.adminUpdateTheme({
          admin_theme_color: themeColor,
          admin_font_color: fontColor,
          admin_theme_mode: themeMode,
          cash_advance_fee_pct: feePct,
          cash_advance_min_fee: minFee,
        });

        // Remove individual local accent override to reveal admin theme app-wide
        localStorage.removeItem('theme_accent');
        document.documentElement.removeAttribute('data-accent');

        applyAdminThemeSettings(res.settings);
        applyThemeMode(themeMode);
        updateAdminLivePreview();
        showToast('App-wide admin theme settings saved & applied to all users!');
      } catch (err) {
        showToast(err.message || 'Failed to update admin theme', 'error');
      }
    });
  }

  // -------------------------------------------------------------------------
  // Bootstrap Application
  // -------------------------------------------------------------------------
  initTheme();
  lucide.createIcons();
  checkInitialSession();
});
