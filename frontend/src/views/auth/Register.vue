<template>
  <div class="auth-page">
    <div class="auth-card">
      <div class="auth-icon">📚</div>
      <h1 class="auth-title">Electronic Journal of a School Teacher</h1>
      <p class="auth-subtitle">Create your account</p>

      <form @submit.prevent="handleRegister" class="auth-form">
        <div class="form-row">
          <div class="form-group">
            <input
              v-model="form.firstName"
              type="text"
              placeholder="First name"
              required
              class="form-input"
            />
          </div>
          <div class="form-group">
            <input
              v-model="form.lastName"
              type="text"
              placeholder="Last name"
              required
              class="form-input"
            />
          </div>
        </div>

        <div class="form-group">
          <input
            v-model="form.email"
            type="email"
            placeholder="Email address"
            required
            class="form-input"
          />
        </div>

        <div class="form-group">
          <input
            v-model="form.password"
            type="password"
            placeholder="Password (min 6 characters)"
            required
            minlength="6"
            class="form-input"
          />
        </div>

        <div class="form-group">
          <input
            v-model="form.confirmPassword"
            type="password"
            placeholder="Confirm password"
            required
            class="form-input"
          />
        </div>

        <button
          type="submit"
          class="btn primary-btn"
          :disabled="isLoading"
        >
          {{ isLoading ? 'Creating account...' : 'Create Account' }}
        </button>
      </form>

      <p class="auth-footer">
        Already have an account?
        <router-link to="/login" class="link">Sign in</router-link>
      </p>
    </div>
  </div>
</template>

<script>
export default {
  name: 'Register',
  data() {
    return {
      form: {
        firstName: '',
        lastName: '',
        email: '',
        password: '',
        confirmPassword: ''
      },
      isLoading: false
    }
  },
  methods: {
    async handleRegister() {
      if (this.form.password !== this.form.confirmPassword) {
        alert('Passwords do not match!')
        return
      }
      try {
        this.isLoading = true
        // 模拟注册请求
        await new Promise(resolve => setTimeout(resolve, 1200))
        this.$router.push('/login')
        alert('Account created successfully! Please sign in.')
      } catch (err) {
        alert('Registration failed, please try again.')
      } finally {
        this.isLoading = false
      }
    }
  }
}
</script>

<style scoped>
/* 复用 Login.vue 的样式，仅补充差异 */
.auth-page {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background-color: #f8f9fa;
  font-family: 'Segoe UI', Roboto, sans-serif;
}

.auth-card {
  width: 100%;
  max-width: 560px;
  padding: 40px;
  background-color: white;
  border-radius: 16px;
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.06);
  text-align: center;
}

.auth-icon {
  font-size: 48px;
  margin-bottom: 16px;
}

.auth-title {
  font-size: 28px;
  font-weight: 700;
  color: #1e293b;
  margin: 0 0 8px;
}

.auth-subtitle {
  font-size: 18px;
  color: #64748b;
  margin: 0 0 32px;
}

.auth-form {
  display: flex;
  flex-direction: column;
  gap: 16px;
  margin-bottom: 24px;
}

.form-row {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 12px;
}

.form-group {
  width: 100%;
}

.form-input {
  width: 100%;
  padding: 14px 16px;
  border: 1px solid #e2e8f0;
  border-radius: 8px;
  font-size: 16px;
  box-sizing: border-box;
  transition: border-color 0.2s;
}

.form-input:focus {
  outline: none;
  border-color: #3b82f6;
}

.btn {
  padding: 14px;
  border-radius: 10px;
  border: none;
  font-size: 16px;
  font-weight: 600;
  cursor: pointer;
  transition: background-color 0.2s;
}

.primary-btn {
  background-color: #3b82f6;
  color: white;
}

.primary-btn:hover:not(:disabled) {
  background-color: #2563eb;
}

.primary-btn:disabled {
  opacity: 0.7;
  cursor: not-allowed;
}

.auth-footer {
  font-size: 14px;
  color: #64748b;
}

.link {
  color: #3b82f6;
  text-decoration: none;
  font-weight: 500;
}
</style>