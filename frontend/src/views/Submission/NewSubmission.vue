<template>
  <div class="new-submission-container">
    <!-- 页面头部 -->
    <div class="page-header">
      <button class="back-btn" @click="router.push('/submissions/drafts')">
        ← Back to Drafts
      </button>
      <h1 class="page-title">New Journal Submission</h1>
    </div>

    <!-- 投稿表单 -->
    <div class="form-card">
      <JournalForm 
        @save-draft="saveDraft"
        @submit-journal="submitJournal"
        @draft-saved="handleDraftSaved"
      />
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue';
import { useRouter } from 'vue-router'; // 导入Vue Router组合式API
import JournalForm from './components/JournalForm.vue';

// 修复：使用Vue Router官方API获取路由实例
const router = useRouter();

// 从localStorage正确读取草稿
const loadDrafts = () => {
  try {
    const savedDrafts = localStorage.getItem('journalDrafts');
    return savedDrafts ? JSON.parse(savedDrafts) : [];
  } catch (e) {
    console.error('Failed to load drafts:', e);
    return [];
  }
};

// 修复：保存草稿逻辑（确保ID唯一、数据完整，移除循环触发代码）
const saveDraft = (draftData: any) => {
  try {
    const drafts = loadDrafts();
    
    // 确保 draftData 有唯一ID（处理数字/字符串ID兼容）
    const draftId = draftData.id?.toString() || Date.now().toString();
    draftData.id = draftId;
    
    // 检查是否已存在（通过ID）
    const existingIndex = drafts.findIndex(d => d.id?.toString() === draftId);
    
    if (existingIndex > -1) {
      // 更新现有草稿
      drafts[existingIndex] = draftData;
    } else {
      // 添加新草稿（补全必要字段）
      drafts.push({
        ...draftData,
        createdAt: draftData.createdAt || new Date().toISOString(),
        updatedAt: new Date().toISOString(),
        status: 'draft'
      });
    }
    
    // 保存到localStorage（确保JSON序列化正常）
    localStorage.setItem('journalDrafts', JSON.stringify(drafts));
    console.log('Draft saved successfully:', drafts); // 调试：打印保存的草稿
  } catch (error) {
    console.error('Failed to save draft:', error);
    alert('Failed to save draft. Please check console for details.');
  }
};

// 提交期刊（核心修复：添加生成评审任务逻辑）
const submitJournal = (journalData: any) => {
  try {
    // 1. 先保存到 submittedJournals（原有逻辑）
    const submittedJournals = JSON.parse(localStorage.getItem('submittedJournals') || '[]');
    const existingJournalIndex = submittedJournals.findIndex(j => j.id === journalData.id);
    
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

    // 🌟 核心新增：生成评审任务，同步到 peerReviews
    const peerReviews = JSON.parse(localStorage.getItem('peerReviews') || '[]');
    const existingReviewIndex = peerReviews.findIndex(r => r.journalId === journalData.id);
    
    const reviewTask = {
      id: `review_${journalData.id}`,
      journalTitle: journalData.title,
      authorName: journalData.author || 'Unknown',
      submissionDate: new Date().toISOString(),
      status: 'pending' as const, // 待评审状态
      contentPreview: journalData.content?.substring(0, 100) + '...' || '',
      journalId: journalData.id,
      reviewerId: localStorage.getItem('currentReviewerId') || 'reviewer_1', // 可根据实际用户ID替换
      reviewResult: null
    };
    
    if (existingReviewIndex > -1) {
      peerReviews[existingReviewIndex] = reviewTask;
    } else {
      peerReviews.push(reviewTask);
    }
    
    localStorage.setItem('peerReviews', JSON.stringify(peerReviews));

    // 2. 从草稿箱移除已提交的稿件
    const drafts = loadDrafts();
    const updatedDrafts = drafts.filter(d => d.id?.toString() !== journalData.id?.toString());
    localStorage.setItem('journalDrafts', JSON.stringify(updatedDrafts));

    // 提示并跳转
    alert('Journal submitted for review successfully! A peer review task has been created.');
    router.push('/journals');
  } catch (error) {
    console.error('Failed to submit journal:', error);
    alert('Failed to submit journal. Please try again.');
  }
};

// 草稿保存成功处理
const handleDraftSaved = () => {
  alert('Draft saved successfully! You can check it in Draft Box.');
  // 保存后自动跳转到草稿箱（通过路由跳转触发数据重新加载）
  router.push('/submissions/drafts');
};

onMounted(() => {
  // 初始化逻辑（如有需要可添加）
});
</script>

<style scoped>
.new-submission-container {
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