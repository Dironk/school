<template>
  <div class="ejst-layout-container" :class="{ collapsed: isSidebarCollapsed }">
    <!-- 顶部导航栏 -->
    <header class="ejst-header">
      <div class="header-left">
        <!-- 折叠/展开按钮 -->
        <button class="sidebar-toggle-btn" @click="toggleSidebar">
          <i class="icon">{{ isSidebarCollapsed ? '▶️' : '◀️' }}</i>
        </button>
        <h1 class="logo-text" :class="{ collapsed: isSidebarCollapsed }">
          Electronic Journal of a School Teacher
        </h1>
      </div>
      <div class="header-right">
        <span class="username">Mr. Smith</span>
        <span class="divider">|</span>
        <button class="header-btn outline-btn" @click="handleLogout" :disabled="isLoggingOut">
          <i class="icon">📚</i>
          <span>{{ isLoggingOut ? 'Logging out...' : 'Logout' }}</span>
        </button>
      </div>
    </header>

    <!-- 侧边栏导航 -->
    <aside class="ejst-sidebar" :class="{ collapsed: isSidebarCollapsed }">
      <nav class="sidebar-nav">
        <ul class="nav-list">
          <!-- 仪表盘 -->
          <li class="nav-item" :class="{ active: $route.path === '/dashboard' }">
            <router-link to="/dashboard" class="nav-link">
              <i class="icon">📊</i>
              <span class="nav-text" :class="{ collapsed: isSidebarCollapsed }">Dashboard</span>
            </router-link>
          </li>
          <!-- 我的期刊 -->
          <li class="nav-item" :class="{ active: $route.path === '/journals' }">
            <router-link to="/journals" class="nav-link">
              <i class="icon">📖</i>
              <span class="nav-text" :class="{ collapsed: isSidebarCollapsed }">My Journals</span>
            </router-link>
          </li>
          <!-- 新建投稿 -->
          <li class="nav-item" :class="{ active: $route.path.startsWith('/submissions') }">
            <router-link to="/submissions" class="nav-link">
              <i class="icon">✍️</i>
              <span class="nav-text" :class="{ collapsed: isSidebarCollapsed }">New Submission</span>
            </router-link>
          </li>
          <!-- 同行评审 -->
          <li class="nav-item" :class="{ active: $route.path.startsWith('/review') }">
            <router-link to="/review" class="nav-link">
              <i class="icon">🔍</i>
              <span class="nav-text" :class="{ collapsed: isSidebarCollapsed }">Peer Review</span>
            </router-link>
          </li>
          <!-- 期刊归档 -->
          <li class="nav-item" :class="{ active: $route.path === '/archive' }">
            <router-link to="/archive" class="nav-link">
              <i class="icon">📚</i>
              <span class="nav-text" :class="{ collapsed: isSidebarCollapsed }">Journal Archive</span>
            </router-link>
          </li>
          <!-- ✅ 修复：账户设置路由跳转 -->
          <li class="nav-item" :class="{ active: $route.path.startsWith('/account/settings') }">
            <router-link to="/account/settings" class="nav-link">
              <i class="icon">⚙️</i>
              <span class="nav-text" :class="{ collapsed: isSidebarCollapsed }">Account Settings</span>
            </router-link>
          </li>
        </ul>
      </nav>
    </aside>

    <!-- 主体内容区域 -->
    <main class="ejst-main-content">
      <transition name="content-fade" mode="out-in">
        <router-view />
      </transition>
    </main>
  </div>
</template>

<script>
export default {
  name: 'EJSTLayout',
  data() {
    return {
      isLoggingOut: false,
      // 新增：侧边栏折叠状态（默认展开）
      isSidebarCollapsed: false
    }
  },
  methods: {
    async handleLogout() {
      try {
        this.isLoggingOut = true
        await new Promise(resolve => setTimeout(resolve, 800))
        localStorage.removeItem('userToken')
        this.$router.push('/login')
      } catch (err) {
        alert('Logout failed!')
      } finally {
        this.isLoggingOut = false
      }
    },
    // 新增：切换侧边栏折叠/展开
    toggleSidebar() {
      this.isSidebarCollapsed = !this.isSidebarCollapsed
      // 可选：保存折叠状态到本地存储，刷新后保持状态
      localStorage.setItem('sidebarCollapsed', JSON.stringify(this.isSidebarCollapsed))
    }
  },
  // 新增：页面加载时恢复侧边栏状态
  mounted() {
    const savedState = localStorage.getItem('sidebarCollapsed')
    if (savedState) {
      this.isSidebarCollapsed = JSON.parse(savedState)
    }
  }
}
</script>

<style scoped>
/* 全局布局 */
.ejst-layout-container {
  display: grid;
  grid-template-areas:
    "header header"
    "sidebar main";
  grid-template-columns: 240px 1fr; /* 默认侧边栏宽度 */
  grid-template-rows: 70px 1fr;
  height: 100vh;
  margin: 0;
  padding: 0;
  font-family: 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
  color: #212529;
  background-color: #f5f7fa;
  box-sizing: border-box;
  transition: grid-template-columns 0.3s ease; /* 布局过渡动画 */
}

/* 折叠状态下的布局 */
.ejst-layout-container.collapsed {
  grid-template-columns: 64px 1fr; /* 折叠后侧边栏宽度 */
}

/* 顶部导航栏 */
.ejst-header {
  grid-area: header;
  background-color: #ffffff;
  border-bottom: 1px solid #e9ecef;
  padding: 0 24px;
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.header-left {
  display: flex;
  align-items: center;
  gap: 12px;
}

/* 新增：侧边栏切换按钮 */
.sidebar-toggle-btn {
  background: transparent;
  border: none;
  font-size: 18px;
  cursor: pointer;
  color: #3498db;
  padding: 8px;
  border-radius: 4px;
  transition: background-color 0.2s ease;
}

.sidebar-toggle-btn:hover {
  background-color: #e3f2fd;
}

.header-left .logo-text {
  font-size: 22px;
  font-weight: 600;
  color: #3498db;
  margin: 0;
  transition: opacity 0.3s ease, font-size 0.3s ease;
}

/* 折叠状态下隐藏logo文字 */
.logo-text.collapsed {
  opacity: 0;
  font-size: 0;
  width: 0;
  overflow: hidden;
}

.header-right {
  display: flex;
  align-items: center;
  gap: 12px;
}

.username {
  font-size: 16px;
  color: #495057;
}

.divider {
  color: #dee2e6;
}

.header-btn {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 8px 16px;
  border-radius: 8px;
  font-size: 14px;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.2s ease;
}

.outline-btn {
  background-color: transparent;
  border: 1px solid #3498db;
  color: #3498db;
}

.outline-btn:hover {
  background-color: #3498db;
  color: #ffffff;
}

.header-btn:disabled {
  opacity: 0.7;
  cursor: not-allowed;
}

/* 侧边栏 */
.ejst-sidebar {
  grid-area: sidebar;
  background-color: #ffffff;
  border-right: 1px solid #e9ecef;
  padding: 24px 0;
  transition: width 0.3s ease;
  width: 240px; /* 默认宽度 */
  overflow: hidden;
}

/* 折叠状态下的侧边栏 */
.ejst-sidebar.collapsed {
  width: 64px; /* 折叠后宽度 */
}

.nav-list {
  list-style: none;
  padding: 0;
  margin: 0;
}

.nav-item {
  margin: 4px 0;
}

.nav-link {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px 24px;
  color: #495057;
  text-decoration: none;
  font-size: 16px;
  transition: all 0.2s ease;
  white-space: nowrap; /* 防止文字换行 */
}

/* 折叠状态下调整内边距 */
.ejst-sidebar.collapsed .nav-link {
  padding: 12px 20px;
  justify-content: center; /* 图标居中 */
}

.nav-item.active .nav-link {
  background-color: #e3f2fd;
  color: #3498db;
  font-weight: 500;
  border-left: 3px solid #3498db;
}

/* 折叠状态下隐藏左侧边框 */
.ejst-sidebar.collapsed .nav-item.active .nav-link {
  border-left: none;
  border-radius: 8px;
}

.nav-link:hover:not(.active) {
  background-color: #f8f9fa;
}

/* 导航文字样式 */
.nav-text {
  transition: opacity 0.3s ease, width 0.3s ease;
}

/* 折叠状态下隐藏导航文字 */
.nav-text.collapsed {
  opacity: 0;
  width: 0;
  overflow: hidden;
}

/* 主体内容 */
.ejst-main-content {
  grid-area: main;
  padding: 32px;
  overflow-y: auto;
  background-color: #f5f7fa;
}

/* 内容切换动画 */
.content-fade-enter-active, .content-fade-leave-active {
  transition: opacity 0.3s ease;
}
.content-fade-enter-from, .content-fade-leave-to {
  opacity: 0;
}

/* 响应式适配 */
@media (max-width: 768px) {
  .ejst-layout-container {
    grid-template-columns: 64px 1fr; /* 移动端默认折叠 */
  }
  
  .ejst-layout-container:not(.collapsed) {
    grid-template-columns: 240px 1fr;
  }
  
  .logo-text {
    display: none; /* 移动端隐藏logo */
  }
}
</style>