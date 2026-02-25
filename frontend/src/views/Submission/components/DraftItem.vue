<template>
  <div class="draft-item">
    <div class="draft-info">
      <h3 class="draft-title">{{ draft.title }}</h3>
      <div class="draft-meta">
        <span>Updated: {{ formatDate(draft.updatedAt) }}</span>
        <span v-if="draft.author">By: {{ draft.author }}</span>
      </div>
      <!-- 内容预览（截断） -->
      <p class="draft-content-preview">
        {{ draft.content ? (draft.content.length > 100 ? draft.content.substring(0, 100) + '...' : draft.content) : 'No content' }}
      </p>
    </div>
    <div class="draft-actions">
      <!-- 新增 View 按钮 -->
      <button class="btn view-btn" @click="handleView">
        📖 View
      </button>
      <button class="btn edit-btn" @click="handleEdit">
        ✏️ Edit
      </button>
      <button class="btn delete-btn" @click="handleDelete">
        🗑️ Delete
      </button>
    </div>
  </div>
</template>

<script>
import { defineProps, defineEmits } from 'vue';
import { useRouter } from 'vue-router';

export default {
  name: 'DraftItem',
  props: {
    draft: {
      type: Object,
      required: true
    }
  },
  emits: ['edit', 'delete'],
  setup(props, { emit }) {
    const router = useRouter();

    // 格式化日期
    const formatDate = (dateString) => {
      if (!dateString) return 'N/A';
      const date = new Date(dateString);
      return date.toLocaleDateString();
    };

    // 查看草稿（新增）
    const handleView = () => {
      router.push(`/submissions/preview/${props.draft.id}`);
    };

    // 编辑草稿
    const handleEdit = () => {
      emit('edit', props.draft);
    };

    // 删除草稿
    const handleDelete = () => {
      if (confirm(`Are you sure you want to delete "${props.draft.title}"?`)) {
        emit('delete', props.draft.id);
      }
    };

    return {
      formatDate,
      handleView, // 暴露查看方法
      handleEdit,
      handleDelete
    };
  }
};
</script>

<style scoped>
.draft-item {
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

.draft-item:hover {
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
}

.draft-info {
  flex: 1;
}

.draft-title {
  font-size: 18px;
  font-weight: 600;
  color: #1e293b;
  margin: 0 0 8px;
  cursor: pointer;
  transition: color 0.2s;
}

.draft-title:hover {
  color: #3b82f6;
}

.draft-meta {
  display: flex;
  gap: 16px;
  font-size: 14px;
  color: #64748b;
  margin-bottom: 12px;
}

.draft-content-preview {
  font-size: 14px;
  color: #475569;
  line-height: 1.6;
  margin: 0;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.draft-actions {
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

/* 新增 View 按钮样式 */
.view-btn {
  background-color: #eff6ff;
  color: #3b82f6;
}

.view-btn:hover {
  background-color: #dbeafe;
}

.edit-btn {
  background-color: #f0fdf4;
  color: #16a34a;
}

.edit-btn:hover {
  background-color: #dcfce7;
}

.delete-btn {
  background-color: #fee2e2;
  color: #b91c1c;
}

.delete-btn:hover {
  background-color: #fecaca;
}

@media (max-width: 768px) {
  .draft-item {
    flex-direction: column;
    padding: 16px;
  }
  
  .draft-actions {
    margin-left: 0;
    margin-top: 16px;
    width: 100%;
    justify-content: space-between;
  }
  
  .btn {
    flex: 1;
    justify-content: center;
  }
}
</style>