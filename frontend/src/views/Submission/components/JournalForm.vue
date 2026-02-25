<template>
  <div class="journal-form">
    <!-- 标题输入 -->
    <div class="form-group">
      <label class="form-label">Journal Title *</label>
      <input 
        v-model="formData.title" 
        type="text" 
        class="form-input" 
        placeholder="Enter journal title"
        required
      />
    </div>

    <!-- 内容输入 -->
    <div class="form-group">
      <label class="form-label">Content *</label>
      <textarea 
        v-model="formData.content" 
        class="form-textarea" 
        rows="10"
        placeholder="Enter journal content"
        required
      ></textarea>
    </div>

    <!-- 作者信息 -->
    <div class="form-group">
      <label class="form-label">Author Name</label>
      <input 
        v-model="formData.author" 
        type="text" 
        class="form-input" 
        placeholder="Enter author name"
      />
    </div>

    <!-- 附件上传 -->
    <div class="form-group">
      <label class="form-label">Attachments</label>
      <div class="file-upload">
        <input 
          type="file" 
          multiple
          @change="handleFileUpload"
          class="file-input"
          id="file-upload"
        />
        <label for="file-upload" class="file-upload-label">
          📤 Upload Files
        </label>
        
        <!-- 已上传文件列表 -->
        <div class="uploaded-files" v-if="formData.attachments.length">
          <div class="file-item" v-for="(file, index) in formData.attachments" :key="index">
            <span class="file-name">{{ file.name }}</span>
            <span class="file-size">{{ file.size ? `${file.size} MB` : '0 MB' }}</span>
            <button class="remove-file-btn" @click="removeFile(index)">×</button>
          </div>
        </div>
      </div>
    </div>

    <!-- 操作按钮 -->
    <div class="form-actions">
      <button 
        class="btn save-btn" 
        @click="handleSaveDraft"
      >
        {{ isEditMode ? 'Update Draft' : 'Save Draft' }}
      </button>
      <button 
        class="btn submit-btn" 
        @click="handleSubmitJournal"
        style="margin-left: 12px;"
      >
        Submit for Review
      </button>
      <button 
        class="btn preview-btn" 
        @click="handlePreview"
        style="margin-left: 12px;"
      >
        Preview
      </button>
    </div>
  </div>
</template>

<script>
import { ref, watch, defineProps, defineEmits } from 'vue';
import { useRouter } from 'vue-router';

export default {
  name: 'JournalForm',
  props: {
    initialData: {
      type: Object,
      default: () => ({})
    },
    isEditMode: {
      type: Boolean,
      default: false
    },
    draftId: {
      type: [String, Number],
      default: ''
    }
  },
  emits: ['save-draft', 'submit-journal', 'draft-saved'],
  setup(props, { emit }) {
    const router = useRouter();
    
    // 表单数据
    const formData = ref({
      id: props.draftId || Date.now().toString(),
      title: props.initialData.title || '',
      content: props.initialData.content || '',
      author: props.initialData.author || '',
      attachments: props.initialData.attachments || [],
      createdAt: props.initialData.createdAt || new Date().toISOString(),
      updatedAt: new Date().toISOString(),
      status: 'draft'
    });

    // 监听初始数据变化（编辑模式）
    watch(() => props.initialData, (newVal) => {
      if (newVal && props.isEditMode) {
        formData.value = {
          ...newVal,
          updatedAt: new Date().toISOString()
        };
      }
    }, { immediate: true, deep: true });

    // 处理文件上传（修复NaN MB问题）
    const handleFileUpload = (event) => {
      const files = event.target.files;
      if (files.length === 0) return;
      
      const newFiles = Array.from(files).map(file => {
        // 计算文件大小（MB），保留2位小数
        const fileSizeMB = (file.size / (1024 * 1024)).toFixed(2);
        return {
          name: file.name,
          size: fileSizeMB, // 存储计算后的大小
          type: file.type,
          url: URL.createObjectURL(file)
        };
      });
      
      formData.value.attachments = [...formData.value.attachments, ...newFiles];
      // 清空input值，允许重复上传同一文件
      event.target.value = '';
    };

    // 移除文件
    const removeFile = (index) => {
      formData.value.attachments.splice(index, 1);
    };

    // 保存草稿
    const handleSaveDraft = () => {
      if (!formData.value.title || !formData.value.content) {
        alert('Title and Content are required!');
        return;
      }
      emit('save-draft', formData.value);
      emit('draft-saved');
    };

    // 提交审核
    const handleSubmitJournal = () => {
      if (!formData.value.title || !formData.value.content) {
        alert('Title and Content are required!');
        return;
      }
      formData.value.status = 'pending';
      emit('submit-journal', formData.value);
    };

    // 预览草稿
    const handlePreview = () => {
      if (!formData.value.title || !formData.value.content) {
        alert('Title and Content are required to preview!');
        return;
      }
      // 先临时保存到localStorage，再跳转到预览页面
      const tempDrafts = JSON.parse(localStorage.getItem('journalDrafts') || '[]');
      const existingIndex = tempDrafts.findIndex(d => d.id === formData.value.id);
      
      if (existingIndex > -1) {
        tempDrafts[existingIndex] = formData.value;
      } else {
        tempDrafts.push(formData.value);
      }
      
      localStorage.setItem('journalDrafts', JSON.stringify(tempDrafts));
      router.push(`/submissions/preview/${formData.value.id}`);
    };

    return {
      formData,
      isEditMode: props.isEditMode,
      handleSaveDraft,
      handleSubmitJournal,
      handlePreview,
      handleFileUpload,
      removeFile
    };
  }
};
</script>

<style scoped>
.journal-form {
  width: 100%;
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

.form-input {
  width: 100%;
  padding: 12px 16px;
  border: 1px solid #e2e8f0;
  border-radius: 8px;
  font-size: 14px;
  transition: border-color 0.2s;
}

.form-input:focus {
  outline: none;
  border-color: #3b82f6;
  box-shadow: 0 0 0 2px rgba(59, 130, 246, 0.1);
}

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

/* 文件上传样式 */
.file-upload {
  position: relative;
}

.file-input {
  display: none;
}

.file-upload-label {
  display: inline-block;
  padding: 12px 24px;
  background-color: #f8fafc;
  color: #3b82f6;
  border: 1px dashed #cbd5e1;
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.2s;
}

.file-upload-label:hover {
  background-color: #eff6ff;
  border-color: #3b82f6;
}

.uploaded-files {
  margin-top: 16px;
}

.file-item {
  display: flex;
  align-items: center;
  padding: 8px 12px;
  background-color: #f8fafc;
  border-radius: 6px;
  margin-bottom: 8px;
}

.file-name {
  flex: 1;
  font-size: 14px;
  color: #1e293b;
}

.file-size {
  font-size: 12px;
  color: #64748b;
  margin-right: 12px;
}

.remove-file-btn {
  background-color: transparent;
  border: none;
  color: #ef4444;
  font-size: 16px;
  cursor: pointer;
  padding: 0 4px;
}

.remove-file-btn:hover {
  color: #b91c1c;
}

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

.save-btn {
  background-color: #f8fafc;
  color: #3b82f6;
  border: 1px solid #3b82f6;
}

.save-btn:hover {
  background-color: #eff6ff;
}

.submit-btn {
  background-color: #3b82f6;
  color: white;
}

.submit-btn:hover {
  background-color: #2563eb;
  box-shadow: 0 4px 8px rgba(59, 130, 246, 0.2);
}

.preview-btn {
  background-color: #f0fdf4;
  color: #16a34a;
  border: 1px solid #16a34a;
}

.preview-btn:hover {
  background-color: #dcfce7;
}

@media (max-width: 768px) {
  .form-actions {
    flex-direction: column;
    gap: 12px;
  }
  
  .btn {
    width: 100%;
  }
}
</style>