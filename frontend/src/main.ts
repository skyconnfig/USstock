import { createApp } from 'vue'
import { createPinia } from 'pinia'
import Antd from 'ant-design-vue'
import App from './App.vue'
import router from './router'
import { themeConfig } from './config/theme'
import 'ant-design-vue/dist/reset.css'
import './style.css'

const app = createApp(App)
const pinia = createPinia()

// 配置Ant Design Vue主题
app.config.globalProperties.$theme = themeConfig

app.use(pinia)
app.use(router)
app.use(Antd)

app.mount('#app')
