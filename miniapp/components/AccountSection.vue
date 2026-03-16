<template>
  <div class="account-section">
    <!-- Загрузка -->
    <div v-if="loading" class="loading">
      Загрузка...
    </div>

    <!-- Основной контент -->
    <div v-else class="budget-content">
      <!-- Баланс и бюджет -->
      <div class="budget-card">
        <h2>💰 Бюджет</h2>
        <div class="budget-amount">
          {{ formatMoney(userData.budget) }} ₽
        </div>

        <div class="stats-grid">
          <div class="stat-item">
            <span class="stat-label">За месяц:</span>
            <div class="stat-values">
              <span class="stat-spent">-{{ formatMoney(userData.sum_spend_month) }} ₽</span>
              <span class="stat-balance">{{ formatMoney(userData.cash_balance_month) }} ₽</span>
            </div>
          </div>

          <div class="stat-item">
            <span class="stat-label">За неделю:</span>
            <div class="stat-values">
              <span class="stat-spent">-{{ formatMoney(userData.sum_spend_week) }} ₽</span>
              <span class="stat-balance">{{ formatMoney(userData.cash_balance_week) }} ₽</span>
            </div>
          </div>

          <div class="stat-item">
            <span class="stat-label">За день:</span>
            <span class="stat-spent">-{{ formatMoney(userData.sum_spend_day) }} ₽</span>
          </div>
        </div>
      </div>

      <!-- Кнопки действий -->
      <div class="actions-grid">
        <button class="action-btn large" @click="showExpenseForm = true">
          <span class="btn-icon">💸</span>
          Записать траты
        </button>

        <button class="action-btn" @click="showSetBudget = true">
          <span class="btn-icon">💰</span>
          Установить бюджет
        </button>

        <button class="action-btn" @click="showStats = true">
          <span class="btn-icon">📈</span>
          Статистика
        </button>

        <button class="action-btn warning" @click="resetWeek">
          <span class="btn-icon">🔄</span>
          Обнулить неделю
        </button>

        <button class="action-btn warning" @click="resetMonth">
          <span class="btn-icon">🔄</span>
          Обнулить месяц
        </button>
      </div>

      <!-- Модальные окна -->

      <!-- Форма добавления траты -->
      <div v-if="showExpenseForm" class="modal">
        <div class="modal-content">
          <h3>💸 Добавить трату</h3>
          <input
            v-model="expenseAmount"
            type="number"
            placeholder="Сумма"
            class="modal-input"
          >
          <input
            v-model="expenseCategory"
            type="text"
            placeholder="Категория"
            class="modal-input"
          >
          <div class="modal-actions">
            <button class="modal-btn cancel" @click="closeExpenseForm">Отмена</button>
            <button class="modal-btn save" @click="saveExpense">Сохранить</button>
          </div>
        </div>
      </div>

      <!-- Форма установки бюджета -->
      <div v-if="showSetBudget" class="modal">
        <div class="modal-content">
          <h3>💰 Установить бюджет</h3>
          <input
            v-model="budgetAmount"
            type="number"
            placeholder="Сумма"
            class="modal-input"
          >
          <div class="modal-actions">
            <button class="modal-btn cancel" @click="showSetBudget = false">Отмена</button>
            <button class="modal-btn save" @click="saveBudget">Сохранить</button>
          </div>
        </div>
      </div>

      <!-- Статистика по категориям -->
      <div v-if="showStats" class="modal">
        <div class="modal-content stats-modal">
          <h3>📊 Статистика по категориям</h3>
          <div v-if="Object.keys(stats).length === 0" class="no-stats">
            Пока нет трат
          </div>
          <div v-else class="stats-list">
            <div
              v-for="(amount, category) in stats"
              :key="category"
              class="stat-row"
            >
              <span class="stat-category">{{ category }}</span>
              <span class="stat-amount">{{ formatMoney(amount) }} ₽</span>
            </div>
          </div>
          <button class="modal-btn close" @click="showStats = false">Закрыть</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
export default {
  props: {
    userId: {
      type: Number,
      required: true
    }
  },

  data() {
    return {
      loading: true,
      userData: {
        budget: 0,
        sum_spend_month: 0,
        cash_balance_month: 0,
        sum_spend_week: 0,
        cash_balance_week: 0,
        sum_spend_day: 0
      },
      stats: {},
      showExpenseForm: false,
      showSetBudget: false,
      showStats: false,
      expenseAmount: null,
      expenseCategory: '',
      budgetAmount: null
    }
  },

  async created() {
    await this.loadUserData()
    await this.loadStats()
    this.loading = false
  },

  methods: {
    formatMoney(amount) {
      return Number(amount).toLocaleString('ru-RU')
    },

    async loadUserData() {
      // TODO: Сделать реальный запрос к бэкенду
      // Пока заглушка с демо-данными
      this.userData = {
        budget: 50000,
        sum_spend_month: 23500,
        cash_balance_month: 26500,
        sum_spend_week: 8200,
        cash_balance_week: 7800,
        sum_spend_day: 1500
      }
    },

    async loadStats() {
      // TODO: Сделать реальный запрос к бэкенду
      this.stats = {
        'Продукты': 12500,
        'Транспорт': 3400,
        'Развлечения': 5600,
        'Одежда': 8000
      }
    },

    closeExpenseForm() {
      this.showExpenseForm = false
      this.expenseAmount = null
      this.expenseCategory = ''
    },

    async saveExpense() {
      if (!this.expenseAmount || !this.expenseCategory) {
        alert('Заполните все поля')
        return
      }

      // TODO: Отправить запрос на добавление траты
      console.log('Добавление траты:', {
        amount: this.expenseAmount,
        category: this.expenseCategory
      })

      // После успешного добавления
      await this.loadUserData()
      await this.loadStats()
      this.closeExpenseForm()

      // Показываем уведомление
      if (this.$tg) {
        this.$tg.showAlert('✅ Трата добавлена!')
      }
    },

    async saveBudget() {
      if (!this.budgetAmount) {
        alert('Введите сумму')
        return
      }

      // TODO: Отправить запрос на установку бюджета
      console.log('Установка бюджета:', this.budgetAmount)

      // После успешного сохранения
      await this.loadUserData()
      this.showSetBudget = false
      this.budgetAmount = null

      if (this.$tg) {
        this.$tg.showAlert('💰 Бюджет установлен!')
      }
    },

    async resetWeek() {
      if (this.$tg) {
        this.$tg.showConfirm('Обнулить недельный период?', async (confirmed) => {
          if (confirmed) {
            // TODO: Отправить запрос на обнуление недели
            await this.loadUserData()
            this.$tg.showAlert('✅ Неделя обнулена!')
          }
        })
      }
    },

    async resetMonth() {
      if (this.$tg) {
        this.$tg.showConfirm('Обнулить месячный период?', async (confirmed) => {
          if (confirmed) {
            // TODO: Отправить запрос на обнуление месяца
            await this.loadUserData()
            this.$tg.showAlert('✅ Месяц обнулен!')
          }
        })
      }
    }
  }
}
</script>

<style scoped>
.account-section {
  min-height: 100%;
}

.loading {
  text-align: center;
  padding: 40px;
  color: var(--tg-theme-hint-color);
}

.budget-card {
  background: var(--tg-theme-secondary-bg-color, #f5f5f5);
  border-radius: 16px;
  padding: 20px;
  margin-bottom: 20px;
}

.budget-card h2 {
  font-size: 16px;
  color: var(--tg-theme-hint-color, #666);
  margin-bottom: 8px;
}

.budget-amount {
  font-size: 32px;
  font-weight: 700;
  margin-bottom: 20px;
}

.stats-grid {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.stat-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-size: 14px;
}

.stat-label {
  color: var(--tg-theme-hint-color, #666);
}

.stat-values {
  display: flex;
  gap: 16px;
}

.stat-spent {
  color: #ff6b6b;
  font-weight: 500;
}

.stat-balance {
  color: #51cf66;
  font-weight: 500;
}

.actions-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 10px;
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

.btn-icon {
  font-size: 20px;
  margin-bottom: 4px;
}

.action-btn.large .btn-icon {
  margin-bottom: 0;
}

.action-btn:active {
  opacity: 0.7;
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
  padding: 20px;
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

.modal-input {
  width: 100%;
  padding: 14px;
  margin-bottom: 12px;
  border: 1px solid var(--tg-theme-hint-color, #dbdbdb);
  border-radius: 8px;
  background: var(--tg-theme-secondary-bg-color, #f8f8f8);
  color: var(--tg-theme-text-color, #000000);
  font-size: 16px;
}

.modal-actions {
  display: flex;
  gap: 10px;
  margin-top: 20px;
}

.modal-btn {
  flex: 1;
  padding: 14px;
  border: none;
  border-radius: 8px;
  font-size: 16px;
  cursor: pointer;
}

.modal-btn.save {
  background: var(--tg-theme-button-color, #40a7e3);
  color: var(--tg-theme-button-text-color, #ffffff);
}

.modal-btn.cancel {
  background: var(--tg-theme-secondary-bg-color, #f0f0f0);
  color: var(--tg-theme-text-color, #000000);
}

.modal-btn.close {
  background: var(--tg-theme-button-color, #40a7e3);
  color: var(--tg-theme-button-text-color, #ffffff);
  margin-top: 16px;
}

.stats-modal {
  max-height: 80vh;
  overflow-y: auto;
}

.stats-list {
  max-height: 400px;
  overflow-y: auto;
}

.stat-row {
  display: flex;
  justify-content: space-between;
  padding: 12px;
  border-bottom: 1px solid var(--tg-theme-hint-color, #eee);
}

.stat-category {
  font-weight: 500;
}

.stat-amount {
  color: #ff6b6b;
}

.no-stats {
  text-align: center;
  padding: 40px;
  color: var(--tg-theme-hint-color);
}
</style>