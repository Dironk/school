<template>
  <div class="edit-submission-container">
    <!-- 页面头部 -->
    <div class="page-header">
      <button class="back-btn" @click="router.push('/submissions/drafts')">
        ← Back to Drafts
      </button>
      <h1 class="page-title">Edit Journal: {{ formData.title || 'Untitled' }}</h1>
    </div>

    <!-- 加载状态 -->
    <div class="loading-state" v-if="isLoading">
      <div class="loading-spinner">🔄</div>
      <p>Loading draft...</p>
    </div>

    <!-- 错误状态 -->
    <div class="error-state" v-if="loadError">
      <div class="error-icon">❌</div>
      <h2>Failed to load draft</h2>
      <p>{{ loadError }}</p>
      <button class="btn back-btn" @click="router.push('/submissions/drafts')">
        Back to Drafts
      </button>
    </div>

    <!-- 投稿表单 -->
    <div class="form-card" v-if="!isLoading && !loadError">
      <JournalForm 
        :initial-data="formData"
        :is-edit-mode="true"
        :draft-id="draftId"
        @save-draft="saveDraft"
        @submit-journal="submitJournal"
        @draft-saved="handleDraftSaved"
      />
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue';
import { useRouter, useRoute } from 'vue-router'; // 导入Vue Router组合式API
import JournalForm from './components/JournalForm.vue';

// 修复：使用Vue Router官方API获取路由实例和当前路由
const router = useRouter();
const route = useRoute();

// 状态管理
const draftId = ref(route.params.id as string);
const isLoading = ref(true);
const loadError = ref('');
const formData = ref<any>({});

// 修复：加载草稿时处理ID类型匹配
const loadDraft = () => {
  try {
    const savedDrafts = localStorage.getItem('journalDrafts');
    if (!savedDrafts) {
      throw new Error('No drafts found in localStorage');
    }
    
    const drafts = JSON.parse(savedDrafts);
    // 修复：ID转为字符串匹配（避免数字/字符串不匹配）
    const draft = drafts.find((d: any) => d.id?.toString() === draftId.value?.toString());
    
    if (!draft) {
      throw new Error(`Draft with ID ${draftId.value} not found`);
    }
    
    formData.value = draft;
    isLoading.value = false;
    console.log('Loaded draft for edit:', formData.value);
  } catch (error) {
    loadError.value = (error as Error).message;
    isLoading.value = false;
    console.error('Load draft error:', error);
  }
};

// 修复：保存编辑后的草稿（移除循环触发代码）
const saveDraft = (draftData: any) => {
  try {
    const drafts = JSON.parse(localStorage.getItem('journalDrafts') || '[]');
    // 修复：ID转为字符串匹配
    const existingIndex = drafts.findIndex((d: any) => d.id?.toString() === draftId.value?.toString());
    
    if (existingIndex > -1) {
      drafts[existingIndex] = {
        ...draftData,
        updatedAt: new Date().toISOString() // 强制更新时间
      };
      localStorage.setItem('journalDrafts', JSON.stringify(drafts));
      console.log('Updated draft:', drafts[existingIndex]);
    } else {
      // 如果没找到，添加为新草稿
      drafts.push(draftData);
      localStorage.setItem('journalDrafts', JSON.stringify(drafts));
    }
  } catch (error) {
    console.error('Save draft error:', error);
    alert('Failed to save draft changes: ' + (error as Error).message);
  }
};

// 提交期刊（核心修复：添加生成评审任务逻辑）
const submitJournal = (journalData: any) => {
  try {
    // 1. 先保存到 submittedJournals
    const submittedJournals = JSON.parse(localStorage.getItem('submittedJournals') || '[]');
    const existingJournalIndex = submittedJournals.findIndex((j: any) => j.id === journalData.id);
    
    const journalToSave = {
      ...journalData,
      status: 'pending_review', // 标记为待评审状态
      submittedAt: new Date().toISOString()
    };
    
    if (existingJournalIndex > -1) {
      submittedJournals[existingJournalIndex] = journalToSave;
    } else {
      submittedJournals.push(journalToSave);
    }
    
    localStorage.setItem('submittedJournals', JSON.stringify(submittedJournals));

    // 🌟 核心新增：生成/更新评审任务
    const peerReviews = JSON.parse(localStorage.getItem('peerReviews') || '[]');
    const existingReviewIndex = peerReviews.findIndex((r: any) => r.journalId === journalData.id);
    
    const reviewTask = {
      id: `review_${journalData.id}`,
      journalTitle: journalData.title,
      authorName: journalData.author || 'Unknown',
      submissionDate: new Date().toISOString(),
      status: 'pending' as const, // 重置为待评审状态
      contentPreview: journalData.content?.substring(0, 100) + '...' || '',
      journalId: journalData.id,
      reviewerId: localStorage.getItem('currentReviewerId') || 'reviewer_1',
      reviewResult: null // 清空原有评审结果（如果有）
    };
    
    if (existingReviewIndex > -1) {
      peerReviews[existingReviewIndex] = reviewTask;
    } else {
      peerReviews.push(reviewTask);
    }
    
    localStorage.setItem('peerReviews', JSON.stringify(peerReviews));

    // 2. 从草稿箱移除已提交的稿件
    const drafts = JSON.parse(localStorage.getItem('journalDrafts') || '[]');
    const updatedDrafts = drafts.filter((d: any) => d.id?.toString() !== journalData.id?.toString());
    localStorage.setItem('journalDrafts', JSON.stringify(updatedDrafts));

    // 提示并跳转
    alert('Journal updated and submitted for review successfully! Peer review task updated.');
    router.push('/journals');
  } catch (error) {
    console.error('Submit journal error:', error);
    alert('Failed to update journal. Please try again.');
  }
};

// 草稿保存成功处理
const handleDraftSaved = () => {
  alert('Draft updated successfully! Changes are reflected in Draft Box.');
  // 保存后自动跳转到草稿箱（通过路由跳转触发数据重新加载）
  router.push('/submissions/drafts');
};

// 初始化加载草稿
onMounted(() => {
  loadDraft();
});
</script>

<style scoped>
.edit-submission-container {
  max-width: 1400px;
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

/* 加载状态 */
.loading-state {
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

/* 错误状态 */
.error-state {
  text-align: center;
  padding: 64px 24px;
  background-color: white;
  border-radius: 16px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
  margin-top: 40px;
}

.error-icon {
  font-size: 48px;
  margin-bottom: 16px;
  color: #ef4444;
}

.error-state h2 {
  font-size: 24px;
  font-weight: 600;
  color: #1e293b;
  margin: 0 0 8px;
}

.error-state p {
  font-size: 16px;
  color: #64748b;
  margin: 0 0 24px;
}

.error-state .btn {
  background-color: #3b82f6;
  color: white;
  padding: 12px 24px;
  border-radius: 8px;
  border: none;
  font-size: 16px;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.2s;
}

.error-state .btn:hover {
  background-color: #2563eb;
  box-shadow: 0 4px 8px rgba(59, 130, 246, 0.2);
}

/* 表单卡片 */
.form-card {
  background-color: white;
  border-radius: 16px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
  padding: 32px;
  margin-bottom: 40px;
}

/* 响应式适配 */
@media (max-width: 768px) {
  .page-header {
    flex-direction: column;
    align-items: flex-start;
    gap: 16px;
  }
  
  .form-card {
    padding: 16px;
  }
  
  .page-title {
    font-size: 24px;
  }
}
</style>