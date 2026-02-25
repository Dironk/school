<template>
  <div class="dashboard-container">
    <!-- 欢迎头部 -->
    <div class="welcome-header">
      <h1>Welcome back, {{ userName }}!</h1>
      <p class="date-display">{{ currentDate }}</p>
    </div>

    <!-- 统计卡片 -->
    <div class="stats-grid">
      <div class="stat-card">
        <div class="stat-icon">📝</div>
        <div class="stat-info">
          <h3>Total Submissions</h3>
          <p class="stat-value">{{ totalSubmissions }}</p>
        </div>
      </div>
      <div class="stat-card">
        <div class="stat-icon">⏳</div>
        <div class="stat-info">
          <h3>Pending Review</h3>
          <p class="stat-value">{{ pendingReviewCount }}</p>
        </div>
      </div>
      <div class="stat-card">
        <div class="stat-icon">✅</div>
        <div class="stat-info">
          <h3>Reviewed</h3>
          <p class="stat-value">{{ completedReviewCount }}</p>
        </div>
      </div>
      <div class="stat-card">
        <div class="stat-icon">✅</div>
        <div class="stat-info">
          <h3>Accepted</h3>
          <p class="stat-value">{{ acceptedCount }}</p>
        </div>
      </div>
    </div>

    <!-- 最近活动 -->
    <div class="activity-section">
      <div class="section-header">
        <h2>Recent Activity</h2>
        <button class="view-all-btn" @click="router.push('/journals')">View All</button>
      </div>

      <!-- 空状态 -->
      <div class="empty-activity" v-if="recentActivities.length === 0">
        <p>No recent activity yet. Start by submitting a journal!</p>
        <button class="btn primary-btn" @click="router.push('/submissions/new')">
          Submit New Journal
        </button>
      </div>

      <!-- 活动列表 -->
      <div class="activity-list" v-else>
        <div class="activity-item" v-for="activity in recentActivities" :key="activity.id">
          <div class="activity-icon" :class="getActivityIconClass(activity.type)">
            {{ getActivityIcon(activity.type) }}
          </div>
          <div class="activity-content">
            <p class="activity-text" v-html="activity.content"></p>
            <p class="activity-time">{{ formatRelativeTime(activity.timestamp) }}</p>
          </div>
        </div>
      </div>
    </div>

    <!-- 快捷操作 -->
    <div class="quick-actions">
      <h2>Quick Actions</h2>
      <div class="actions-grid">
        <button class="action-btn" @click="router.push('/submissions/new')">
          <span class="action-icon">✍️</span>
          <span class="action-text">New Submission</span>
        </button>
        <button class="action-btn" @click="router.push('/submissions/drafts')">
          <span class="action-icon">📁</span>
          <span class="action-text">My Drafts</span>
        </button>
        <button class="action-btn" @click="router.push('/journals')">
          <span class="action-icon">📄</span>
          <span class="action-text">My Journals</span>
        </button>
        <button class="action-btn" @click="router.push('/review')">
          <span class="action-icon">🔍</span>
          <span class="action-text">Peer Review</span>
        </button>
      </div>
    </div>

    <!-- 新增：用户反馈模块 -->
    <div class="feedback-section">
      <div class="section-header">
        <h2>Feedback & Support</h2>
      </div>
      <form @submit.prevent="submitFeedback" class="feedback-form">
        <div class="form-group">
          <label for="feedbackType">Feedback Type</label>
          <select id="feedbackType" v-model="feedbackForm.type" required>
            <option value="">Select type</option>
            <option value="bug">Bug Report</option>
            <option value="feature">Feature Request</option>
            <option value="suggestion">Suggestion</option>
            <option value="support">Support Question</option>
          </select>
        </div>
        <div class="form-group">
          <label for="feedbackMessage">Your Feedback</label>
          <textarea 
            id="feedbackMessage" 
            v-model="feedbackForm.message" 
            placeholder="Please describe your feedback in detail..."
            rows="4"
            required
          ></textarea>
        </div>
        <div class="form-actions">
          <button type="submit" class="btn primary-btn">Submit Feedback</button>
        </div>
      </form>
    </div>

    <!-- 新增：版权信息底部 -->
    <footer class="dashboard-footer">
      <div class="footer-content">
        <div class="copyright">
          © {{ currentYear }} Electronic Journal System. All rights reserved.
        </div>
        <div class="footer-links">
          <a href="#" class="footer-link">Privacy Policy</a>
          <a href="#" class="footer-link">Terms of Service</a>
          <a href="#" class="footer-link">Contact Us</a>
        </div>
      </div>
    </footer>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue';
import { useRouter } from 'vue-router';

const router = useRouter();

// 基础状态
const userName = ref('Author'); // 可替换为实际登录用户名
const currentDate = ref('');
const currentYear = ref(new Date().getFullYear()); // 版权年份
const journals = ref<any[]>([]);
const peerReviews = ref<any[]>([]);
const recentActivities = ref<any[]>([]);

// 新增：反馈表单状态
const feedbackForm = ref({
  type: '',
  message: ''
});

// 初始化日期
const initDate = () => {
  const now = new Date();
  currentDate.value = now.toLocaleDateString('en-US', {
    weekday: 'long',
    year: 'numeric',
    month: 'long',
    day: 'numeric'
  });
  
  // 从localStorage获取用户名（如果有）
  const userData = localStorage.getItem('userData');
  if (userData) {
    try {
      const user = JSON.parse(userData);
      userName.value = user.name || 'Author';
    } catch (e) {
      console.error('Failed to parse user data:', e);
    }
  }
};

// 加载数据
const loadDashboardData = () => {
  try {
    // 加载期刊数据
    const savedJournals = localStorage.getItem('submittedJournals');
    journals.value = savedJournals ? JSON.parse(savedJournals) : [];
    
    // 加载评审数据
    const savedReviews = localStorage.getItem('peerReviews');
    peerReviews.value = savedReviews ? JSON.parse(savedReviews) : [];
    
    // 加载活动记录
    const savedActivities = localStorage.getItem('dashboardActivities');
    recentActivities.value = savedActivities ? JSON.parse(savedActivities) : [];
    
    // 如果没有活动记录，从现有数据生成初始记录
    if (recentActivities.value.length === 0 && journals.value.length > 0) {
      generateInitialActivities();
    }
    
    console.log('Dashboard data loaded:', {
      journals: journals.value.length,
      reviews: peerReviews.value.length,
      activities: recentActivities.value.length
    });
  } catch (error) {
    console.error('Failed to load dashboard data:', error);
  }
};

// 生成初始活动记录
const generateInitialActivities = () => {
  const activities = [];
  
  // 添加提交记录
  journals.value.forEach(journal => {
    activities.push({
      id: `activity_${journal.id}_submit`,
      type: 'submission',
      journalId: journal.id,
      title: journal.title,
      timestamp: journal.submittedAt,
      content: `Submitted journal: <strong>${journal.title}</strong>`
    });
    
    // 添加评审完成记录（如果有）
    if (journal.reviewStatus === 'completed') {
      activities.push({
        id: `activity_${journal.id}_review`,
        type: 'review_completed',
        journalId: journal.id,
        title: journal.title,
        timestamp: journal.reviewedAt,
        content: `Journal reviewed: <strong>${journal.title}</strong> (${journal.reviewRecommendation === 'accept' ? 'Accepted' : journal.reviewRecommendation === 'reject' ? 'Rejected' : 'Needs Revision'})`
      });
    }
  });
  
  // 按时间排序并保存
  activities.sort((a, b) => new Date(b.timestamp).getTime() - new Date(a.timestamp).getTime());
  recentActivities.value = activities.slice(0, 5); // 只保留最近5条
  localStorage.setItem('dashboardActivities', JSON.stringify(recentActivities.value));
};

// 统计计算
const totalSubmissions = computed(() => journals.value.length);
const pendingReviewCount = computed(() => {
  return journals.value.filter(j => !j.reviewStatus || j.reviewStatus === 'pending_review').length;
});
const completedReviewCount = computed(() => {
  return journals.value.filter(j => j.reviewStatus === 'completed').length;
});
const acceptedCount = computed(() => {
  return journals.value.filter(j => j.finalStatus === 'accepted').length;
});

// 格式化相对时间
const formatRelativeTime = (timestamp: string) => {
  const now = new Date();
  const date = new Date(timestamp);
  const diffInSeconds = Math.floor((now.getTime() - date.getTime()) / 1000);
  
  if (diffInSeconds < 60) return 'Just now';
  if (diffInSeconds < 3600) return `${Math.floor(diffInSeconds / 60)}m ago`;
  if (diffInSeconds < 86400) return `${Math.floor(diffInSeconds / 3600)}h ago`;
  if (diffInSeconds < 604800) return `${Math.floor(diffInSeconds / 86400)}d ago`;
  
  return date.toLocaleDateString('en-US', {
    month: 'short',
    day: 'numeric'
  });
};

// 获取活动图标
const getActivityIcon = (type: string) => {
  switch (type) {
    case 'submission': return '📤';
    case 'review_completed': return '✅';
    case 'draft_saved': return '💾';
    default: return '🔔';
  }
};

// 获取活动图标样式类
const getActivityIconClass = (type: string) => {
  switch (type) {
    case 'submission': return 'submission-icon';
    case 'review_completed': return 'review-icon';
    case 'draft_saved': return 'draft-icon';
    default: return 'default-icon';
  }
};

// 新增：提交反馈
const submitFeedback = () => {
  if (!feedbackForm.value.type || !feedbackForm.value.message) {
    alert('Please fill in all required fields!');
    return;
  }

  // 构造反馈数据
  const feedback = {
    id: `feedback_${Date.now()}`,
    userId: userName.value,
    type: feedbackForm.value.type,
    message: feedbackForm.value.message,
    submittedAt: new Date().toISOString(),
    status: 'pending'
  };

  // 保存到localStorage
  const savedFeedback = localStorage.getItem('userFeedback') || '[]';
  const feedbackList = JSON.parse(savedFeedback);
  feedbackList.push(feedback);
  localStorage.setItem('userFeedback', JSON.stringify(feedbackList));

  // 提示成功并重置表单
  alert('Thank you for your feedback! We will review it shortly.');
  feedbackForm.value = { type: '', message: '' };
};

// 初始化
onMounted(() => {
  initDate();
  loadDashboardData();
});
</script>

<style scoped>
.dashboard-container {
  max-width: 1200px;
  margin: 0 auto;
  padding: 0 24px;
  font-family: 'Segoe UI', Roboto, sans-serif;
  color: #212529;
  min-height: 100vh;
  padding-bottom: 40px;
}

/* 欢迎头部 */
.welcome-header {
  margin: 24px 0;
}

.welcome-header h1 {
  font-size: 32px;
  font-weight: 700;
  color: #1e293b;
  margin: 0 0 8px;
}

.date-display {
  font-size: 16px;
  color: #64748b;
  margin: 0;
}

/* 统计卡片 */
.stats-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
  gap: 16px;
  margin: 32px 0;
}

.stat-card {
  background-color: white;
  border-radius: 16px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
  padding: 24px;
  display: flex;
  align-items: center;
  gap: 16px;
  transition: transform 0.2s, box-shadow 0.2s;
}

.stat-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
}

.stat-icon {
  font-size: 32px;
  width: 64px;
  height: 64px;
  border-radius: 12px;
  background-color: #eff6ff;
  color: #3b82f6;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.stat-info {
  flex: 1;
}

.stat-info h3 {
  font-size: 14px;
  font-weight: 500;
  color: #64748b;
  margin: 0 0 4px;
}

.stat-value {
  font-size: 28px;
  font-weight: 700;
  color: #1e293b;
  margin: 0;
}

/* 活动区域 */
.activity-section {
  margin: 40px 0;
  background-color: white;
  border-radius: 16px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
  padding: 24px;
}

.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 24px;
  padding-bottom: 16px;
  border-bottom: 1px solid #e9ecef;
}

.section-header h2 {
  font-size: 20px;
  font-weight: 600;
  color: #1e293b;
  margin: 0;
}

.view-all-btn {
  padding: 8px 16px;
  border: none;
  background-color: transparent;
  color: #3b82f6;
  font-size: 14px;
  font-weight: 500;
  cursor: pointer;
}

.view-all-btn:hover {
  text-decoration: underline;
}

.empty-activity {
  text-align: center;
  padding: 40px 24px;
  color: #64748b;
}

.empty-activity p {
  margin: 0 0 24px;
  font-size: 16px;
}

/* 活动列表 */
.activity-list {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.activity-item {
  display: flex;
  gap: 16px;
  padding: 16px 0;
  border-bottom: 1px solid #f1f5f9;
}

.activity-item:last-child {
  border-bottom: none;
}

.activity-icon {
  width: 40px;
  height: 40px;
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 18px;
  flex-shrink: 0;
}

.submission-icon {
  background-color: #eff6ff;
  color: #3b82f6;
}

.review-icon {
  background-color: #dcfce7;
  color: #16a34a;
}

.draft-icon {
  background-color: #fef3c7;
  color: #d97706;
}

.default-icon {
  background-color: #f8fafc;
  color: #64748b;
}

.activity-content {
  flex: 1;
}

.activity-text {
  font-size: 14px;
  color: #1e293b;
  margin: 0 0 4px;
  line-height: 1.6;
}

.activity-text strong {
  color: #3b82f6;
}

.activity-time {
  font-size: 12px;
  color: #94a3b8;
  margin: 0;
}

/* 快捷操作 */
.quick-actions {
  margin: 40px 0;
}

.quick-actions h2 {
  font-size: 20px;
  font-weight: 600;
  color: #1e293b;
  margin: 0 0 24px;
}

.actions-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 16px;
}

.action-btn {
  background-color: white;
  border: 1px solid #e2e8f0;
  border-radius: 12px;
  padding: 24px 16px;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 12px;
  cursor: pointer;
  transition: all 0.2s;
}

.action-btn:hover {
  background-color: #f8fafc;
  border-color: #3b82f6;
  transform: translateY(-4px);
}

.action-icon {
  font-size: 24px;
  color: #3b82f6;
}

.action-text {
  font-size: 14px;
  font-weight: 500;
  color: #1e293b;
}

/* 新增：反馈模块样式 */
.feedback-section {
  margin: 40px 0;
  background-color: white;
  border-radius: 16px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
  padding: 24px;
}

.feedback-form {
  display: flex;
  flex-direction: column;
  gap: 20px;
  margin-top: 16px;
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

.form-group select,
.form-group textarea {
  padding: 12px 16px;
  border: 1px solid #e2e8f0;
  border-radius: 8px;
  font-size: 14px;
  color: #1e293b;
  font-family: inherit;
}

.form-group select:focus,
.form-group textarea:focus {
  outline: none;
  border-color: #3b82f6;
  box-shadow: 0 0 0 2px rgba(59, 130, 246, 0.1);
}

.form-actions {
  display: flex;
  justify-content: flex-end;
}

.primary-btn {
  padding: 12px 24px;
  background-color: #3b82f6;
  color: white;
  border: none;
  border-radius: 8px;
  font-size: 14px;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.2s;
}

.primary-btn:hover {
  background-color: #2563eb;
  box-shadow: 0 4px 8px rgba(59, 130, 246, 0.2);
}

/* 新增：底部版权样式 */
.dashboard-footer {
  margin-top: 60px;
  padding-top: 24px;
  border-top: 1px solid #e9ecef;
  color: #64748b;
  font-size: 14px;
}

.footer-content {
  display: flex;
  justify-content: space-between;
  align-items: center;
  flex-wrap: wrap;
  gap: 16px;
}

.footer-links {
  display: flex;
  gap: 20px;
}

.footer-link {
  color: #3b82f6;
  text-decoration: none;
}

.footer-link:hover {
  text-decoration: underline;
}

/* 响应式适配 */
@media (max-width: 768px) {
  .stats-grid {
    grid-template-columns: 1fr;
  }
  
  .actions-grid {
    grid-template-columns: 1fr 1fr;
  }
  
  .welcome-header h1 {
    font-size: 24px;
  }
  
  .stat-card {
    padding: 16px;
  }
  
  .activity-section {
    padding: 16px;
  }

  .footer-content {
    flex-direction: column;
    text-align: center;
  }

  .footer-links {
    justify-content: center;
  }
}
</style>