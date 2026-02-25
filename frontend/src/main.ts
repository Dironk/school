import { createApp } from 'vue'
import App from './App.vue'
import router from './router'
import ElementPlus from 'element-plus'
import 'element-plus/dist/index.css'

// 仅保留核心依赖，移除所有多余导入
const app = createApp(App)
app.use(router)
app.use(ElementPlus)
app.mount('#app')