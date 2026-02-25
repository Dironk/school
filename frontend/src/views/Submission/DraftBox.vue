<template>
  <div class="draft-box-container">
    <!-- 页面头部 -->
    <div class="page-header">
      <button class="back-btn" @click="router.push('/journals')">
        ← Back to My Journals
      </button>
      <h1 class="page-title">My Drafts</h1>
      <button class="btn new-draft-btn" @click="router.push('/submissions/new')">
        <i class="icon">➕</i> New Submission
      </button>
    </div>

    <!-- 调试信息（可选：方便排查） -->
    <div class="debug-info" v-if="showDebug">
      <p>Local Storage journalDrafts: {{ JSON.stringify(drafts) }}</p>
    </div>

    <!-- 草稿统计 -->
    <div class="draft-stats" v-if="drafts.length">
      <div class="stat-card">
        <span class="stat-number">{{ drafts.length }}</span>
        <span class="stat-label">Saved Drafts</span>
      </div>
      <div class="stat-card">
        <span class="stat-number">{{ getLastUpdated() }}</span>
        <span class="stat-label">Last Updated</span>
      </div>
      <button class="btn clear-btn" @click="clearAllDrafts" v-if="drafts.length">
        <i class="icon">🗑️</i> Clear All Drafts
      </button>
    </div>

    <!-- 空状态 -->
    <div class="empty-state" v-if="!drafts.length">
      <div class="empty-icon">📝</div>
      <h2>No Saved Drafts</h2>
      <p>You don't have any saved journal drafts yet.</p>
      <button class="btn primary-btn" @click="router.push('/submissions/new')">
        Start a New Submission
      </button>
    </div>

    <!-- 草稿列表 -->
    <div class="drafts-list" v-if="drafts.length">
      <DraftItem 
        v-for="draft in sortedDrafts" 
        :key="draft.id" 
        :draft="draft"
        @edit="editDraft"
        @delete="deleteDraft"
      />
    </div>
  </div>
</template>

<script>
import { ref, computed, onMounted, onUnmounted, watch } from 'vue';
import { useRouter } from 'vue-router'; // 导入Vue Router组合式API
import DraftItem from './components/DraftItem.vue';

export default {
  name: 'DraftBox',
  components: {
    DraftItem
  },
  setup() {
    // 调试开关（可选）
    const showDebug = ref(false);
    // 草稿数据（从localStorage加载）
    const drafts = ref([]);
    // 使用Vue Router官方API获取路由实例
    const router = useRouter();

    // 关键修复：提前定义routeWatcher变量，避免未定义报错
    let routeWatcher = null;

    // 确保正确加载草稿（添加错误处理）
    const loadDrafts = () => {
      try {
        const savedDrafts = localStorage.getItem('journalDrafts');
        console.log('Loaded from localStorage:', savedDrafts); // 调试日志
        
        if (savedDrafts) {
          drafts.value = JSON.parse(savedDrafts);
          // 过滤无效草稿（确保有title和id）
          drafts.value = drafts.value.filter(d => d && d.title && d.id);
        } else {
          drafts.value = [];
        }
      } catch (e) {
        console.error('Failed to load drafts:', e);
        drafts.value = [];
        alert('Failed to load drafts: ' + e.message);
      }
    };

    // 保存草稿到localStorage（添加错误处理）
    const saveDraftsToStorage = () => {
      try {
        localStorage.setItem('journalDrafts', JSON.stringify(drafts.value));
        console.log('Saved to localStorage:', drafts.value); // 调试日志
      } catch (e) {
        console.error('Failed to save drafts:', e);
        alert('Failed to save drafts: ' + e.message);
      }
    };

    // 按更新时间排序（最新的在前）
    const sortedDrafts = computed(() => {
      return [...drafts.value].sort((a, b) => {
        // 处理日期为空的情况
        const dateA = a.updatedAt ? new Date(a.updatedAt) : new Date(0);
        const dateB = b.updatedAt ? new Date(b.updatedAt) : new Date(0);
        return dateB - dateA;
      });
    });

    // 获取最后更新时间
    const getLastUpdated = () => {
      if (!drafts.length) return 'N/A';
      const latestDraft = sortedDrafts.value[0];
      const date = latestDraft.updatedAt ? new Date(latestDraft.updatedAt) : new Date();
      return date.toLocaleDateString();
    };

    // 编辑草稿
    const editDraft = (draft) => {
      // 使用正确的路由跳转方式
      router.push(`/submissions/edit/${draft.id.toString()}`);
    };

    // 删除草稿
    const deleteDraft = (draftId) => {
      // 处理ID类型匹配
      drafts.value = drafts.value.filter(draft => draft.id.toString() !== draftId.toString());
      saveDraftsToStorage();
    };

    // 清空所有草稿
    const clearAllDrafts = () => {
      if (confirm('Are you sure you want to delete all your drafts? This action cannot be undone.')) {
        drafts.value = [];
        saveDraftsToStorage();
      }
    };

    // 初始化加载草稿
    onMounted(() => {
      loadDrafts();
      
      // 关键修复：给routeWatcher赋值，监听路由变化
      routeWatcher = watch(
        () => router.currentRoute.value,
        () => {
          loadDrafts(); // 路由变化时重新加载草稿
        },
        { immediate: true }
      );
    });

    // 组件卸载时移除监听
    onUnmounted(() => {
      // 关键修复：判断routeWatcher存在后再取消监听
      if (routeWatcher) {
        routeWatcher();
      }
    });

    return {
      router, // 暴露路由实例给模板使用
      showDebug,
      drafts,
      sortedDrafts,
      getLastUpdated,
      editDraft,
      deleteDraft,
      clearAllDrafts
    };
  }
};
</script>

<style scoped>
.draft-box-container {
  max-width: 1200px;
  margin: 0 auto;
  padding: 0 24px;
  font-family: 'Segoe UI', Roboto, sans-serif;
  color: #212529;
  min-height: 100vh;
  padding-bottom: 40px;
}

/* 调试信息 */
.debug-info {
  padding: 16px;
  background-color: #fef3c7;
  border-radius: 8px;
  margin: 16px 0;
  font-size: 12px;
  color: #92400e;
}

/* 页面头部 */
.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin: 24px 0;
  padding-bottom: 16px;
  border-bottom: 1px solid #e9ecef;
  flex-wrap: wrap;
  gap: 16px;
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
  white-space: nowrap;
}

.back-btn:hover {
  text-decoration: underline;
}

.page-title {
  font-size: 28px;
  font-weight: 700;
  margin: 0;
  color: #1e293b;
  flex: 1;
}

.new-draft-btn {
  background-color: #3b82f6;
  color: white;
  padding: 10px 24px;
  border-radius: 8px;
  border: none;
  font-size: 14px;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.2s;
  display: flex;
  align-items: center;
  gap: 8px;
}

.new-draft-btn:hover {
  background-color: #2563eb;
  box-shadow: 0 4px 8px rgba(59, 130, 246, 0.2);
}

/* 草稿统计 */
.draft-stats {
  display: flex;
  gap: 16px;
  margin: 24px 0;
  align-items: center;
  flex-wrap: wrap;
}

.stat-card {
  background-color: #f8fafc;
  padding: 16px 24px;
  border-radius: 8px;
  display: flex;
  flex-direction: column;
}

.stat-number {
  font-size: 24px;
  font-weight: 700;
  color: #1e293b;
}

.stat-label {
  font-size: 14px;
  color: #64748b;
}

.clear-btn {
  background-color: #fee2e2;
  color: #b91c1c;
  padding: 8px 16px;
  border-radius: 6px;
  border: none;
  font-size: 13px;
  font-weight: 500;
  cursor: pointer;
  margin-left: auto;
  display: flex;
  align-items: center;
  gap: 6px;
}

.clear-btn:hover {
  background-color: #fecaca;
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

.primary-btn:hover {
  background-color: #2563eb;
  box-shadow: 0 4px 8px rgba(59, 130, 246, 0.2);
}

/* 草稿列表 */
.drafts-list {
  margin-top: 24px;
}

/* 响应式适配 */
@media (max-width: 768px) {
  .page-header {
    flex-direction: column;
    align-items: flex-start;
  }
  
  .new-draft-btn {
    width: 100%;
    justify-content: center;
  }
  
  .draft-stats {
    flex-direction: column;
    align-items: flex-start;
  }
  
  .clear-btn {
    margin-left: 0;
    width: 100%;
    justify-content: center;
  }
  
  .stat-card {
    width: 100%;
    text-align: center;
  }
}
</style>