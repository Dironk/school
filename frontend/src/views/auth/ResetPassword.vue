<template>
  <div class="auth-page">
    <div class="auth-card">
      <div class="auth-icon">🔄</div>
      <h1 class="auth-title">Reset Password</h1>
      <p class="auth-subtitle">
        Enter your new password below
      </p>

      <form @submit.prevent="handleResetPassword" class="auth-form">
        <div class="form-group">
          <input
            v-model="form.token"
            type="text"
            placeholder="Enter reset token (from email)"
            required
            class="form-input"
          />
        </div>

        <div class="form-group">
          <input
            v-model="form.newPassword"
            type="password"
            placeholder="New password (min 6 characters)"
            required
            minlength="6"
            class="form-input"
          />
        </div>

        <div class="form-group">
          <input
            v-model="form.confirmNewPassword"
            type="password"
            placeholder="Confirm new password"
            required
            class="form-input"
          />
        </div>

        <button
          type="submit"
          class="btn primary-btn"
          :disabled="isLoading"
        >
          {{ isLoading ? 'Resetting...' : 'Reset Password' }}
        </button>
      </form>

      <p class="auth-footer">
        <router-link to="/login" class="link">← Back to Sign In</router-link>
      </p>
    </div>
  </div>
</template>

<script>
export default {
  name: 'ResetPassword',
  data() {
    return {
      form: {
        token: '',
        newPassword: '',
        confirmNewPassword: ''
      },
      isLoading: false
    }
  },
  methods: {
    async handleResetPassword() {
      if (this.form.newPassword !== this.form.confirmNewPassword) {
        alert('Passwords do not match!')
        return
      }
      if (!this.form.token) {
        alert('Please enter the reset token from your email.')
        return
      }
      try {
        this.isLoading = true
        // 模拟重置密码
        await new Promise(resolve => setTimeout(resolve, 1200))
        alert('Password reset successfully! Please sign in with your new password.')
        this.$router.push('/login')
      } catch (err) {
        alert('Failed to reset password.')
      } finally {
        this.isLoading = false
      }
    }
  }
}
</script>

<style scoped>
/* 复用 Login.vue 的样式 */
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
  font-size: 16px;
  color: #64748b;
  margin: 0 0 32px;
  line-height: 1.5;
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