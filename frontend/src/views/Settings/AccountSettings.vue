<template>
  <div class="account-settings-page">
    <!-- 顶部标题 -->
    <div class="page-header">
      <h1>Account Settings</h1>
      <p>Manage your profile, security, and preferences</p>
    </div>

    <!-- 设置标签页 -->
    <div class="settings-tabs">
      <button 
        class="tab-btn" 
        :class="{ active: activeTab === 'profile' }"
        @click="activeTab = 'profile'"
      >
        Personal Profile
      </button>
      <button 
        class="tab-btn" 
        :class="{ active: activeTab === 'password' }"
        @click="activeTab = 'password'"
      >
        Change Password
      </button>
      <button 
        class="tab-btn" 
        :class="{ active: activeTab === 'preferences' }"
        @click="activeTab = 'preferences'"
      >
        Preferences
      </button>
      <button 
        class="tab-btn danger-tab" 
        :class="{ active: activeTab === 'account' }"
        @click="activeTab = 'account'"
      >
        Account Management
      </button>
    </div>

    <!-- 个人资料设置 -->
    <div class="settings-card" v-if="activeTab === 'profile'">
      <h3 class="card-title">Personal Information</h3>
      <form @submit.prevent="updateProfile" class="settings-form">
        <div class="form-row">
          <div class="form-group">
            <label for="fullName">Full Name</label>
            <input 
              type="text" 
              id="fullName" 
              v-model="profileForm.fullName" 
              placeholder="Enter your full name"
              required
            >
          </div>
          <div class="form-group">
            <label for="email">Email Address</label>
            <input 
              type="email" 
              id="email" 
              v-model="profileForm.email" 
              placeholder="your.email@example.com"
              required
            >
          </div>
        </div>
        <div class="form-group">
          <label for="affiliation">Affiliation / Institution</label>
          <input 
            type="text" 
            id="affiliation" 
            v-model="profileForm.affiliation" 
            placeholder="University, School, or Organization"
          >
        </div>
        <div class="form-group">
          <label for="bio">Professional Bio (Optional)</label>
          <textarea 
            id="bio" 
            v-model="profileForm.bio" 
            placeholder="Brief professional background (max 200 characters)"
            maxlength="200"
            rows="3"
          ></textarea>
        </div>
        <div class="form-actions">
          <button type="button" class="btn btn-secondary" @click="resetProfileForm">
            Cancel
          </button>
          <button type="submit" class="btn btn-primary">
            Save Changes
          </button>
        </div>
      </form>
    </div>

    <!-- 密码修改 -->
    <div class="settings-card" v-if="activeTab === 'password'">
      <h3 class="card-title">Update Password</h3>
      <form @submit.prevent="changePassword" class="settings-form">
        <div class="form-group">
          <label for="currentPassword">Current Password</label>
          <input 
            type="password" 
            id="currentPassword" 
            v-model="passwordForm.currentPassword" 
            placeholder="Enter your current password"
            required
          >
        </div>
        <div class="form-group">
          <label for="newPassword">New Password</label>
          <input 
            type="password" 
            id="newPassword" 
            v-model="passwordForm.newPassword" 
            placeholder="Minimum 8 characters"
            required
            minlength="8"
          >
          <small class="form-hint">Use a mix of letters, numbers, and symbols for better security.</small>
        </div>
        <div class="form-group">
          <label for="confirmPassword">Confirm New Password</label>
          <input 
            type="password" 
            id="confirmPassword" 
            v-model="passwordForm.confirmPassword" 
            placeholder="Re-enter new password"
            required
          >
          <span class="error-text" v-if="passwordForm.confirmPassword && passwordForm.newPassword !== passwordForm.confirmPassword">
            Passwords do not match
          </span>
        </div>
        <div class="form-actions">
          <button type="button" class="btn btn-secondary" @click="resetPasswordForm">
            Cancel
          </button>
          <button type="submit" class="btn btn-primary" :disabled="passwordForm.newPassword !== passwordForm.confirmPassword">
            Update Password
          </button>
        </div>
      </form>
    </div>

    <!-- 偏好设置 -->
    <div class="settings-card" v-if="activeTab === 'preferences'">
      <h3 class="card-title">Account Preferences</h3>
      <form @submit.prevent="savePreferences" class="settings-form">
        <div class="form-group checkbox-item">
          <label>
            <input 
              type="checkbox" 
              v-model="preferencesForm.emailNotifications"
            >
            Receive email notifications for review status updates
          </label>
        </div>
        <div class="form-group checkbox-item">
          <label>
            <input 
              type="checkbox" 
              v-model="preferencesForm.autoSaveDrafts"
            >
            Auto-save journal drafts every 30 seconds
          </label>
        </div>
        <div class="form-group">
          <label for="defaultLanguage">Default Interface Language</label>
          <select id="defaultLanguage" v-model="preferencesForm.defaultLanguage">
            <option value="en">English</option>
            <option value="es">Español</option>
            <option value="fr">Français</option>
          </select>
        </div>
        <div class="form-actions">
          <button type="button" class="btn btn-secondary" @click="resetPreferencesForm">
            Cancel
          </button>
          <button type="submit" class="btn btn-primary">
            Save Preferences
          </button>
        </div>
      </form>
    </div>

    <!-- 账户管理 -->
    <div class="settings-card danger-card" v-if="activeTab === 'account'">
      <h3 class="card-title">Danger Zone</h3>
      <div class="account-info-block">
        <p><strong>Account ID:</strong> {{ userData.id || 'N/A' }}</p>
        <p><strong>Created:</strong> {{ formatDate(userData.createdAt) }}</p>
        <p><strong>Last Login:</strong> {{ formatDate(userData.lastLogin) }}</p>
      </div>
      <div class="danger-actions">
        <button class="btn btn-export" @click="exportAccountData">
          📤 Export All My Data
        </button>
        <button class="btn btn-deactivate" @click="deactivateAccount">
          ⚠️ Deactivate Account
        </button>
        <button class="btn btn-delete" @click="deleteAccount">
          🗑️ Permanently Delete Account
        </button>
      </div>
      <div class="warning-block">
        <p><strong>⚠️ Important:</strong></p>
        <ul>
          <li>Deactivating your account will disable access but retain your data for 30 days.</li>
          <li>Permanent deletion will erase all your journals, reviews, and personal data irreversibly.</li>
        </ul>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue';
import { useRouter } from 'vue-router';

const router = useRouter();

// 标签页状态
const activeTab = ref('profile');

// 用户数据
const userData = ref({
  id: '',
  fullName: 'Mr. Smith',
  email: '',
  affiliation: '',
  bio: '',
  createdAt: new Date().toISOString(),
  lastLogin: new Date().toISOString(),
  preferences: {
    emailNotifications: true,
    autoSaveDrafts: true,
    defaultLanguage: 'en'
  }
});

// 表单数据
const profileForm = ref({
  fullName: '',
  email: '',
  affiliation: '',
  bio: ''
});

const passwordForm = ref({
  currentPassword: '',
  newPassword: '',
  confirmPassword: ''
});

const preferencesForm = ref({
  emailNotifications: true,
  autoSaveDrafts: true,
  defaultLanguage: 'en'
});

// 加载用户数据
const loadUserData = () => {
  const savedUser = localStorage.getItem('currentUser');
  if (savedUser) {
    try {
      userData.value = JSON.parse(savedUser);
      profileForm.value = {
        fullName: userData.value.fullName || '',
        email: userData.value.email || '',
        affiliation: userData.value.affiliation || '',
        bio: userData.value.bio || ''
      };
      preferencesForm.value = { ...userData.value.preferences };
    } catch (e) {
      console.error('Failed to parse user data:', e);
      // 加载失败时使用默认值
      profileForm.value.fullName = userData.value.fullName;
    }
  } else {
    // 初始化默认表单数据
    profileForm.value.fullName = userData.value.fullName;
  }
};

// 格式化日期
const formatDate = (dateString) => {
  if (!dateString) return 'N/A';
  return new Date(dateString).toLocaleString('en-US', {
    year: 'numeric', month: 'short', day: 'numeric',
    hour: '2-digit', minute: '2-digit'
  });
};

// 更新个人资料
const updateProfile = () => {
  userData.value = { ...userData.value, ...profileForm.value, updatedAt: new Date().toISOString() };
  localStorage.setItem('currentUser', JSON.stringify(userData.value));
  alert('Profile updated successfully!');
};

const resetProfileForm = () => {
  profileForm.value = {
    fullName: userData.value.fullName || '',
    email: userData.value.email || '',
    affiliation: userData.value.affiliation || '',
    bio: userData.value.bio || ''
  };
};

// 修改密码
const changePassword = () => {
  const savedUser = JSON.parse(localStorage.getItem('currentUser') || '{}');
  // 简化验证：实际项目中应该用加密后的密码验证
  if (passwordForm.value.currentPassword !== (savedUser.rawPassword || '123456')) {
    alert('Current password is incorrect.');
    return;
  }
  userData.value.rawPassword = passwordForm.value.newPassword;
  localStorage.setItem('currentUser', JSON.stringify(userData.value));
  alert('Password updated successfully!');
  resetPasswordForm();
};

const resetPasswordForm = () => {
  passwordForm.value = { currentPassword: '', newPassword: '', confirmPassword: '' };
};

// 保存偏好
const savePreferences = () => {
  userData.value.preferences = { ...preferencesForm.value };
  localStorage.setItem('currentUser', JSON.stringify(userData.value));
  alert('Preferences saved!');
};

const resetPreferencesForm = () => {
  preferencesForm.value = { ...userData.value.preferences };
};

// 导出数据
const exportAccountData = () => {
  const data = {
    profile: userData.value,
    journals: JSON.parse(localStorage.getItem('submittedJournals') || '[]'),
    reviews: JSON.parse(localStorage.getItem('peerReviews') || '[]')
  };
  const blob = new Blob([JSON.stringify(data, null, 2)], { type: 'application/json' });
  const url = URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = url;
  a.download = `account-export-${new Date().toISOString().split('T')[0]}.json`;
  a.click();
  URL.revokeObjectURL(url);
  alert('Data exported successfully!');
};

// 停用账户
const deactivateAccount = () => {
  if (confirm('Deactivate your account? You can reactivate within 30 days.')) {
    userData.value.status = 'deactivated';
    localStorage.setItem('currentUser', JSON.stringify(userData.value));
    localStorage.removeItem('userToken');
    alert('Account deactivated.');
    router.push('/login');
  }
};

// 删除账户
const deleteAccount = () => {
  if (confirm('WARNING: This will permanently delete all your data. Continue?')) {
    localStorage.removeItem('currentUser');
    localStorage.removeItem('submittedJournals');
    localStorage.removeItem('peerReviews');
    localStorage.removeItem('userToken');
    alert('Account permanently deleted.');
    router.push('/login');
  }
};

// 初始化
onMounted(() => {
  loadUserData();
});
</script>

<style scoped>
.account-settings-page {
  max-width: 1000px;
  margin: 0 auto;
  padding: 20px 0;
  font-family: 'Segoe UI', Roboto, sans-serif;
}

/* 页面头部 */
.page-header {
  margin-bottom: 30px;
}

.page-header h1 {
  font-size: 28px;
  color: #1e293b;
  margin: 0 0 8px;
}

.page-header p {
  color: #64748b;
  margin: 0;
}

/* 标签页 */
.settings-tabs {
  display: flex;
  gap: 8px;
  margin-bottom: 24px;
  border-bottom: 1px solid #e2e8f0;
  padding-bottom: 8px;
}

.tab-btn {
  padding: 10px 20px;
  border: none;
  background: transparent;
  color: #64748b;
  font-weight: 500;
  cursor: pointer;
  border-bottom: 3px solid transparent;
  transition: all 0.2s;
}

.tab-btn.active {
  color: #3498db;
  border-bottom-color: #3498db;
}

.danger-tab {
  color: #ef4444;
  margin-left: auto;
}

.danger-tab.active {
  border-bottom-color: #ef4444;
}

/* 设置卡片 */
.settings-card {
  background-color: white;
  border-radius: 12px;
  box-shadow: 0 1px 3px rgba(0,0,0,0.1);
  padding: 24px;
  margin-bottom: 24px;
}

.danger-card {
  border: 1px solid #fee2e2;
}

.card-title {
  font-size: 18px;
  color: #1e293b;
  margin: 0 0 20px;
  padding-bottom: 12px;
  border-bottom: 1px solid #e2e8f0;
}

/* 表单样式 */
.settings-form {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.form-row {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 20px;
}

.form-group {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.form-group label {
  font-weight: 500;
  color: #1e293b;
  font-size: 14px;
}

.form-group input,
.form-group textarea,
.form-group select {
  padding: 10px 12px;
  border: 1px solid #e2e8f0;
  border-radius: 8px;
  font-size: 14px;
  font-family: inherit;
}

.form-group input:focus,
.form-group textarea:focus,
.form-group select:focus {
  outline: none;
  border-color: #3498db;
  box-shadow: 0 0 0 2px rgba(52, 152, 219, 0.1);
}

.form-hint {
  font-size: 12px;
  color: #64748b;
}

.error-text {
  font-size: 12px;
  color: #ef4444;
}

.checkbox-item {
  flex-direction: row;
  align-items: center;
  gap: 8px;
}

.form-actions {
  display: flex;
  gap: 12px;
  margin-top: 10px;
}

/* 按钮样式 */
.btn {
  padding: 10px 20px;
  border-radius: 8px;
  border: none;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.2s;
}

.btn-primary {
  background-color: #3498db;
  color: white;
}

.btn-primary:hover:not(:disabled) {
  background-color: #2980b9;
}

.btn-primary:disabled {
  background-color: #94a3b8;
  cursor: not-allowed;
}

.btn-secondary {
  background-color: #f1f5f9;
  color: #475569;
}

.btn-secondary:hover {
  background-color: #e2e8f0;
}

/* 危险操作区 */
.account-info-block {
  padding: 16px;
  background-color: #f8fafc;
  border-radius: 8px;
  margin-bottom: 20px;
}

.danger-actions {
  display: flex;
  flex-direction: column;
  gap: 12px;
  margin-bottom: 20px;
}

.btn-export {
  background-color: #eff6ff;
  color: #3498db;
}

.btn-deactivate {
  background-color: #fef3c7;
  color: #92400e;
}

.btn-delete {
  background-color: #fee2e2;
  color: #b91c1c;
}

.warning-block {
  padding: 16px;
  background-color: #fef2f2;
  border-left: 4px solid #ef4444;
  border-radius: 6px;
}

.warning-block p {
  margin: 0 0 8px;
  font-weight: 500;
  color: #b91c1c;
}

.warning-block ul {
  margin: 0;
  padding-left: 20px;
  color: #7f1d1d;
  font-size: 14px;
}

/* 响应式适配 */
@media (max-width: 768px) {
  .form-row {
    grid-template-columns: 1fr;
  }
  
  .settings-tabs {
    flex-wrap: wrap;
  }
  
  .danger-tab {
    margin-left: 0;
  }
}
</style>