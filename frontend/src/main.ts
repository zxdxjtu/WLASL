import { createApp } from 'vue'
import { createPinia } from 'pinia'
import App from './App.vue'
import router from './router'

// 样式导入
import './styles/main.css'

const app = createApp(App)

// 插件注册
app.use(createPinia())
app.use(router)

// 挂载应用
app.mount('#app')