<template>
  <div class="journals-container">
    <!-- 页面头部 -->
    <div class="page-header">
      <button class="back-btn" @click="router.push('/dashboard')">
        ← Back to Dashboard
      </button>
      <h1 class="page-title">My Journals</h1>
      <!-- 新增：归档页面入口 -->
      <button class="archive-btn" @click="router.push('/journals/archive')">
        🗂️ Archived ({{ getArchiveCount() }})
      </button>
    </div>

    <!-- 筛选栏 -->
    <div class="filter-bar">
      <div class="filter-group">
        <label>Status:</label>
        <select v-model="filterStatus" class="filter-select" @change="filterJournals">
          <option value="all">All Journals</option>
          <option value="pending_review">Pending Review</option>
          <option value="completed">Review Completed</option>
          <option value="accepted">Accepted</option>
          <option value="rejected">Rejected</option>
          <option value="needs_revision">Needs Revision</option>
        </select>
      </div>
      <div class="search-group">
        <input 
          v-model="searchKeyword" 
          type="text" 
          placeholder="Search by title..."
          class="search-input"
          @input="filterJournals"
        />
      </div>
    </div>

    <!-- 空状态 -->
    <div class="empty-state" v-if="filteredJournals.length === 0">
      <div class="empty-icon">📄</div>
      <h2>No Journals Found</h2>
      <p>{{ filterStatus === 'all' ? 'You have not submitted any journals yet' : `No journals with ${filterStatus.replace('_', ' ')} status` }}</p>
      <button class="btn primary-btn" @click="router.push('/submissions/new')">
        Submit New Journal
      </button>
    </div>

    <!-- 期刊列表 -->
    <div class="journals-list" v-else>
      <div class="journal-item" v-for="journal in filteredJournals" :key="journal.id">
        <div class="journal-info">
          <h3 class="journal-title" @click="viewJournalDetail(journal.id)">{{ journal.title }}</h3>
          <div class="journal-meta">
            <span>Author: {{ journal.author || 'Unknown' }}</span>
            <span>Submitted: {{ formatDate(journal.submittedAt) }}</span>
            <span v-if="journal.reviewedAt">Reviewed: {{ formatDate(journal.reviewedAt) }}</span>
          </div>
          
          <!-- 状态标签 -->
          <div class="status-badges">
            <span class="status-tag" :class="journal.reviewStatus || 'pending_review'">
              {{ getStatusText(journal.reviewStatus || 'pending_review') }}
            </span>
            <span v-if="journal.finalStatus" class="final-status-tag" :class="journal.finalStatus">
              {{ getFinalStatusText(journal.finalStatus) }}
            </span>
          </div>

          <!-- 评审结果摘要 -->
          <div class="review-summary" v-if="journal.reviewStatus === 'completed'">
            <p><strong>Score:</strong> {{ journal.reviewScore }}/10</p>
            <p><strong>Recommendation:</strong> {{ formatRecommendation(journal.reviewRecommendation) }}</p>
            <p class="comments-preview"><strong>Comments:</strong> {{ journal.reviewComments || 'No comments provided' }}</p>
          </div>
        </div>
        
        <div class="journal-actions">
          <!-- 预览按钮（跳转正确的详情页） -->
          <button class="btn preview-btn" @click="viewJournalDetail(journal.id)">
            📖 Preview
          </button>
          <!-- 修改/修订按钮（仅需修订状态显示） -->
          <button 
            class="btn edit-btn" 
            @click="editJournal(journal.id)"
            v-if="journal.finalStatus === 'needs_revision' || !journal.reviewStatus"
          >
            ✍️ Edit/Revise
          </button>
          <!-- 新增：归档按钮 -->
          <button 
            class="btn archive-btn" 
            @click="archiveJournal(journal.id)"
          >
            🗂️ Archive
          </button>
          <!-- 删除按钮（所有状态都可删除） -->
          <button 
            class="btn delete-btn" 
            @click="deleteJournal(journal.id)"
          >
            🗑️ Delete
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue';
import { useRouter } from 'vue-router';

const router = useRouter();

// 状态管理
const journals = ref<any[]>([]);
const filterStatus = ref('all');
const searchKeyword = ref('');

// 加载我的期刊数据（从submittedJournals读取）
const loadJournals = () => {
  try {
    const savedJournals = localStorage.getItem('submittedJournals');
    journals.value = savedJournals ? JSON.parse(savedJournals) : [];
    console.log('Loaded my journals:', journals.value);
  } catch (error) {
    console.error('Failed to load journals:', error);
    journals.value = [];
    alert('Failed to load your journals: ' + (error as Error).message);
  }
};

// 获取归档数量（用于头部显示）
const getArchiveCount = () => {
  try {
    const archivedJournals = localStorage.getItem('archivedJournals');
    return archivedJournals ? JSON.parse(archivedJournals).length : 0;
  } catch (error) {
    return 0;
  }
};

// 格式化日期
const formatDate = (dateString: string) => {
  if (!dateString) return 'N/A';
  return new Date(dateString).toLocaleDateString('en-US', {
    year: 'numeric',
    month: 'short',
    day: 'numeric'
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

// 筛选期刊列表
const filteredJournals = computed(() => {
  let result = [...journals.value];
  
  // 按状态筛选
  if (filterStatus.value !== 'all') {
    if (filterStatus.value === 'completed') {
      result = result.filter(j => j.reviewStatus === 'completed');
    } else if (filterStatus.value === 'pending_review') {
      result = result.filter(j => !j.reviewStatus || j.reviewStatus === 'pending_review');
    } else {
      result = result.filter(j => j.finalStatus === filterStatus.value);
    }
  }
  
  // 按关键词搜索
  if (searchKeyword.value) {
    const keyword = searchKeyword.value.toLowerCase();
    result = result.filter(j => j.title.toLowerCase().includes(keyword));
  }
  
  // 按提交时间排序（最新的在前）
  return result.sort((a, b) => new Date(b.submittedAt).getTime() - new Date(a.submittedAt).getTime());
});

// 筛选触发
const filterJournals = () => {
  // 仅触发计算属性更新
};

// 修复：预览/查看期刊详情（跳转正确的详情页，确保内容一致）
const viewJournalDetail = (id: string) => {
  router.push(`/journals/${id}`);
};

// 新增：修改/修订期刊（跳转到编辑页）
const editJournal = (id: string) => {
  // 先把要编辑的期刊临时保存到草稿箱（确保编辑页能读取）
  const journalToEdit = journals.value.find(j => j.id === id);
  if (journalToEdit) {
    try {
      const drafts = JSON.parse(localStorage.getItem('journalDrafts') || '[]');
      // 检查是否已存在该ID的草稿，存在则更新，不存在则添加
      const draftIndex = drafts.findIndex(d => d.id === id);
      if (draftIndex > -1) {
        drafts[draftIndex] = { ...journalToEdit, updatedAt: new Date().toISOString() };
      } else {
        drafts.push({ ...journalToEdit, updatedAt: new Date().toISOString() });
      }
      localStorage.setItem('journalDrafts', JSON.stringify(drafts));
      // 跳转到编辑页
      router.push(`/submissions/edit/${id}`);
    } catch (error) {
      console.error('Failed to prepare journal for edit:', error);
      alert('Failed to prepare journal for editing: ' + (error as Error).message);
    }
  }
};

// 新增：归档期刊
const archiveJournal = (id: string) => {
  if (confirm('Are you sure you want to archive this journal? It will be moved to Archive page.')) {
    try {
      // 1. 找到要归档的期刊
      const journalToArchive = journals.value.find(j => j.id === id);
      if (!journalToArchive) throw new Error('Journal not found');

      // 2. 从已提交列表中移除
      const updatedJournals = journals.value.filter(j => j.id !== id);
      journals.value = updatedJournals;
      localStorage.setItem('submittedJournals', JSON.stringify(updatedJournals));

      // 3. 添加到归档列表（增加 archivedAt 字段）
      const archivedJournals = JSON.parse(localStorage.getItem('archivedJournals') || '[]');
      archivedJournals.push({
        ...journalToArchive,
        archivedAt: new Date().toISOString() // 记录归档时间
      });
      localStorage.setItem('archivedJournals', JSON.stringify(archivedJournals));

      alert('Journal archived successfully!');
    } catch (error) {
      console.error('Failed to archive journal:', error);
      alert('Failed to archive journal: ' + (error as Error).message);
    }
  }
};

// 新增：删除期刊（从submittedJournals和评审任务中移除）
const deleteJournal = (id: string) => {
  if (confirm('Are you sure you want to delete this journal? This action cannot be undone.')) {
    try {
      // 1. 从submittedJournals中删除
      const updatedJournals = journals.value.filter(j => j.id !== id);
      journals.value = updatedJournals;
      localStorage.setItem('submittedJournals', JSON.stringify(updatedJournals));
      
      // 2. 同时删除对应的评审任务（如果有）
      const peerReviews = JSON.parse(localStorage.getItem('peerReviews') || '[]');
      const updatedReviews = peerReviews.filter((r: any) => r.journalId !== id);
      localStorage.setItem('peerReviews', JSON.stringify(updatedReviews));
      
      // 3. 删除仪表盘活动记录中相关的条目
      const activities = JSON.parse(localStorage.getItem('dashboardActivities') || '[]');
      const updatedActivities = activities.filter((a: any) => a.journalId !== id);
      localStorage.setItem('dashboardActivities', JSON.stringify(updatedActivities));
      
      alert('Journal deleted successfully!');
    } catch (error) {
      console.error('Failed to delete journal:', error);
      alert('Failed to delete journal: ' + (error as Error).message);
    }
  }
};

// 初始化加载
onMounted(() => {
  loadJournals();
});
</script>

<style scoped>
.journals-container {
  max-width: 1200px;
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

/* 新增：归档入口按钮样式 */
.page-header .archive-btn {
  padding: 8px 16px;
  border: none;
  background-color: #f5f5f5;
  color: #64748b;
  font-size: 14px;
  font-weight: 500;
  cursor: pointer;
  border-radius: 6px;
  display: flex;
  align-items: center;
  gap: 8px;
}

.page-header .archive-btn:hover {
  background-color: #e5e5e5;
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
  margin: 0 0 24px;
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

/* 期刊列表 */
.journals-list {
  margin-top: 24px;
}

.journal-item {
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

.journal-item:hover {
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
}

.journal-info {
  flex: 1;
}

.journal-title {
  font-size: 18px;
  font-weight: 600;
  color: #1e293b;
  margin: 0 0 8px;
  cursor: pointer;
  transition: color 0.2s;
}

.journal-title:hover {
  color: #3b82f6;
}

.journal-meta {
  display: flex;
  gap: 16px;
  font-size: 14px;
  color: #64748b;
  margin-bottom: 12px;
  flex-wrap: wrap;
}

/* 状态标签 */
.status-badges {
  display: flex;
  gap: 8px;
  margin-bottom: 16px;
}

.status-tag, .final-status-tag {
  padding: 4px 8px;
  border-radius: 4px;
  font-size: 12px;
  font-weight: 500;
}

/* 评审状态标签样式 */
.status-tag.pending_review {
  background-color: #fef3c7;
  color: #92400e;
}

.status-tag.completed {
  background-color: #dcfce7;
  color: #166534;
}

/* 最终状态标签样式 */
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

/* 评审结果摘要 */
.review-summary {
  padding: 16px;
  background-color: #f8fafc;
  border-radius: 8px;
  margin-top: 12px;
}

.review-summary p {
  margin: 4px 0;
  font-size: 14px;
  color: #1e293b;
}

.comments-preview {
  margin-top: 8px;
  color: #475569;
  line-height: 1.6;
}

/* 操作按钮 */
.journal-actions {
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

.preview-btn {
  background-color: #eff6ff;
  color: #3b82f6;
}

.preview-btn:hover {
  background-color: #dbeafe;
}

.edit-btn {
  background-color: #f0fdf4;
  color: #16a34a;
}

.edit-btn:hover {
  background-color: #dcfce7;
}

/* 新增：归档按钮样式 */
.archive-btn {
  background-color: #f5f5f5;
  color: #64748b;
}

.archive-btn:hover {
  background-color: #e5e5e5;
}

.delete-btn {
  background-color: #fee2e2;
  color: #b91c1c;
}

.delete-btn:hover {
  background-color: #fecaca;
}

/* 响应式适配 */
@media (max-width: 768px) {
  .journal-item {
    flex-direction: column;
    padding: 16px;
  }
  
  .journal-actions {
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