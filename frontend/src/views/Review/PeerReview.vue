<template>
  <div class="peer-review-container">
    <!-- 页面头部 -->
    <div class="page-header">
      <button class="back-btn" @click="router.push('/dashboard')">
        ← Back to Dashboard
      </button>
      <h1 class="page-title">Peer Review</h1>
    </div>

    <!-- 筛选栏 -->
    <div class="filter-bar">
      <div class="filter-group">
        <label>Status:</label>
        <select v-model="filterStatus" class="filter-select" @change="filterReviews">
          <option value="all">All</option>
          <option value="pending">Pending Review</option>
          <option value="completed">Completed</option>
        </select>
      </div>
      <div class="search-group">
        <input 
          v-model="searchKeyword" 
          type="text" 
          placeholder="Search by title/author..."
          class="search-input"
          @input="filterReviews"
        />
      </div>
    </div>

    <!-- 空状态 -->
    <div class="empty-state" v-if="filteredReviews.length === 0">
      <div class="empty-icon">📝</div>
      <h2>No Reviews Found</h2>
      <p>{{ filterStatus === 'all' ? 'No peer review assignments available' : `No ${filterStatus} reviews` }}</p>
    </div>

    <!-- 评审列表 -->
    <div class="review-list" v-else>
      <div class="review-item" v-for="review in filteredReviews" :key="review.id">
        <div class="review-info">
          <h3 class="review-title">{{ review.journalTitle }}</h3>
          <div class="review-meta">
            <span>Author: {{ review.authorName }}</span>
            <span>Submission Date: {{ formatDate(review.submissionDate) }}</span>
            <span class="status-tag" :class="review.status">{{ review.status === 'pending' ? 'Pending Review' : 'Reviewed' }}</span>
          </div>
          <p class="review-preview">
            {{ review.contentPreview || 'No content preview available' }}
          </p>
        </div>
        <div class="review-actions">
          <button 
            class="btn view-btn" 
            @click="viewReview(review.id)"
          >
            📖 View
          </button>
          <button 
            class="btn review-btn" 
            @click="startReview(review.id)"
            v-if="review.status === 'pending'"
          >
            ✍️ Review
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue';
import { useRouter } from 'vue-router';

// 定义评审数据类型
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

// 状态管理
const filterStatus = ref<'all' | 'pending' | 'completed'>('all');
const searchKeyword = ref('');
const reviews = ref<ReviewItem[]>([]);

// 格式化日期
const formatDate = (dateString: string) => {
  if (!dateString) return 'N/A';
  return new Date(dateString).toLocaleDateString();
};

// 加载评审数据（模拟从localStorage加载，实际项目替换为API请求）
const loadReviews = () => {
  try {
    // 从localStorage获取待评审稿件（投稿提交后自动生成评审任务）
    const submittedJournals = localStorage.getItem('submittedJournals');
    const savedReviews = localStorage.getItem('peerReviews');
    
    if (savedReviews) {
      reviews.value = JSON.parse(savedReviews);
    } else if (submittedJournals) {
      // 如果没有评审数据，从已提交的期刊生成评审任务
      const journals = JSON.parse(submittedJournals);
      reviews.value = journals.map((journal: any) => ({
        id: `review_${journal.id}`,
        journalTitle: journal.title,
        authorName: journal.author || 'Unknown',
        submissionDate: journal.submittedAt || new Date().toISOString(),
        status: 'pending' as const,
        contentPreview: journal.content?.substring(0, 100) + '...' || '',
        journalId: journal.id,
        reviewerId: localStorage.getItem('currentReviewerId') || 'reviewer_1',
      }));
      // 保存初始评审数据
      localStorage.setItem('peerReviews', JSON.stringify(reviews.value));
    } else {
      reviews.value = [];
    }
  } catch (error) {
    console.error('Failed to load reviews:', error);
    reviews.value = [];
  }
};

// 筛选评审列表
const filteredReviews = computed(() => {
  let result = [...reviews.value];
  
  // 按状态筛选
  if (filterStatus.value !== 'all') {
    result = result.filter(review => review.status === filterStatus.value);
  }
  
  // 按关键词搜索
  if (searchKeyword.value) {
    const keyword = searchKeyword.value.toLowerCase();
    result = result.filter(review => 
      review.journalTitle.toLowerCase().includes(keyword) || 
      review.authorName.toLowerCase().includes(keyword)
    );
  }
  
  return result;
});

// 筛选触发
const filterReviews = () => {
  // 仅触发计算属性更新，无需额外逻辑
};

// 查看评审详情
const viewReview = (reviewId: string) => {
  router.push(`/review/detail/${reviewId}`);
};

// 开始评审
const startReview = (reviewId: string) => {
  router.push(`/review/edit/${reviewId}`);
};

// 初始化加载
onMounted(() => {
  loadReviews();
});
</script>

<style scoped>
.peer-review-container {
  max-width: 1200px;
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

/* 筛选栏 */
.filter-bar {
  display: flex;
  gap: 16px;
  margin: 24px 0;
  flex-wrap: wrap;
  align-items: center;
}

.filter-group {
  display: flex;
  align-items: center;
  gap: 8px;
}

.filter-select {
  padding: 8px 12px;
  border: 1px solid #e2e8f0;
  border-radius: 6px;
  font-size: 14px;
  color: #1e293b;
}

.search-group {
  flex: 1;
}

.search-input {
  width: 100%;
  max-width: 400px;
  padding: 8px 16px;
  border: 1px solid #e2e8f0;
  border-radius: 6px;
  font-size: 14px;
}

/* 空状态 */
.empty-state {
  text-align: center;
  padding: 64px 24px;
  background-color: white;
  border-radius: 16px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
  margin-top: 40px;
}

.empty-icon {
  font-size: 64px;
  margin-bottom: 16px;
  color: #cbd5e1;
}

.empty-state h2 {
  font-size: 24px;
  font-weight: 600;
  color: #1e293b;
  margin: 0 0 8px;
}

.empty-state p {
  font-size: 16px;
  color: #64748b;
  margin: 0;
}

/* 评审列表 */
.review-list {
  margin-top: 24px;
}

.review-item {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  padding: 24px;
  background-color: white;
  border-radius: 16px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
  margin-bottom: 16px;
  transition: box-shadow 0.2s;
}

.review-item:hover {
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
}

.review-info {
  flex: 1;
}

.review-title {
  font-size: 18px;
  font-weight: 600;
  color: #1e293b;
  margin: 0 0 8px;
  cursor: pointer;
  transition: color 0.2s;
}

.review-title:hover {
  color: #3b82f6;
}

.review-meta {
  display: flex;
  gap: 16px;
  font-size: 14px;
  color: #64748b;
  margin-bottom: 12px;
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

.review-preview {
  font-size: 14px;
  color: #475569;
  line-height: 1.6;
  margin: 0;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.review-actions {
  display: flex;
  gap: 8px;
  margin-left: 16px;
  flex-shrink: 0;
}

.btn {
  padding: 8px 12px;
  border-radius: 6px;
  border: none;
  font-size: 13px;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.2s;
  display: flex;
  align-items: center;
  gap: 4px;
}

.view-btn {
  background-color: #eff6ff;
  color: #3b82f6;
}

.view-btn:hover {
  background-color: #dbeafe;
}

.review-btn {
  background-color: #f0fdf4;
  color: #16a34a;
}

.review-btn:hover {
  background-color: #dcfce7;
}

@media (max-width: 768px) {
  .review-item {
    flex-direction: column;
    padding: 16px;
  }
  
  .review-actions {
    margin-left: 0;
    margin-top: 16px;
    width: 100%;
    justify-content: space-between;
  }
  
  .btn {
    flex: 1;
    justify-content: center;
  }
  
  .filter-bar {
    flex-direction: column;
    align-items: flex-start;
  }
  
  .search-input {
    max-width: 100%;
  }
}
</style>