<template>
  <div class="auth-page">
    <div class="auth-card">
      <div class="auth-icon">📚</div>
      <h1 class="auth-title">Electronic Journal of a School Teacher</h1>
      <p class="auth-subtitle">Sign in to your account</p>

      <form @submit.prevent="handleLogin" class="auth-form">
        <div class="form-group">
          <input
            v-model="form.email"
            type="email"
            placeholder="Enter your email"
            required
            class="form-input"
          />
        </div>
        <div class="form-group">
          <input
            v-model="form.password"
            type="password"
            placeholder="Enter your password"
            required
            class="form-input"
          />
        </div>

        <div class="form-options">
          <label class="checkbox-label">
            <input v-model="rememberMe" type="checkbox" />
            <span>Remember me</span>
          </label>
          <router-link to="/forgot-password" class="forgot-link">
            Forgot password?
          </router-link>
        </div>

        <button
          type="submit"
          class="btn primary-btn"
          :disabled="isLoading"
        >
          {{ isLoading ? 'Signing in...' : 'Sign In' }}
        </button>
      </form>

      <p class="auth-footer">
        Don't have an account?
        <router-link to="/register" class="link">Create account</router-link>
      </p>
    </div>
  </div>
</template>

<script>
export default {
  name: 'Login',
  data() {
    return {
      form: {
        email: '',
        password: ''
      },
      rememberMe: true,
      isLoading: false
    }
  },
  methods: {
    async handleLogin() {
      try {
        this.isLoading = true
        // 模拟登录请求
        await new Promise(resolve => setTimeout(resolve, 1000))
        // 保存登录状态
        localStorage.setItem('userToken', 'demo-token-' + Date.now())
        if (this.rememberMe) {
          localStorage.setItem('rememberedEmail', this.form.email)
        }
        this.$router.push('/dashboard')
      } catch (err) {
        alert('Login failed, please check your credentials.')
      } finally {
        this.isLoading = false
      }
    }
  },
  mounted() {
    // 自动填充记住的邮箱
    const remembered = localStorage.getItem('rememberedEmail')
    if (remembered) {
      this.form.email = remembered
    }
  }
}
</script>

<style scoped>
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
  max-width: 480px;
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

.form-options {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin: 8px 0;
}

.checkbox-label {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 14px;
  color: #475569;
  cursor: pointer;
}

.forgot-link {
  font-size: 14px;
  color: #3b82f6;
  text-decoration: none;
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