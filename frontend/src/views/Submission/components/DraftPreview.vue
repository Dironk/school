<template>
  <div class="draft-preview-container">
    <!-- 页面头部 -->
    <div class="page-header">
      <button class="back-btn" @click="router.push('/submissions/drafts')">
        ← Back to Drafts
      </button>
      <h1 class="page-title">Draft Preview</h1>
      <button class="btn edit-btn" @click="editDraft">
        ✏️ Edit Draft
      </button>
    </div>

    <!-- 加载状态 -->
    <div class="loading-state" v-if="isLoading">
      <div class="loading-spinner">🔄</div>
      <p>Loading draft preview...</p>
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

    <!-- 预览内容 -->
    <div class="preview-card" v-if="!isLoading && !loadError">
      <!-- 标题 -->
      <h1 class="preview-title">{{ draftData.title }}</h1>
      
      <!-- 元信息 -->
      <div class="preview-meta">
        <span>Created: {{ formatDate(draftData.createdAt) }}</span>
        <span>Updated: {{ formatDate(draftData.updatedAt) }}</span>
        <span v-if="draftData.author">Author: {{ draftData.author }}</span>
      </div>
      
      <!-- 内容 -->
      <div class="preview-content">
        {{ draftData.content }}
      </div>
      
      <!-- 附件（修复NaN MB问题） -->
      <div class="preview-attachments" v-if="draftData.attachments && draftData.attachments.length">
        <h3>Attachments</h3>
        <div class="attachments-list">
          <div class="attachment-item" v-for="(file, index) in draftData.attachments" :key="index">
            <span class="file-name">{{ file.name }}</span>
            <span class="file-size">{{ file.size ? `${file.size} MB` : '0 MB' }}</span>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { ref, onMounted } from 'vue';
import { useRouter, useRoute } from 'vue-router';

export default {
  name: 'DraftPreview',
  setup() {
    const router = useRouter();
    const route = useRoute();
    
    const draftId = ref(route.params.id);
    const isLoading = ref(true);
    const loadError = ref('');
    const draftData = ref({});

    // 加载草稿数据
    const loadDraft = () => {
      try {
        const savedDrafts = localStorage.getItem('journalDrafts');
        if (!savedDrafts) {
          throw new Error('No drafts found');
        }
        
        const drafts = JSON.parse(savedDrafts);
        const draft = drafts.find(d => d.id?.toString() === draftId.value?.toString());
        
        if (!draft) {
          throw new Error(`Draft with ID ${draftId.value} not found`);
        }
        
        draftData.value = draft;
        isLoading.value = false;
      } catch (error) {
        loadError.value = error.message;
        isLoading.value = false;
        console.error('Load draft error:', error);
      }
    };

    // 格式化日期
    const formatDate = (dateString) => {
      if (!dateString) return 'N/A';
      const date = new Date(dateString);
      return date.toLocaleString();
    };

    // 跳转到编辑页面
    const editDraft = () => {
      router.push(`/submissions/edit/${draftId.value}`);
    };

    onMounted(() => {
      loadDraft();
    });

    return {
      router,
      isLoading,
      loadError,
      draftData,
      formatDate,
      editDraft
    };
  }
};
</script>

<style scoped>
.draft-preview-container {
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

.edit-btn {
  background-color: #3b82f6;
  color: white;
  padding: 10px 24px;
  border-radius: 8px;
  border: none;
  font-size: 14px;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.2s;
}

.edit-btn:hover {
  background-color: #2563eb;
}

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

.preview-card {
  background-color: white;
  border-radius: 16px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
  padding: 32px;
  margin-top: 24px;
}

.preview-title {
  font-size: 32px;
  font-weight: 700;
  color: #1e293b;
  margin: 0 0 16px;
  border-bottom: 1px solid #e9ecef;
  padding-bottom: 16px;
}

.preview-meta {
  display: flex;
  gap: 24px;
  font-size: 14px;
  color: #64748b;
  margin-bottom: 24px;
  flex-wrap: wrap;
}

.preview-content {
  font-size: 16px;
  line-height: 1.8;
  color: #212529;
  white-space: pre-wrap; /* 保留换行和空格 */
  margin-bottom: 32px;
}

.preview-attachments h3 {
  font-size: 18px;
  font-weight: 600;
  color: #1e293b;
  margin-bottom: 16px;
}

.attachments-list {
  border-top: 1px solid #e9ecef;
  padding-top: 16px;
}

.attachment-item {
  display: flex;
  justify-content: space-between;
  padding: 8px 0;
  border-bottom: 1px solid #f1f5f9;
}

.file-name {
  font-size: 14px;
  color: #3b82f6;
}

.file-size {
  font-size: 14px;
  color: #64748b;
}

@media (max-width: 768px) {
  .preview-card {
    padding: 16px;
  }
  
  .preview-title {
    font-size: 24px;
  }
  
  .preview-meta {
    flex-direction: column;
    gap: 8px;
  }
}
</style>