<template>
  <div class="archive-container">
    <!-- 页面头部 -->
    <div class="page-header">
      <button class="back-btn" @click="router.push('/journals')">
        ← Back to My Journals
      </button>
      <h1 class="page-title">Archived Journals</h1>
      <button class="clean-btn" @click="cleanAllArchive" v-if="archivedJournals.length > 0">
        🗑️ Clean All
      </button>
    </div>

    <!-- 空状态 -->
    <div class="empty-state" v-if="archivedJournals.length === 0">
      <div class="empty-icon">🗂️</div>
      <h2>No Archived Journals</h2>
      <p>Your archive is empty. Archived journals will appear here.</p>
      <button class="btn primary-btn" @click="router.push('/journals')">
        Back to My Journals
      </button>
    </div>

    <!-- 归档列表 -->
    <div class="archive-list" v-else>
      <div class="archive-item" v-for="journal in archivedJournals" :key="journal.id">
        <div class="archive-info">
          <h3 class="archive-title">{{ journal.title || 'Untitled Journal' }}</h3>
          <div class="archive-meta">
            <span>Author: {{ journal.author || 'Unknown' }}</span>
            <span>Submitted: {{ formatDate(journal.submittedAt) }}</span>
            <span>Archived: {{ formatDate(journal.archivedAt) }}</span>
            <!-- 显示原状态 -->
            <span class="status-tag" :class="journal.finalStatus || 'pending_review'">
              {{ getStatusText(journal.finalStatus || journal.reviewStatus || 'pending_review') }}
            </span>
          </div>
          <p class="archive-preview">
            {{ journal.content?.substring(0, 150) || 'No content preview' }}...
          </p>
        </div>
        
        <!-- 操作按钮组 -->
        <div class="archive-actions">
          <button class="btn restore-btn" @click="restoreJournal(journal.id)">
            ↩️ Restore
          </button>
          <button class="btn delete-btn" @click="permanentDelete(journal.id)">
            🗑️ Delete Forever
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue';
import { useRouter } from 'vue-router';

const router = useRouter();

// 定义归档期刊类型（包含归档时间字段）
interface ArchivedJournal {
  id: string;
  title: string;
  author: string;
  content: string;
  submittedAt: string;
  archivedAt: string; // 归档时间
  reviewStatus?: string;
  finalStatus?: string;
  reviewScore?: number;
  reviewComments?: string;
  reviewRecommendation?: string;
  reviewedAt?: string;
}

// 状态管理
const archivedJournals = ref<ArchivedJournal[]>([]);

// 加载归档数据
const loadArchivedJournals = () => {
  try {
    const savedArchive = localStorage.getItem('archivedJournals');
    archivedJournals.value = savedArchive ? JSON.parse(savedArchive) : [];
    // 按归档时间排序（最新归档的在前）
    archivedJournals.value.sort((a, b) => new Date(b.archivedAt).getTime() - new Date(a.archivedAt).getTime());
  } catch (error) {
    console.error('Failed to load archived journals:', error);
    archivedJournals.value = [];
    alert('Failed to load archived journals: ' + (error as Error).message);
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

// 获取状态文本
const getStatusText = (status: string) => {
  switch (status) {
    case 'pending_review': return 'Pending Review';
    case 'completed': return 'Review Completed';
    case 'accepted': return 'Accepted';
    case 'rejected': return 'Rejected';
    case 'needs_revision': return 'Needs Revision';
    default: return 'Unknown Status';
  }
};

// 恢复归档期刊（移回 My Journals）
const restoreJournal = (id: string) => {
  if (confirm('Are you sure you want to restore this journal to My Journals?')) {
    try {
      // 1. 找到要恢复的期刊
      const journalToRestore = archivedJournals.value.find(j => j.id === id);
      if (!journalToRestore) throw new Error('Journal not found in archive');

      // 2. 从归档中移除
      const updatedArchive = archivedJournals.value.filter(j => j.id !== id);
      archivedJournals.value = updatedArchive;
      localStorage.setItem('archivedJournals', JSON.stringify(updatedArchive));

      // 3. 加回到已提交期刊列表
      const submittedJournals = JSON.parse(localStorage.getItem('submittedJournals') || '[]');
      // 检查是否已存在（避免重复）
      const existingIndex = submittedJournals.findIndex((j: any) => j.id === id);
      if (existingIndex > -1) {
        submittedJournals[existingIndex] = journalToRestore;
      } else {
        submittedJournals.push(journalToRestore);
      }
      localStorage.setItem('submittedJournals', JSON.stringify(submittedJournals));

      alert('Journal restored successfully!');
    } catch (error) {
      console.error('Failed to restore journal:', error);
      alert('Failed to restore journal: ' + (error as Error).message);
    }
  }
};

// 永久删除归档期刊
const permanentDelete = (id: string) => {
  if (confirm('WARNING: This will permanently delete the journal from archive. This action cannot be undone!')) {
    try {
      // 从归档中彻底删除
      const updatedArchive = archivedJournals.value.filter(j => j.id !== id);
      archivedJournals.value = updatedArchive;
      localStorage.setItem('archivedJournals', JSON.stringify(updatedArchive));

      alert('Journal deleted permanently from archive!');
    } catch (error) {
      console.error('Failed to delete journal permanently:', error);
      alert('Failed to delete journal: ' + (error as Error).message);
    }
  }
};

// 清空所有归档
const cleanAllArchive = () => {
  if (confirm('WARNING: This will permanently delete ALL archived journals. This action cannot be undone!')) {
    try {
      localStorage.setItem('archivedJournals', JSON.stringify([]));
      archivedJournals.value = [];
      alert('All archived journals have been deleted permanently!');
    } catch (error) {
      console.error('Failed to clean archive:', error);
      alert('Failed to clean archive: ' + (error as Error).message);
    }
  }
};

// 初始化加载
onMounted(() => {
  loadArchivedJournals();
});
</script>

<style scoped>
.archive-container {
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

.back-btn, .clean-btn {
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

.back-btn:hover, .clean-btn:hover {
  text-decoration: underline;
}

.clean-btn {
  color: #ef4444;
}

.page-title {
  font-size: 28px;
  font-weight: 700;
  margin: 0;
  color: #1e293b;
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

/* 归档列表 */
.archive-list {
  margin-top: 24px;
}

.archive-item {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  padding: 24px;
  background-color: white;
  border-radius: 16px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
  margin-bottom: 16px;
  transition: box-shadow 0.2s;
  opacity: 0.9; /* 归档项轻微置灰，区分普通期刊 */
}

.archive-item:hover {
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
  opacity: 1;
}

.archive-info {
  flex: 1;
}

.archive-title {
  font-size: 18px;
  font-weight: 600;
  color: #1e293b;
  margin: 0 0 8px;
  cursor: default;
}

.archive-meta {
  display: flex;
  gap: 16px;
  font-size: 14px;
  color: #64748b;
  margin-bottom: 12px;
  flex-wrap: wrap;
}

/* 状态标签样式 */
.status-tag {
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

.status-tag.accepted {
  background-color: #dcfce7;
  color: #166534;
}

.status-tag.rejected {
  background-color: #fee2e2;
  color: #b91c1c;
}

.status-tag.needs_revision {
  background-color: #fef3c7;
  color: #92400e;
}

.archive-preview {
  font-size: 14px;
  color: #475569;
  line-height: 1.6;
  margin: 0;
  display: -webkit-box;
  -webkit-line-clamp: 3;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

/* 操作按钮 */
.archive-actions {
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

.restore-btn {
  background-color: #eff6ff;
  color: #3b82f6;
}

.restore-btn:hover {
  background-color: #dbeafe;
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
  .archive-item {
    flex-direction: column;
    padding: 16px;
  }
  
  .archive-actions {
    margin-left: 0;
    margin-top: 16px;
    width: 100%;
    justify-content: space-between;
  }
  
  .btn {
    flex: 1;
    justify-content: center;
  }
  
  .page-header {
    flex-wrap: wrap;
    gap: 12px;
  }
}
</style>