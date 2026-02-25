import { createRouter, createWebHistory, RouteRecordRaw } from "vue-router";

// 按你实际的文件结构导入组件
import Login from "@/views/auth/Login.vue";
import Register from "@/views/auth/Register.vue";
import ForgotPassword from "@/views/auth/ForgotPassword.vue";
import ResetPassword from "@/views/auth/ResetPassword.vue";
import Dashboard from "@/views/Dashboard.vue";
import Layout from "@/views/Layout.vue";

// 🌟 替换原有 Submission 导入，适配新拆分的组件
import DraftBox from "@/views/Submission/DraftBox.vue";
import NewSubmission from "@/views/Submission/NewSubmission.vue";
import EditSubmission from "@/views/Submission/EditSubmission.vue";
// 修正：匹配你实际的 DraftPreview 组件路径（components 子目录）
import DraftPreview from "@/views/Submission/components/DraftPreview.vue";

// Journals 相关组件（你的文件路径：views/journals/ 下）
import Journals from "@/views/journals/journals.vue";
import JournalDetail from "@/views/journals/JournalDetail.vue";

// 按需导入 Peer Review 相关组件（评审模块）
const PeerReview = () => import("@/views/Review/PeerReview.vue");
const ReviewDetail = () => import("@/views/Review/ReviewDetail.vue");
const ReviewEdit = () => import("@/views/Review/ReviewEdit.vue");

// 按需导入其他缺失的组件（避免初始加载过大）
const JournalArchive = () => import("@/views/Archive/JournalArchive.vue");
const AccountSettings = () => import("@/views/Settings/AccountSettings.vue");

// 路由规则定义
const routes: Array<RouteRecordRaw> = [
  // 认证相关路由（完全保留）
  {
    path: "/login",
    name: "Login",
    component: Login
  },
  {
    path: "/register",
    name: "Register",
    component: Register
  },
  {
    path: "/forgot-password",
    name: "ForgotPassword",
    component: ForgotPassword
  },
  {
    path: "/reset-password",
    name: "ResetPassword",
    component: ResetPassword
  },

  // 主布局路由（需要登录才能访问）
  {
    path: "/",
    component: Layout,
    redirect: "/dashboard", // 默认跳转到仪表盘
    children: [
      // 仪表盘（完全保留）
      {
        path: "dashboard",
        name: "Dashboard",
        component: Dashboard
      },

      // 期刊列表 & 详情（完全保留）
      {
        path: "journals",
        name: "Journals",
        component: Journals
      },
      {
        path: "journals/:id",
        name: "JournalDetail",
        component: JournalDetail
      },

      // 🌟 重构投稿路由：适配新拆分的草稿箱/新建/编辑页面
      {
        path: "submissions",
        redirect: "/submissions/drafts" // 访问 /submissions 跳转到草稿箱（替代原新建投稿）
      },
      {
        path: "submissions/drafts",
        name: "DraftBox",
        component: DraftBox // 草稿箱页面
      },
      {
        path: "submissions/new",
        name: "NewSubmission",
        component: NewSubmission // 新建投稿页面
      },
      {
        path: "submissions/edit/:id",
        name: "EditSubmission",
        component: EditSubmission // 编辑投稿页面
      },
      // 草稿预览路由（匹配 /submissions/preview/草稿ID）
      {
        path: "submissions/preview/:id",
        name: "DraftPreview",
        component: DraftPreview // 草稿预览页面
      },

      // 🌟 新增：Peer Review 评审模块完整路由
      {
        path: "review",
        name: "PeerReview",
        component: PeerReview // 评审列表页面
      },
      {
        path: "review/detail/:id",
        name: "ReviewDetail",
        component: ReviewDetail // 评审详情页面
      },
      {
        path: "review/edit/:id",
        name: "ReviewEdit",
        component: ReviewEdit // 评审编辑/提交页面
      },

      // 补充侧边栏缺失的路由（完全保留）
      {
        path: "archive",
        name: "JournalArchive",
        component: JournalArchive
      },
      
      // ✅ 优化：Account Settings 路由（增加可读性，保持路径简洁）
      {
        path: "account/settings", // 更语义化的路径：/account/settings
        name: "AccountSettings",
        component: AccountSettings
      },
      
      // ✅ 兼容：保留原 /settings 路径重定向到新路径，避免旧链接失效
      {
        path: "settings",
        redirect: "/account/settings"
      }
    ]
  },

  // 404 路由（兜底，匹配所有未定义的路径）
  {
    path: "/:pathMatch(.*)*",
    redirect: "/dashboard" // 未知路径跳转到仪表盘
  }
];

// 创建路由实例（完全保留原有配置）
const router = createRouter({
  history: createWebHistory(), // 使用 HTML5 History 模式
  routes,
  // 可选：路由跳转时滚动到顶部
  scrollBehavior() {
    return { top: 0 };
  }
});

// 路由守卫（登录验证，增强鲁棒性）
router.beforeEach((to, from, next) => {
  const isLoggedIn = !!localStorage.getItem("userToken");
  const isAuthPage = ["Login", "Register", "ForgotPassword", "ResetPassword"].includes(to.name as string);

  // 处理路由名称为 null 的情况（如 404 路由）
  if (!to.name) {
    next("/dashboard");
    return;
  }

  // 未登录且访问非认证页面 → 跳转到登录页
  if (!isLoggedIn && !isAuthPage) {
    next("/login");
  }
  // 已登录且访问认证页面 → 跳转到仪表盘
  else if (isLoggedIn && isAuthPage) {
    next("/dashboard");
  }
  // 其他情况正常放行
  else {
    next();
  }
});

// ✅ 新增：路由错误捕获（调试用）
router.onError((error) => {
  console.error("Router error:", error);
  // 捕获组件加载失败的错误
  if (error.message.includes("Failed to fetch dynamically imported module")) {
    alert("Failed to load page: Please check the component path.");
  }
});

export default router;