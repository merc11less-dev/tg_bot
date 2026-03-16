<template>
  <div class="app" :class="{ 'dark-theme': isDark }">
    <!-- Шапка -->
    <header class="header">
      <h1>💰 Личный бюджет</h1>
      <button class="close-btn" @click="closeApp">✕</button>
    </header>

    <!-- Навигация -->
    <nav class="nav">
      <button
        class="nav-btn"
        :class="{ active: currentTab === 'main' }"
        @click="currentTab = 'main'"
      >
        📊 Главная
      </button>
      <button
        class="nav-btn"
        :class="{ active: currentTab === 'stats' }"
        @click="currentTab = 'stats'; loadStats()"
      >
        📈 Статистика
      </button>
    </nav>

    <!-- Основной контент -->
    <main class="content">
      <!-- Главная вкладка -->
      <div v-if="currentTab === 'main'" class="main-tab">
        <!-- Бюджет -->
        <div class="budget-card">
          <h2>💰 Бюджет</h2>
          <div class="budget-amount">{{ formatMoney(userData.budget) }} ₽</div>

          <div class="stats">
            <div class="stat-row">
              <span>За месяц:</span>
              <div class="stat-values">
                <span class="spent">-{{ formatMoney(userData.spent_month) }} ₽</span>
                <span class="balance">{{ formatMoney(userData.balance_month) }} ₽</span>
              </div>
            </div>
            <div class="stat-row">
              <span>За неделю:</span>
              <div class="stat-values">
                <span class="spent">-{{ formatMoney(userData.spent_week) }} ₽</span>
                <span class="balance">{{ formatMoney(userData.balance_week) }} ₽</span>
              </div>
            </div>
            <div class="stat-row">
              <span>За день:</span>
              <span class="spent">-{{ formatMoney(userData.spent_day) }} ₽</span>
            </div>
          </div>
        </div>

        <!-- Кнопки действий -->
        <div class="actions">
          <button class="action-btn large" @click="showAddExpense = true">
            <span class="emoji">💸</span>
            Записать траты
          </button>

          <button class="action-btn" @click="showSetBudget = true">
            <span class="emoji">💰</span>
            Установить бюджет
          </button>

          <button class="action-btn warning" @click="confirmResetWeek">
            <span class="emoji">🔄</span>
            Обнулить неделю
          </button>

          <button class="action-btn warning" @click="confirmResetMonth">
            <span class="emoji">🔄</span>
            Обнулить месяц
          </button>
        </div>
      </div>

      <!-- Статистика -->
      <div v-if="currentTab === 'stats'" class="stats-tab">
        <h2>📊 Статистика по категориям</h2>

        <div v-if="loading.stats" class="loading">
          Загрузка...
        </div>

        <div v-else-if="Object.keys(categoryStats).length === 0" class="empty">
          Пока нет трат
        </div>

        <div v-else class="categories-list">
          <div
            v-for="(amount, category) in sortedStats"
            :key="category"
            class="category-item"
          >
            <span class="category-name">{{ category }}</span>
            <span class="category-amount">{{ formatMoney(amount) }} ₽</span>
          </div>

          <div class="total">
            <span>Итого:</span>
            <span>{{ formatMoney(totalSpent) }} ₽</span>
          </div>
        </div>
      </div>
    </main>

    <!-- Модальное окно: Добавить трату -->
    <div v-if="showAddExpense" class="modal" @click.self="showAddExpense = false">
      <div class="modal-content">
        <h3>💸 Добавить трату</h3>

        <div class="form-group">
          <label>Сумма</label>
          <input
            v-model="expenseForm.amount"
            type="number"
            placeholder="0"
            min="1"
            autofocus
          >
        </div>

        <div class="form-group">
          <label>Категория</label>
          <input
            v-model="expenseForm.category"
            type="text"
            placeholder="Продукты, транспорт..."
          >
        </div>

        <div class="modal-actions">
          <button class="btn cancel" @click="showAddExpense = false">Отмена</button>
          <button
            class="btn save"
            @click="saveExpense"
            :disabled="saving"
          >
            {{ saving ? 'Сохранение...' : 'Сохранить' }}
          </button>
        </div>
      </div>
    </div>

    <!-- Модальное окно: Установить бюджет -->
    <div v-if="showSetBudget" class="modal" @click.self="showSetBudget = false">
      <div class="modal-content">
        <h3>💰 Установить бюджет</h3>

        <div class="form-group">
          <label>Сумма на месяц</label>
          <input
            v-model="budgetForm.amount"
            type="number"
            placeholder="0"
            min="0"
            autofocus
          >
        </div>

        <div class="modal-actions">
          <button class="btn cancel" @click="showSetBudget = false">Отмена</button>
          <button
            class="btn save"
            @click="saveBudget"
            :disabled="saving"
          >
            {{ saving ? 'Сохранение...' : 'Сохранить' }}
          </button>
        </div>
      </div>
    </div>

    <!-- Уведомления -->
    <div v-if="notification.show" class="notification" :class="notification.type">
      {{ notification.message }}
    </div>
  </div>
</template>

<script>
import { ref, reactive, computed, onMounted } from 'vue'

export default {
  setup() {
    // Telegram WebApp
    const tg = window.Telegram?.WebApp
    const userId = tg?.initDataUnsafe?.user?.id

    // Состояние
    const currentTab = ref('main')
    const isDark = ref(tg?.colorScheme === 'dark')
    const loading = reactive({ main: true, stats: false })
    const saving = ref(false)

    // Данные
    const userData = ref({
      budget: 0,
      spent_month: 0,
      balance_month: 0,
      spent_week: 0,
      balance_week: 0,
      spent_day: 0
    })

    const categoryStats = ref({})

    // UI состояние
    const showAddExpense = ref(false)
    const showSetBudget = ref(false)
    const notification = reactive({
      show: false,
      message: '',
      type: 'info'
    })

    // Формы
    const expenseForm = reactive({
      amount: null,
      category: ''
    })

    const budgetForm = reactive({
      amount: null
    })

    // Вычисляемые свойства
    const sortedStats = computed(() => {
      return Object.fromEntries(
        Object.entries(categoryStats.value).sort((a, b) => b[1] - a[1])
      )
    })

    const totalSpent = computed(() => {
      return Object.values(categoryStats.value).reduce((sum, val) => sum + val, 0)
    })

    // Методы
    const formatMoney = (amount) => {
      return new Intl.NumberFormat('ru-RU').format(amount || 0)
    }

    const showNotification = (message, type = 'success') => {
      notification.message = message
      notification.type = type
      notification.show = true
      setTimeout(() => {
        notification.show = false
      }, 3000)
    }

    const apiRequest = async (endpoint, options = {}) => {
      const defaultOptions = {
        headers: {
          'Content-Type': 'application/json',
          'X-Telegram-User-Id': userId
        }
      }

      const response = await fetch(`/api${endpoint}`, {
        ...defaultOptions,
        ...options
      })

      const data = await response.json()

      if (!data.success) {
        throw new Error(data.error || 'Произошла ошибка')
      }

      return data.data
    }

    const loadBudget = async () => {
      try {
        loading.main = true
        userData.value = await apiRequest('/budget')
      } catch (error) {
        showNotification(error.message, 'error')
      } finally {
        loading.main = false
      }
    }

    const loadStats = async () => {
      try {
        loading.stats = true
        const data = await apiRequest('/categories/stats')
        categoryStats.value = data.categories || {}
      } catch (error) {
        showNotification(error.message, 'error')
      } finally {
        loading.stats = false
      }
    }

    const saveExpense = async () => {
      if (!expenseForm.amount || expenseForm.amount <= 0) {
        showNotification('Введите корректную сумму', 'error')
        return
      }

      if (!expenseForm.category.trim()) {
        showNotification('Введите категорию', 'error')
        return
      }

      try {
        saving.value = true

        const data = await apiRequest('/expenses', {
          method: 'POST',
          body: JSON.stringify({
            amount: parseInt(expenseForm.amount),
            category: expenseForm.category.trim()
          })
        })

        // Обновляем данные
        userData.value = data.user
        categoryStats.value = data.categories

        showNotification(data.message || '✅ Трата добавлена')

        // Закрываем форму
        showAddExpense.value = false
        expenseForm.amount = null
        expenseForm.category = ''

      } catch (error) {
        showNotification(error.message, 'error')
      } finally {
        saving.value = false
      }
    }

    const saveBudget = async () => {
      if (!budgetForm.amount || budgetForm.amount < 0) {
        showNotification('Введите корректную сумму', 'error')
        return
      }

      try {
        saving.value = true

        const data = await apiRequest('/budget', {
          method: 'POST',
          body: JSON.stringify({
            amount: parseInt(budgetForm.amount)
          })
        })

        // Обновляем данные
        userData.value.budget = data.budget
        userData.value.balance_month = data.balance_month
        userData.value.balance_week = data.balance_week

        showNotification('💰 Бюджет установлен')

        // Закрываем форму
        showSetBudget.value = false
        budgetForm.amount = null

      } catch (error) {
        showNotification(error.message, 'error')
      } finally {
        saving.value = false
      }
    }

    const confirmResetWeek = () => {
      if (tg) {
        tg.showConfirm('Обнулить недельный период?', async (confirmed) => {
          if (confirmed) {
            await resetWeek()
          }
        })
      } else {
        if (confirm('Обнулить недельный период?')) {
          resetWeek()
        }
      }
    }

    const resetWeek = async () => {
      try {
        const data = await apiRequest('/reset/week', { method: 'POST' })

        userData.value.spent_week = data.spent_week
        userData.value.balance_week = data.balance_week

        showNotification('✅ Неделя обнулена')
      } catch (error) {
        showNotification(error.message, 'error')
      }
    }

    const confirmResetMonth = () => {
      if (tg) {
        tg.showConfirm('Обнулить месячный период?', async (confirmed) => {
          if (confirmed) {
            await resetMonth()
          }
        })
      } else {
        if (confirm('Обнулить месячный период?')) {
          resetMonth()
        }
      }
    }

    const resetMonth = async () => {
      try {
        const data = await apiRequest('/reset/month', { method: 'POST' })

        userData.value.budget = data.budget
        userData.value.spent_month = data.spent_month
        userData.value.balance_month = data.balance_month

        showNotification('✅ Месяц обнулен')
      } catch (error) {
        showNotification(error.message, 'error')
      }
    }

    const closeApp = () => {
      if (tg) {
        tg.close()
      }
    }

    // Инициализация
    onMounted(() => {
      if (tg) {
        tg.expand()
        tg.ready()
      }

      loadBudget()
    })

    return {
      userId,
      currentTab,
      isDark,
      loading,
      saving,
      userData,
      categoryStats,
      showAddExpense,
      showSetBudget,
      notification,
      expenseForm,
      budgetForm,
      sortedStats,
      totalSpent,
      formatMoney,
      loadStats,
      saveExpense,
      saveBudget,
      confirmResetWeek,
      confirmResetMonth,
      closeApp
    }
  }
}
</script>

<style scoped>
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

.app {
  min-height: 100vh;
  background: var(--tg-theme-bg-color, #ffffff);
  color: var(--tg-theme-text-color, #000000);
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
}

.header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 16px;
  background: var(--tg-theme-header-bg-color, #ffffff);
  border-bottom: 1px solid var(--tg-theme-hint-color, #e0e0e0);
}

.header h1 {
  font-size: 20px;
  font-weight: 600;
}

.close-btn {
  background: none;
  border: none;
  font-size: 20px;
  color: var(--tg-theme-text-color, #000000);
  cursor: pointer;
  padding: 8px;
}

.nav {
  display: flex;
  gap: 8px;
  padding: 12px 16px;
  border-bottom: 1px solid var(--tg-theme-hint-color, #e0e0e0);
}

.nav-btn {
  flex: 1;
  padding: 10px;
  border: none;
  border-radius: 20px;
  background: var(--tg-theme-secondary-bg-color, #f0f0f0);
  color: var(--tg-theme-text-color, #000000);
  font-size: 14px;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.2s;
}

.nav-btn.active {
  background: var(--tg-theme-button-color, #40a7e3);
  color: var(--tg-theme-button-text-color, #ffffff);
}

.content {
  padding: 16px;
}

.budget-card {
  background: var(--tg-theme-secondary-bg-color, #f5f5f5);
  border-radius: 16px;
  padding: 20px;
  margin-bottom: 20px;
}

.budget-card h2 {
  font-size: 14px;
  color: var(--tg-theme-hint-color, #666);
  margin-bottom: 8px;
}

.budget-amount {
  font-size: 32px;
  font-weight: 700;
  margin-bottom: 20px;
}

.stats {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.stat-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-size: 14px;
}

.stat-values {
  display: flex;
  gap: 16px;
}

.spent {
  color: #ff6b6b;
  font-weight: 500;
}

.balance {
  color: #51cf66;
  font-weight: 500;
}

.actions {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 8px;
}

.action-btn {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 16px 12px;
  border: none;
  border-radius: 12px;
  background: var(--tg-theme-button-color, #40a7e3);
  color: var(--tg-theme-button-text-color, #ffffff);
  font-size: 14px;
  cursor: pointer;
  transition: opacity 0.2s;
}

.action-btn.large {
  grid-column: span 2;
  flex-direction: row;
  gap: 8px;
  padding: 18px;
  font-size: 16px;
}

.action-btn.warning {
  background: #ff6b6b;
}

.emoji {
  font-size: 20px;
  margin-bottom: 4px;
}

.action-btn.large .emoji {
  margin-bottom: 0;
}

.action-btn:active {
  opacity: 0.7;
}

.stats-tab h2 {
  margin-bottom: 16px;
  font-size: 18px;
}

.categories-list {
  background: var(--tg-theme-secondary-bg-color, #f5f5f5);
  border-radius: 12px;
  padding: 12px;
}

.category-item {
  display: flex;
  justify-content: space-between;
  padding: 12px;
  border-bottom: 1px solid var(--tg-theme-hint-color, #ddd);
}

.category-item:last-child {
  border-bottom: none;
}

.category-name {
  font-weight: 500;
}

.category-amount {
  color: #ff6b6b;
}

.total {
  display: flex;
  justify-content: space-between;
  padding: 12px;
  margin-top: 8px;
  border-top: 2px solid var(--tg-theme-hint-color, #ddd);
  font-weight: bold;
}

/* Модальные окна */
.modal {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.5);
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 16px;
  z-index: 1000;
}

.modal-content {
  background: var(--tg-theme-bg-color, #ffffff);
  border-radius: 16px;
  padding: 24px;
  width: 100%;
  max-width: 400px;
}

.modal-content h3 {
  margin-bottom: 20px;
  font-size: 18px;
}

.form-group {
  margin-bottom: 16px;
}

.form-group label {
  display: block;
  margin-bottom: 6px;
  font-size: 14px;
  color: var(--tg-theme-hint-color, #666);
}

.form-group input {
  width: 100%;
  padding: 14px;
  border: 1px solid var(--tg-theme-hint-color, #ddd);
  border-radius: 8px;
  background: var(--tg-theme-secondary-bg-color, #f8f8f8);
  color: var(--tg-theme-text-color, #000000);
  font-size: 16px;
}

.modal-actions {
  display: flex;
  gap: 10px;
  margin-top: 24px;
}

.btn {
  flex: 1;
  padding: 14px;
  border: none;
  border-radius: 8px;
  font-size: 16px;
  cursor: pointer;
  transition: opacity 0.2s;
}

.btn.save {
  background: var(--tg-theme-button-color, #40a7e3);
  color: var(--tg-theme-button-text-color, #ffffff);
}

.btn.cancel {
  background: var(--tg-theme-secondary-bg-color, #f0f0f0);
  color: var(--tg-theme-text-color, #000000);
}

.btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

/* Уведомления */
.notification {
  position: fixed;
  bottom: 20px;
  left: 16px;
  right: 16px;
  padding: 16px;
  border-radius: 12px;
  background: #51cf66;
  color: white;
  text-align: center;
  font-weight: 500;
  z-index: 2000;
  animation: slideUp 0.3s ease;
}

.notification.error {
  background: #ff6b6b;
}

@keyframes slideUp {
  from {
    transform: translateY(100%);
    opacity: 0;
  }
  to {
    transform: translateY(0);
    opacity: 1;
  }
}

.loading {
  text-align: center;
  padding: 40px;
  color: var(--tg-theme-hint-color);
}

.empty {
  text-align: center;
  padding: 40px;
  color: var(--tg-theme-hint-color);
}
</style>