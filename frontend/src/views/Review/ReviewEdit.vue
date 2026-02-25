<template>
  <div class="review-edit-container">
    <!-- 页面头部 -->
    <div class="page-header">
      <button class="back-btn" @click="router.push(`/review/detail/${reviewId}`)">
        ← Back to Review Detail
      </button>
      <h1 class="page-title">Complete Peer Review</h1>
    </div>

    <!-- 加载状态 -->
    <div class="loading-state" v-if="isLoading">
      <div class="loading-spinner">🔄</div>
      <p>Loading review form...</p>
    </div>

    <!-- 错误状态 -->
    <div class="error-state" v-if="loadError">
      <div class="error-icon">❌</div>
      <h2>Failed to load review form</h2>
      <p>{{ loadError }}</p>
      <button class="btn back-btn" @click="router.push('/review')">
        Back to Peer Reviews
      </button>
    </div>

    <!-- 评审表单 -->
    <div class="review-form-card" v-if="!isLoading && !loadError">
      <!-- 期刊基本信息 -->
      <div class="journal-header">
        <h2>{{ reviewData.journalTitle }}</h2>
        <p>Author: {{ reviewData.authorName }}</p>
      </div>

      <!-- 评分 -->
      <div class="form-group">
        <label class="form-label">Overall Score (1-10) *</label>
        <div class="score-slider">
          <input 
            v-model.number="reviewForm.score" 
            type="range" 
            min="1" 
            max="10" 
            class="slider"
            @input="updateScoreDisplay"
          />
          <span class="score-display">{{ scoreDisplay }}/10</span>
        </div>
      </div>

      <!-- 推荐结果 -->
      <div class="form-group">
        <label class="form-label">Recommendation *</label>
        <div class="radio-group">
          <label class="radio-item">
            <input 
              type="radio" 
              v-model="reviewForm.recommendation" 
              value="accept"
            />
            Accept (Publish as is)
          </label>
          <label class="radio-item">
            <input 
              type="radio" 
              v-model="reviewForm.recommendation" 
              value="revise"
            />
            Revise & Resubmit
          </label>
          <label class="radio-item">
            <input 
              type="radio" 
              v-model="reviewForm.recommendation" 
              value="reject"
            />
            Reject
          </label>
        </div>
      </div>

      <!-- 评审意见 -->
      <div class="form-group">
        <label class="form-label">Review Comments *</label>
        <textarea 
          v-model="reviewForm.comments" 
          class="form-textarea" 
          rows="10"
          placeholder="Please provide detailed comments and suggestions for the author..."
          required
        ></textarea>
      </div>

      <!-- 操作按钮 -->
      <div class="form-actions">
        <button 
          class="btn cancel-btn" 
          @click="router.push(`/review/detail/${reviewId}`)"
        >
          Cancel
        </button>
        <button 
          class="btn submit-btn" 
          @click="submitReview()"
        >
          Submit Review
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

// 评审表单数据
const reviewForm = ref({
  score: 5,
  recommendation: 'revise' as 'accept' | 'reject' | 'revise',
  comments: ''
});
const scoreDisplay = ref(5);

// 更新评分显示
const updateScoreDisplay = () => {
  scoreDisplay.value = reviewForm.value.score;
};

// 加载评审数据
const loadReviewData = () => {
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
    
    // 如果已有评审结果，填充表单
    if (review.reviewResult) {
      reviewForm.value = {
        score: review.reviewResult.score,
        recommendation: review.reviewResult.recommendation,
        comments: review.reviewResult.comments
      };
      scoreDisplay.value = review.reviewResult.score;
    }
    
    isLoading.value = false;
  } catch (error) {
    loadError.value = (error as Error).message;
    isLoading.value = false;
    console.error('Load review data error:', error);
  }
};

// 提交评审（核心修复：同步更新期刊状态）
const submitReview = () => {
  // 表单验证
  if (!reviewForm.value.score || !reviewForm.value.recommendation || !reviewForm.value.comments) {
    alert('Please complete all required fields (score, recommendation, and comments)');
    return;
  }
  
  try {
    // 1. 更新评审任务（原有逻辑）
    const savedReviews = localStorage.getItem('peerReviews');
    if (!savedReviews) {
      throw new Error('No peer review data found');
    }
    
    const reviews = JSON.parse(savedReviews);
    const reviewIndex = reviews.findIndex((r: ReviewItem) => r.id === reviewId.value);
    
    if (reviewIndex === -1) {
      throw new Error(`Review with ID ${reviewId.value} not found`);
    }
    
    // 更新评审结果
    reviews[reviewIndex] = {
      ...reviews[reviewIndex],
      status: 'completed' as const,
      reviewResult: {
        ...reviewForm.value,
        submittedAt: new Date().toISOString()
      }
    };
    
    localStorage.setItem('peerReviews', JSON.stringify(reviews));

    // 🌟 核心新增：同步更新 submittedJournals 中的期刊状态
    const submittedJournals = JSON.parse(localStorage.getItem('submittedJournals') || '[]');
    const journalIndex = submittedJournals.findIndex((j: any) => j.id === reviews[reviewIndex].journalId);
    
    if (journalIndex !== -1) {
      // 根据评审推荐结果更新最终状态
      let finalStatus = '';
      switch (reviewForm.value.recommendation) {
        case 'accept': finalStatus = 'accepted'; break;
        case 'reject': finalStatus = 'rejected'; break;
        case 'revise': finalStatus = 'needs_revision'; break;
        default: finalStatus = 'review_completed';
      }

      submittedJournals[journalIndex] = {
        ...submittedJournals[journalIndex],
        reviewStatus: 'completed', // 评审完成状态
        reviewRecommendation: reviewForm.value.recommendation,
        reviewScore: reviewForm.value.score,
        reviewComments: reviewForm.value.comments.substring(0, 100) + '...',
        reviewedAt: new Date().toISOString(),
        finalStatus: finalStatus, // 最终状态（接受/拒绝/需修改）
        updatedAt: new Date().toISOString()
      };
      
      localStorage.setItem('submittedJournals', JSON.stringify(submittedJournals));
      
      // 🌟 新增：添加仪表盘动态记录
      addDashboardActivity(reviews[reviewIndex].journalId, submittedJournals[journalIndex].title);
    }

    // 提示并跳转
    alert('Review submitted successfully! Journal status updated in My Journals and Dashboard.');
    router.push(`/review/detail/${reviewId.value}`);
  } catch (error) {
    console.error('Submit review error:', error);
    alert('Failed to submit review: ' + (error as Error).message);
  }
};

// 新增：添加仪表盘动态记录
const addDashboardActivity = (journalId: string, journalTitle: string) => {
  try {
    const activities = JSON.parse(localStorage.getItem('dashboardActivities') || '[]');
    activities.unshift({
      id: `activity_${Date.now()}`,
      type: 'review_completed', // 活动类型：评审完成
      journalId: journalId,
      title: journalTitle,
      timestamp: new Date().toISOString(),
      content: `Reviewed journal "${journalTitle}" with score ${reviewForm.value.score}/10 and recommendation: ${reviewForm.value.recommendation}`
    });
    // 只保留最近20条记录
    if (activities.length > 20) {
      activities.splice(20);
    }
    localStorage.setItem('dashboardActivities', JSON.stringify(activities));
  } catch (error) {
    console.error('Add dashboard activity error:', error);
  }
};

// 初始化加载
onMounted(() => {
  loadReviewData();
});
</script>

<style scoped>
.review-edit-container {
  max-width: 800px;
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

/* 评审表单 */
.review-form-card {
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

.journal-header h2 {
  font-size: 24px;
  font-weight: 600;
  color: #1e293b;
  margin: 0 0 8px;
}

.journal-header p {
  font-size: 14px;
  color: #64748b;
  margin: 0;
}

.form-group {
  margin-bottom: 24px;
}

.form-label {
  display: block;
  font-size: 14px;
  font-weight: 500;
  color: #1e293b;
  margin-bottom: 8px;
}

/* 评分滑块 */
.score-slider {
  display: flex;
  align-items: center;
  gap: 16px;
}

.slider {
  flex: 1;
  height: 8px;
  background-color: #e2e8f0;
  border-radius: 4px;
  outline: none;
  -webkit-appearance: none;
}

.slider::-webkit-slider-thumb {
  -webkit-appearance: none;
  width: 20px;
  height: 20px;
  border-radius: 50%;
  background-color: #3b82f6;
  cursor: pointer;
}

.score-display {
  font-size: 18px;
  font-weight: 700;
  color: #3b82f6;
  min-width: 60px;
  text-align: center;
}

/* 单选组 */
.radio-group {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.radio-item {
  display: flex;
  align-items: center;
  gap: 8px;
  cursor: pointer;
}

.radio-item input {
  accent-color: #3b82f6;
}

/* 文本域 */
.form-textarea {
  width: 100%;
  padding: 12px 16px;
  border: 1px solid #e2e8f0;
  border-radius: 8px;
  font-size: 14px;
  resize: vertical;
  transition: border-color 0.2s;
}

.form-textarea:focus {
  outline: none;
  border-color: #3b82f6;
  box-shadow: 0 0 0 2px rgba(59, 130, 246, 0.1);
}

/* 操作按钮 */
.form-actions {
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

.cancel-btn {
  background-color: #f8fafc;
  color: #64748b;
  border: 1px solid #e2e8f0;
}

.cancel-btn:hover {
  background-color: #f1f5f9;
}

.submit-btn {
  background-color: #3b82f6;
  color: white;
}

.submit-btn:hover {
  background-color: #2563eb;
  box-shadow: 0 4px 8px rgba(59, 130, 246, 0.2);
}

@media (max-width: 768px) {
  .review-form-card {
    padding: 16px;
  }
  
  .form-actions {
    flex-direction: column;
    gap: 12px;
  }
  
  .btn {
    width: 100%;
  }
  
  .score-slider {
    flex-direction: column;
    align-items: flex-start;
    gap: 8px;
  }
  
  .score-display {
    align-self: flex-start;
  }
}
</style>