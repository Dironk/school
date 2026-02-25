<template>
  <div class="journal-detail-container">
    <!-- 页面头部 -->
    <div class="page-header">
      <button class="back-btn" @click="router.push('/journals')">
        ← Back to My Journals
      </button>
      <h1 class="page-title">Journal Detail</h1>
    </div>

    <!-- 加载状态 -->
    <div class="loading-state" v-if="isLoading">
      <div class="loading-spinner">🔄</div>
      <p>Loading journal details...</p>
    </div>

    <!-- 错误状态 -->
    <div class="error-state" v-if="loadError">
      <div class="error-icon">❌</div>
      <h2>Failed to load journal</h2>
      <p>{{ loadError }}</p>
      <button class="btn back-btn" @click="router.push('/journals')">
        Back to My Journals
      </button>
    </div>

    <!-- 期刊详情内容 -->
    <div class="journal-card" v-if="!isLoading && !loadError">
      <!-- 期刊基本信息 -->
      <div class="journal-header">
        <h2 class="journal-title">{{ journalData.title }}</h2>
        <div class="journal-meta">
          <span>Author: {{ journalData.author || 'Unknown' }}</span>
          <span>Submitted: {{ formatDate(journalData.submittedAt) }}</span>
          <span v-if="journalData.reviewedAt">Reviewed: {{ formatDate(journalData.reviewedAt) }}</span>
        </div>
        
        <!-- 状态标签 -->
        <div class="status-badges">
          <span class="status-tag" :class="journalData.reviewStatus || 'pending_review'">
            {{ getStatusText(journalData.reviewStatus || 'pending_review') }}
          </span>
          <span v-if="journalData.finalStatus" class="final-status-tag" :class="journalData.finalStatus">
            {{ getFinalStatusText(journalData.finalStatus) }}
          </span>
        </div>
      </div>

      <!-- 期刊内容 -->
      <div class="journal-content">
        <h3>Journal Content</h3>
        <div class="content-body">
          {{ journalData.content || 'No content available' }}
        </div>
      </div>

      <!-- 评审结果（已完成评审时显示） -->
      <div class="review-results" v-if="journalData.reviewStatus === 'completed'">
        <h3>Peer Review Results</h3>
        <div class="review-card">
          <div class="review-item">
            <label>Overall Score:</label>
            <span class="score">{{ journalData.reviewScore }}/10</span>
          </div>
          <div class="review-item">
            <label>Recommendation:</label>
            <span class="recommendation" :class="journalData.reviewRecommendation">
              {{ formatRecommendation(journalData.reviewRecommendation) }}
            </span>
          </div>
          <div class="review-item full-width">
            <label>Reviewer Comments:</label>
            <div class="comments">
              {{ journalData.reviewComments || 'No comments provided by reviewer' }}
            </div>
          </div>
        </div>
      </div>

      <!-- 操作按钮 -->
      <div class="action-buttons">
        <button class="btn back-btn" @click="router.push('/journals')">
          Back to My Journals
        </button>
        <button 
          class="btn edit-btn" 
          @click="editJournal()"
          v-if="journalData.finalStatus === 'needs_revision' || !journalData.reviewStatus"
        >
          ✍️ Edit/Revise
        </button>
        <button 
          class="btn delete-btn" 
          @click="deleteJournal()"
        >
          🗑️ Delete
        </button>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue';
import { useRouter, useRoute } from 'vue-router';

const router = useRouter();
const route = useRoute();

// 状态管理
const journalId = ref(route.params.id as string);
const isLoading = ref(true);
const loadError = ref('');
const journalData = ref<any>({});

// 格式化日期
const formatDate = (dateString: string) => {
  if (!dateString) return 'N/A';
  return new Date(dateString).toLocaleDateString('en-US', {
    year: 'numeric',
    month: 'short',
    day: 'numeric',
    hour: '2-digit',
    minute: '2-digit'
  });
};

// 获取评审状态文本
const getStatusText = (status: string) => {
  switch (status) {
    case 'pending_review': return 'Pending Review';
    case 'completed': return 'Review Completed';
    default: return 'Unknown Status';
  }
};

// 获取最终状态文本
const getFinalStatusText = (status: string) => {
  switch (status) {
    case 'accepted': return 'Accepted';
    case 'rejected': return 'Rejected';
    case 'needs_revision': return 'Needs Revision';
    default: return 'Review Completed';
  }
};

// 格式化推荐结果
const formatRecommendation = (rec: string) => {
  switch (rec) {
    case 'accept': return 'Accept (Publish as is)';
    case 'reject': return 'Reject';
    case 'revise': return 'Revise & Resubmit';
    default: return 'Unknown';
  }
};

// 加载期刊详情
const loadJournalDetail = () => {
  try {
    const savedJournals = localStorage.getItem('submittedJournals');
    if (!savedJournals) {
      throw new Error('No submitted journals found');
    }
    
    const journals = JSON.parse(savedJournals);
    // 🌟 关键：使用 === 严格匹配ID，确保找到正确的期刊
    const journal = journals.find((j: any) => j.id === journalId.value);
    
    if (!journal) {
      throw new Error(`Journal with ID ${journalId.value} not found`);
    }
    
    journalData.value = journal;
    isLoading.value = false;
  } catch (error) {
    loadError.value = (error as Error).message;
    isLoading.value = false;
    console.error('Load journal detail error:', error);
  }
};

// 🌟 新增：修改/修订期刊
const editJournal = () => {
  // 先把要编辑的期刊临时保存到草稿箱（确保编辑页能读取）
  if (journalData.value) {
    try {
      const drafts = JSON.parse(localStorage.getItem('journalDrafts') || '[]');
      // 检查是否已存在该ID的草稿，存在则更新，不存在则添加
      const draftIndex = drafts.findIndex(d => d.id === journalId.value);
      if (draftIndex > -1) {
        drafts[draftIndex] = { ...journalData.value, updatedAt: new Date().toISOString() };
      } else {
        drafts.push({ ...journalData.value, updatedAt: new Date().toISOString() });
      }
      localStorage.setItem('journalDrafts', JSON.stringify(drafts));
      // 跳转到编辑页
      router.push(`/submissions/edit/${journalId.value}`);
    } catch (error) {
      console.error('Failed to prepare journal for edit:', error);
      alert('Failed to prepare journal for editing: ' + (error as Error).message);
    }
  }
};

// 🌟 新增：删除期刊
const deleteJournal = () => {
  if (confirm('Are you sure you want to delete this journal? This action cannot be undone.')) {
    try {
      // 1. 从submittedJournals中删除
      const savedJournals = localStorage.getItem('submittedJournals');
      if (savedJournals) {
        const journals = JSON.parse(savedJournals);
        const updatedJournals = journals.filter((j: any) => j.id !== journalId.value);
        localStorage.setItem('submittedJournals', JSON.stringify(updatedJournals));
      }
      
      // 2. 同时删除对应的评审任务（如果有）
      const peerReviews = JSON.parse(localStorage.getItem('peerReviews') || '[]');
      const updatedReviews = peerReviews.filter((r: any) => r.journalId !== journalId.value);
      localStorage.setItem('peerReviews', JSON.stringify(updatedReviews));
      
      // 3. 删除仪表盘活动记录中相关的条目
      const activities = JSON.parse(localStorage.getItem('dashboardActivities') || '[]');
      const updatedActivities = activities.filter((a: any) => a.journalId !== journalId.value);
      localStorage.setItem('dashboardActivities', JSON.stringify(updatedActivities));
      
      alert('Journal deleted successfully!');
      router.push('/journals'); // 删除后跳回列表页
    } catch (error) {
      console.error('Failed to delete journal:', error);
      alert('Failed to delete journal: ' + (error as Error).message);
    }
  }
};

// 初始化加载
onMounted(() => {
  loadJournalDetail();
});
</script>

<style scoped>
.journal-detail-container {
  max-width: 1000px;
  margin: 0 auto;
  padding: 0 24px;
  font-family: 'Segoe UI', Roboto, sans-serif;
  color: #212529;
  min-height: 100vh;
  padding-bottom: 40px;
}

/* 页面头部 */
.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin: 24px 0;
  padding-bottom: 16px;
  border-bottom: 1px solid #e9ecef;
}

.back-btn {
  padding: 8px 16px;
  border: none;
  background-color: transparent;
  color: #3b82f6;
  font-size: 14px;
  font-weight: 500;
  cursor: pointer;
  display: flex;
  align-items: center;
  gap: 8px;
}

.back-btn:hover {
  text-decoration: underline;
}

.page-title {
  font-size: 28px;
  font-weight: 700;
  margin: 0;
  color: #1e293b;
}

/* 加载/错误状态 */
.loading-state, .error-state {
  text-align: center;
  padding: 64px 24px;
  background-color: white;
  border-radius: 16px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
  margin-top: 40px;
}

.loading-spinner {
  font-size: 48px;
  margin-bottom: 16px;
  animation: spin 1s linear infinite;
}

@keyframes spin {
  from { transform: rotate(0deg); }
  to { transform: rotate(360deg); }
}

.error-icon {
  font-size: 48px;
  margin-bottom: 16px;
  color: #ef4444;
}

/* 期刊卡片 */
.journal-card {
  background-color: white;
  border-radius: 16px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
  padding: 32px;
  margin-top: 24px;
}

.journal-header {
  margin-bottom: 32px;
  padding-bottom: 16px;
  border-bottom: 1px solid #e9ecef;
}

.journal-title {
  font-size: 32px;
  font-weight: 700;
  color: #1e293b;
  margin: 0 0 16px;
}

.journal-meta {
  display: flex;
  gap: 24px;
  font-size: 14px;
  color: #64748b;
  margin-bottom: 16px;
  flex-wrap: wrap;
}

/* 状态标签 */
.status-badges {
  display: flex;
  gap: 8px;
  margin-top: 16px;
}

.status-tag, .final-status-tag {
  padding: 4px 8px;
  border-radius: 4px;
  font-size: 12px;
  font-weight: 500;
}

.status-tag.pending_review {
  background-color: #fef3c7;
  color: #92400e;
}

.status-tag.completed {
  background-color: #dcfce7;
  color: #166534;
}

.final-status-tag.accepted {
  background-color: #dcfce7;
  color: #166534;
}

.final-status-tag.rejected {
  background-color: #fee2e2;
  color: #b91c1c;
}

.final-status-tag.needs_revision {
  background-color: #fef3c7;
  color: #92400e;
}

/* 期刊内容 */
.journal-content h3 {
  font-size: 18px;
  font-weight: 600;
  color: #1e293b;
  margin-bottom: 16px;
}

.content-body {
  font-size: 16px;
  line-height: 1.8;
  color: #212529;
  white-space: pre-wrap;
  padding: 16px;
  background-color: #f8fafc;
  border-radius: 8px;
  margin-bottom: 32px;
}

/* 评审结果 */
.review-results h3 {
  font-size: 18px;
  font-weight: 600;
  color: #1e293b;
  margin-bottom: 16px;
}

.review-card {
  border-top: 1px solid #e9ecef;
  padding-top: 24px;
}

.review-item {
  display: flex;
  margin-bottom: 16px;
  align-items: flex-start;
}

.review-item.full-width {
  flex-direction: column;
}

.review-item label {
  font-weight: 500;
  color: #1e293b;
  min-width: 120px;
}

.score {
  font-size: 18px;
  font-weight: 700;
  color: #3b82f6;
}

.recommendation {
  padding: 4px 8px;
  border-radius: 4px;
  font-weight: 500;
}

.recommendation.accept {
  background-color: #dcfce7;
  color: #166534;
}

.recommendation.reject {
  background-color: #fee2e2;
  color: #b91c1c;
}

.recommendation.revise {
  background-color: #fef3c7;
  color: #92400e;
}

.comments {
  margin-top: 8px;
  padding: 16px;
  background-color: #f8fafc;
  border-radius: 8px;
  line-height: 1.6;
  white-space: pre-wrap;
}

/* 操作按钮 */
.action-buttons {
  display: flex;
  gap: 16px;
  margin-top: 32px;
}

.btn {
  padding: 12px 24px;
  border-radius: 8px;
  border: none;
  font-size: 14px;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.2s;
}

.edit-btn {
  background-color: #3b82f6;
  color: white;
}

.edit-btn:hover {
  background-color: #2563eb;
  box-shadow: 0 4px 8px rgba(59, 130, 246, 0.2);
}

.delete-btn {
  background-color: #ef4444;
  color: white;
}

.delete-btn:hover {
  background-color: #dc2626;
  box-shadow: 0 4px 8px rgba(220, 38, 38, 0.2);
}

/* 响应式适配 */
@media (max-width: 768px) {
  .journal-card {
    padding: 16px;
  }
  
  .journal-title {
    font-size: 24px;
  }
  
  .journal-meta {
    flex-direction: column;
    gap: 8px;
  }
  
  .action-buttons {
    flex-direction: column;
    gap: 12px;
  }
  
  .btn {
    width: 100%;
  }
}
</style>