<template>
  <div class="review-detail-container">
    <!-- 页面头部 -->
    <div class="page-header">
      <button class="back-btn" @click="router.push('/review')">
        ← Back to Peer Reviews
      </button>
      <h1 class="page-title">Review Detail</h1>
    </div>

    <!-- 加载状态 -->
    <div class="loading-state" v-if="isLoading">
      <div class="loading-spinner">🔄</div>
      <p>Loading review details...</p>
    </div>

    <!-- 错误状态 -->
    <div class="error-state" v-if="loadError">
      <div class="error-icon">❌</div>
      <h2>Failed to load review</h2>
      <p>{{ loadError }}</p>
      <button class="btn back-btn" @click="router.push('/review')">
        Back to Peer Reviews
      </button>
    </div>

    <!-- 评审详情内容 -->
    <div class="review-card" v-if="!isLoading && !loadError">
      <!-- 期刊信息 -->
      <div class="journal-info">
        <h2 class="journal-title">{{ reviewData.journalTitle }}</h2>
        <div class="journal-meta">
          <span>Author: {{ reviewData.authorName }}</span>
          <span>Submission Date: {{ formatDate(reviewData.submissionDate) }}</span>
          <span class="status-tag" :class="reviewData.status">
            {{ reviewData.status === 'pending' ? 'Pending Review' : 'Reviewed' }}
          </span>
        </div>
      </div>

      <!-- 期刊内容 -->
      <div class="journal-content">
        <h3>Journal Content</h3>
        <div class="content-body">
          {{ getJournalContent() || 'No content available' }}
        </div>
      </div>

      <!-- 评审结果（已完成评审时显示） -->
      <div class="review-result" v-if="reviewData.status === 'completed' && reviewData.reviewResult">
        <h3>Review Result</h3>
        <div class="result-card">
          <div class="result-item">
            <label>Score:</label>
            <span class="score">{{ reviewData.reviewResult.score }}/10</span>
          </div>
          <div class="result-item">
            <label>Recommendation:</label>
            <span class="recommendation" :class="reviewData.reviewResult.recommendation">
              {{ formatRecommendation(reviewData.reviewResult.recommendation) }}
            </span>
          </div>
          <div class="result-item full-width">
            <label>Comments:</label>
            <div class="comments">
              {{ reviewData.reviewResult.comments || 'No comments provided' }}
            </div>
          </div>
          <div class="result-item">
            <label>Submitted At:</label>
            <span>{{ formatDate(reviewData.reviewResult.submittedAt) }}</span>
          </div>
        </div>
      </div>

      <!-- 操作按钮 -->
      <div class="action-buttons" v-if="!isLoading && !loadError">
        <button 
          class="btn edit-btn" 
          @click="editReview()"
          v-if="reviewData.status === 'pending'"
        >
          ✍️ Start Review
        </button>
        <button 
          class="btn back-btn" 
          @click="router.push('/review')"
        >
          Back to List
        </button>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue';
import { useRouter, useRoute } from 'vue-router';

// 复用评审数据类型
interface ReviewItem {
  id: string;
  journalTitle: string;
  authorName: string;
  submissionDate: string;
  status: 'pending' | 'completed';
  contentPreview: string;
  journalId: string;
  reviewerId: string;
  reviewResult?: {
    score: number;
    comments: string;
    recommendation: 'accept' | 'reject' | 'revise';
    submittedAt?: string;
  };
}

const router = useRouter();
const route = useRoute();

// 状态管理
const reviewId = ref(route.params.id as string);
const isLoading = ref(true);
const loadError = ref('');
const reviewData = ref<ReviewItem>({} as ReviewItem);

// 格式化日期
const formatDate = (dateString?: string) => {
  if (!dateString) return 'N/A';
  return new Date(dateString).toLocaleString();
};

// 格式化推荐结果
const formatRecommendation = (recommendation: 'accept' | 'reject' | 'revise') => {
  switch (recommendation) {
    case 'accept': return 'Accept';
    case 'reject': return 'Reject';
    case 'revise': return 'Revise & Resubmit';
    default: return 'Unknown';
  }
};

// 获取完整期刊内容
const getJournalContent = () => {
  try {
    const submittedJournals = localStorage.getItem('submittedJournals');
    if (submittedJournals) {
      const journals = JSON.parse(submittedJournals);
      const journal = journals.find((j: any) => j.id === reviewData.value.journalId);
      return journal?.content || '';
    }
    return '';
  } catch (error) {
    console.error('Failed to get journal content:', error);
    return '';
  }
};

// 加载评审详情
const loadReviewDetail = () => {
  try {
    const savedReviews = localStorage.getItem('peerReviews');
    if (!savedReviews) {
      throw new Error('No peer review data found');
    }
    
    const reviews = JSON.parse(savedReviews);
    const review = reviews.find((r: ReviewItem) => r.id === reviewId.value);
    
    if (!review) {
      throw new Error(`Review with ID ${reviewId.value} not found`);
    }
    
    reviewData.value = review;
    isLoading.value = false;
  } catch (error) {
    loadError.value = (error as Error).message;
    isLoading.value = false;
    console.error('Load review detail error:', error);
  }
};

// 编辑评审
const editReview = () => {
  router.push(`/review/edit/${reviewId.value}`);
};

// 初始化加载
onMounted(() => {
  loadReviewDetail();
});
</script>

<style scoped>
.review-detail-container {
  max-width: 1000px;
  margin: 0 auto;
  padding: 0 24px;
  font-family: 'Segoe UI', Roboto, sans-serif;
  color: #212529;
  min-height: 100vh;
  padding-bottom: 40px;
}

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

/* 评审卡片 */
.review-card {
  background-color: white;
  border-radius: 16px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
  padding: 32px;
  margin-top: 24px;
}

.journal-info {
  margin-bottom: 32px;
}

.journal-title {
  font-size: 32px;
  font-weight: 700;
  color: #1e293b;
  margin: 0 0 16px;
  border-bottom: 1px solid #e9ecef;
  padding-bottom: 16px;
}

.journal-meta {
  display: flex;
  gap: 24px;
  font-size: 14px;
  color: #64748b;
  flex-wrap: wrap;
}

.status-tag {
  padding: 4px 8px;
  border-radius: 4px;
  font-size: 12px;
  font-weight: 500;
}

.status-tag.pending {
  background-color: #fef3c7;
  color: #92400e;
}

.status-tag.completed {
  background-color: #dcfce7;
  color: #166534;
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
.review-result h3 {
  font-size: 18px;
  font-weight: 600;
  color: #1e293b;
  margin-bottom: 16px;
}

.result-card {
  border-top: 1px solid #e9ecef;
  padding-top: 24px;
}

.result-item {
  display: flex;
  margin-bottom: 16px;
  align-items: flex-start;
}

.result-item.full-width {
  flex-direction: column;
}

.result-item label {
  font-weight: 500;
  color: #1e293b;
  min-width: 100px;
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

@media (max-width: 768px) {
  .review-card {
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