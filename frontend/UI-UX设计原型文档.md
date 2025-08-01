# SignLang Live - UI/UX设计原型文档

## 1. 设计理念与原则

### 1.1 设计哲学
**"包容性设计，让每个人都能自由表达"**

我们的设计理念围绕三个核心价值：
- **包容性**: 为听障人士和手语学习者创建无障碍的体验
- **简洁性**: 直观易用，降低学习成本
- **现代性**: 采用Instagram风格，贴近年轻用户审美

### 1.2 设计原则

#### 1.2.1 用户体验原则
```yaml
可访问性优先:
  - 支持屏幕阅读器
  - 高对比度模式
  - 键盘导航支持
  
视觉层次清晰:
  - 明确的信息架构
  - 合理的视觉权重
  - 一致的交互模式

响应式设计:
  - 移动端优先
  - 跨设备一致性
  - 自适应布局
```

#### 1.2.2 Instagram风格特征
```css
/* 设计风格关键词 */
.instagram-style {
  /* 视觉元素 */
  border-radius: 12px; /* 圆角设计 */
  box-shadow: 0 2px 10px rgba(0,0,0,0.1); /* 卡片阴影 */
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); /* 渐变背景 */
  
  /* 交互反馈 */
  transition: all 0.3s ease; /* 平滑动画 */
  transform: scale(1.05); /* 悬停缩放 */
  
  /* 布局特征 */
  display: grid;
  gap: 16px; /* 统一间距 */
  padding: 20px; /* 内边距 */
}
```

## 2. 视觉设计系统

### 2.1 色彩系统

#### 2.1.1 主色调
```css
:root {
  /* 主色调 - 基于Instagram配色 */
  --primary-gradient: linear-gradient(45deg, #f09433 0%,#e6683c 25%,#dc2743 50%,#cc2366 75%,#bc1888 100%);
  --primary-color: #e91e63; /* 主色 */
  --primary-light: #ff6090; /* 主色浅色 */
  --primary-dark: #ad1457; /* 主色深色 */
  
  /* 辅助色 */
  --secondary-color: #2196f3; /* 蓝色 - 用于信息提示 */
  --accent-color: #ff9800; /* 橙色 - 用于强调 */
  --success-color: #4caf50; /* 绿色 - 成功状态 */
  --warning-color: #ff5722; /* 红橙色 - 警告 */
  --error-color: #f44336; /* 红色 - 错误 */
  
  /* 中性色 */
  --gray-50: #fafafa;
  --gray-100: #f5f5f5;
  --gray-200: #eeeeee;
  --gray-300: #e0e0e0;
  --gray-400: #bdbdbd;
  --gray-500: #9e9e9e;
  --gray-600: #757575;
  --gray-700: #616161;
  --gray-800: #424242;
  --gray-900: #212121;
  
  /* 语义化颜色 */
  --background-primary: #ffffff;
  --background-secondary: #fafafa;
  --text-primary: #212121;
  --text-secondary: #757575;
  --border-color: #e0e0e0;
}
```

#### 2.1.2 深色模式
```css
[data-theme="dark"] {
  --background-primary: #121212;
  --background-secondary: #1e1e1e;
  --text-primary: #ffffff;
  --text-secondary: #aaaaaa;
  --border-color: #333333;
  
  /* 深色模式下的渐变调整 */
  --primary-gradient: linear-gradient(45deg, #ff6b6b 0%, #ee5a52 25%, #ff6b9d 50%, #c44569 75%, #f8b500 100%);
}
```

### 2.2 排版系统

#### 2.2.1 字体规范
```css
/* 字体家族 */
:root {
  --font-family-sans: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
  --font-family-mono: 'JetBrains Mono', 'Fira Code', Consolas, monospace;
  --font-family-chinese: 'PingFang SC', 'Hiragino Sans GB', 'Microsoft YaHei', sans-serif;
}

/* 字体大小系統 */
.typography {
  /* 标题系统 */
  --font-size-h1: 2.5rem;   /* 40px */
  --font-size-h2: 2rem;     /* 32px */
  --font-size-h3: 1.5rem;   /* 24px */
  --font-size-h4: 1.25rem;  /* 20px */
  --font-size-h5: 1.125rem; /* 18px */
  --font-size-h6: 1rem;     /* 16px */
  
  /* 正文系统 */
  --font-size-base: 1rem;      /* 16px */
  --font-size-large: 1.125rem; /* 18px */
  --font-size-small: 0.875rem; /* 14px */
  --font-size-xs: 0.75rem;     /* 12px */
  
  /* 行高系统 */
  --line-height-tight: 1.25;
  --line-height-base: 1.5;
  --line-height-relaxed: 1.75;
}
```

#### 2.2.2 文字样式类
```css
/* 标题样式 */
.heading-xl {
  font-size: var(--font-size-h1);
  font-weight: 700;
  line-height: var(--line-height-tight);
  background: var(--primary-gradient);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
}

.heading-lg {
  font-size: var(--font-size-h2);
  font-weight: 600;
  line-height: var(--line-height-tight);
  color: var(--text-primary);
}

/* 正文样式 */
.body-text {
  font-size: var(--font-size-base);
  line-height: var(--line-height-base);
  color: var(--text-primary);
}

.caption-text {
  font-size: var(--font-size-small);
  line-height: var(--line-height-base);
  color: var(--text-secondary);
}
```

### 2.3 间距系统

#### 2.3.1 空间单位
```css
:root {
  /* 基础单位 - 4px 系统 */
  --space-1: 0.25rem;  /* 4px */
  --space-2: 0.5rem;   /* 8px */
  --space-3: 0.75rem;  /* 12px */
  --space-4: 1rem;     /* 16px */
  --space-5: 1.25rem;  /* 20px */
  --space-6: 1.5rem;   /* 24px */
  --space-8: 2rem;     /* 32px */
  --space-10: 2.5rem;  /* 40px */
  --space-12: 3rem;    /* 48px */
  --space-16: 4rem;    /* 64px */
  --space-20: 5rem;    /* 80px */
}
```

#### 2.3.2 组件间距
```css
/* 组件内部间距 */
.component-padding {
  padding: var(--space-4); /* 16px */
}

.component-padding-lg {
  padding: var(--space-6); /* 24px */
}

/* 组件之间间距 */
.component-gap {
  gap: var(--space-4); /* 16px */
}

.section-gap {
  margin-bottom: var(--space-8); /* 32px */
}
```

## 3. 组件库设计

### 3.1 基础组件

#### 3.1.1 按钮组件
```css
/* 主要按钮 */
.btn-primary {
  background: var(--primary-gradient);
  color: white;
  border: none;
  border-radius: 25px;
  padding: 12px 24px;
  font-weight: 600;
  font-size: var(--font-size-base);
  cursor: pointer;
  transition: all 0.3s ease;
  box-shadow: 0 4px 15px rgba(233, 30, 99, 0.3);
}

.btn-primary:hover {
  transform: translateY(-2px);
  box-shadow: 0 8px 25px rgba(233, 30, 99, 0.4);
}

/* 次要按钮 */
.btn-secondary {
  background: transparent;
  color: var(--primary-color);
  border: 2px solid var(--primary-color);
  border-radius: 25px;
  padding: 10px 22px;
  font-weight: 600;
  transition: all 0.3s ease;
}

.btn-secondary:hover {
  background: var(--primary-color);
  color: white;
  transform: scale(1.05);
}

/* 图标按钮 */
.btn-icon {
  width: 48px;
  height: 48px;
  border-radius: 50%;
  border: none;
  background: var(--gray-100);
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  transition: all 0.3s ease;
}

.btn-icon:hover {
  background: var(--primary-color);
  color: white;
  transform: scale(1.1);
}
```

#### 3.1.2 卡片组件
```css
.card {
  background: var(--background-primary);
  border-radius: 16px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
  overflow: hidden;
  transition: all 0.3s ease;
}

.card:hover {
  transform: translateY(-4px);
  box-shadow: 0 12px 40px rgba(0, 0, 0, 0.15);
}

.card-header {
  padding: var(--space-6);
  border-bottom: 1px solid var(--border-color);
}

.card-body {
  padding: var(--space-6);
}

.card-footer {
  padding: var(--space-6);
  background: var(--background-secondary);
  border-top: 1px solid var(--border-color);
}

/* Instagram风格的渐变卡片 */
.card-gradient {
  background: var(--primary-gradient);
  color: white;
  position: relative;
  overflow: hidden;
}

.card-gradient::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: linear-gradient(135deg, rgba(255,255,255,0.1) 0%, rgba(255,255,255,0) 100%);
  pointer-events: none;
}
```

#### 3.1.3 输入组件
```css
.input-group {
  position: relative;
  margin-bottom: var(--space-4);
}

.input-field {
  width: 100%;
  padding: 16px 20px;
  border: 2px solid var(--border-color);
  border-radius: 12px;
  font-size: var(--font-size-base);
  transition: all 0.3s ease;
  background: var(--background-primary);
}

.input-field:focus {
  outline: none;
  border-color: var(--primary-color);
  box-shadow: 0 0 0 3px rgba(233, 30, 99, 0.1);
}

.input-label {
  position: absolute;
  top: 16px;
  left: 20px;
  color: var(--text-secondary);
  font-size: var(--font-size-base);
  transition: all 0.3s ease;
  pointer-events: none;
}

.input-field:focus + .input-label,
.input-field:not(:placeholder-shown) + .input-label {
  top: -8px;
  left: 16px;
  font-size: var(--font-size-small);
  color: var(--primary-color);
  background: var(--background-primary);
  padding: 0 4px;
}
```

### 3.2 专业组件

#### 3.2.1 视频捕获组件
```css
.video-capture-container {
  position: relative;
  background: var(--gray-900);
  border-radius: 20px;
  overflow: hidden;
  aspect-ratio: 4/3;
}

.video-preview {
  width: 100%;
  height: 100%;
  object-fit: cover;
  border-radius: 20px;
}

.video-overlay {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: linear-gradient(
    180deg,
    rgba(0,0,0,0.3) 0%,
    transparent 30%,
    transparent 70%,
    rgba(0,0,0,0.5) 100%
  );
  pointer-events: none;
}

.video-controls {
  position: absolute;
  bottom: 20px;
  left: 50%;
  transform: translateX(-50%);
  display: flex;
  gap: var(--space-4);
  z-index: 10;
}

.record-button {
  width: 64px;
  height: 64px;
  border-radius: 50%;
  border: 4px solid white;
  background: var(--error-color);
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  transition: all 0.3s ease;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.3);
}

.record-button.recording {
  background: var(--success-color);
  animation: pulse 2s infinite;
}

@keyframes pulse {
  0% { box-shadow: 0 0 0 0 rgba(244, 67, 54, 0.7); }
  70% { box-shadow: 0 0 0 10px rgba(244, 67, 54, 0); }
  100% { box-shadow: 0 0 0 0 rgba(244, 67, 54, 0); }
}
```

#### 3.2.2 翻译结果组件
```css
.translation-result {
  background: var(--background-primary);
  border-radius: 16px;
  padding: var(--space-6);
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
  margin-top: var(--space-4);
  animation: slideUp 0.5s ease-out;
}

@keyframes slideUp {
  from {
    opacity: 0;
    transform: translateY(20px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.result-text {
  font-size: 1.5rem;
  font-weight: 600;
  color: var(--text-primary);
  margin-bottom: var(--space-3);
  text-align: center;
}

.confidence-bar {
  width: 100%;
  height: 6px;
  background: var(--gray-200);
  border-radius: 3px;
  overflow: hidden;
  margin-bottom: var(--space-4);
}

.confidence-fill {
  height: 100%;
  background: var(--primary-gradient);
  border-radius: 3px;
  transition: width 0.5s ease;
}

.alternative-results {
  display: flex;
  flex-wrap: wrap;
  gap: var(--space-2);
  justify-content: center;
}

.alternative-chip {
  background: var(--gray-100);
  color: var(--text-secondary);
  padding: var(--space-2) var(--space-3);
  border-radius: 20px;
  font-size: var(--font-size-small);
  cursor: pointer;
  transition: all 0.3s ease;
}

.alternative-chip:hover {
  background: var(--primary-color);
  color: white;
  transform: scale(1.05);
}
```

#### 3.2.3 进度指示器
```css
.progress-ring {
  position: relative;
  width: 120px;
  height: 120px;
  margin: 0 auto;
}

.progress-ring-circle {
  fill: none;
  stroke: var(--gray-200);
  stroke-width: 8;
  r: 52;
  cx: 60;
  cy: 60;
}

.progress-ring-fill {
  fill: none;
  stroke: url(#progressGradient);
  stroke-width: 8;
  stroke-linecap: round;
  stroke-dasharray: 326.7;
  stroke-dashoffset: 326.7;
  transform-origin: 50% 50%;
  transform: rotate(-90deg);
  transition: stroke-dashoffset 0.6s ease;
}

.progress-text {
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  font-size: 1.25rem;
  font-weight: 700;
  color: var(--text-primary);
}

/* SVG渐变定义 */
.progress-gradient {
  stop-color: var(--primary-color);
}
```

## 4. 页面布局设计

### 4.1 整体布局结构

#### 4.1.1 主布局框架
```html
<!-- 主要布局结构 -->
<div class="app-container">
  <!-- 顶部导航 -->
  <header class="app-header">
    <nav class="main-navigation">
      <!-- 导航内容 -->
    </nav>
  </header>
  
  <!-- 主内容区 -->
  <main class="app-main">
    <div class="content-wrapper">
      <!-- 页面内容 -->
    </div>
  </main>
  
  <!-- 底部工具栏（移动端） -->
  <footer class="app-footer mobile-only">
    <!-- 移动端导航 -->
  </footer>
</div>
```

```css
.app-container {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
  background: var(--background-secondary);
}

.app-header {
  background: var(--background-primary);
  border-bottom: 1px solid var(--border-color);
  padding: var(--space-4) 0;
  position: sticky;
  top: 0;
  z-index: 100;
  backdrop-filter: blur(10px);
  background: rgba(255, 255, 255, 0.9);
}

.main-navigation {
  max-width: 1200px;
  margin: 0 auto;
  padding: 0 var(--space-4);
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.app-main {
  flex: 1;
  padding: var(--space-6) 0;
}

.content-wrapper {
  max-width: 1200px;
  margin: 0 auto;
  padding: 0 var(--space-4);
}
```

### 4.2 首页设计

#### 4.2.1 Hero区域
```css
.hero-section {
  text-align: center;
  padding: var(--space-16) 0;
  background: linear-gradient(
    135deg,
    rgba(233, 30, 99, 0.1) 0%,
    rgba(156, 39, 176, 0.1) 100%
  );
  border-radius: 24px;
  margin-bottom: var(--space-12);
}

.hero-title {
  font-size: 3.5rem;
  font-weight: 700;
  background: var(--primary-gradient);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  margin-bottom: var(--space-4);
  line-height: 1.2;
}

.hero-subtitle {
  font-size: 1.25rem;
  color: var(--text-secondary);
  margin-bottom: var(--space-8);
  max-width: 600px;
  margin-left: auto;
  margin-right: auto;
}

.hero-cta {
  display: flex;
  gap: var(--space-4);
  justify-content: center;
  flex-wrap: wrap;
}
```

#### 4.2.2 功能介绍卡片
```css
.features-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
  gap: var(--space-6);
  margin-bottom: var(--space-12);
}

.feature-card {
  background: var(--background-primary);
  border-radius: 20px;
  padding: var(--space-8);
  text-align: center;
  box-shadow: 0 8px 30px rgba(0, 0, 0, 0.08);
  transition: all 0.3s ease;
  position: relative;
  overflow: hidden;
}

.feature-card::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  height: 4px;
  background: var(--primary-gradient);
}

.feature-card:hover {
  transform: translateY(-8px);
  box-shadow: 0 20px 60px rgba(233, 30, 99, 0.15);
}

.feature-icon {
  width: 80px;
  height: 80px;
  margin: 0 auto var(--space-4);
  background: var(--primary-gradient);
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 2rem;
  color: white;
}

.feature-title {
  font-size: 1.5rem;
  font-weight: 600;
  margin-bottom: var(--space-3);
  color: var(--text-primary);
}

.feature-description {
  color: var(--text-secondary);
  line-height: 1.6;
}
```

### 4.3 翻译页面设计

#### 4.3.1 双栏布局
```css
.translate-layout {
  display: grid;
  grid-template-columns: 1fr 400px;
  gap: var(--space-8);
  min-height: calc(100vh - 200px);
}

.video-section {
  background: var(--background-primary);
  border-radius: 20px;
  padding: var(--space-6);
  box-shadow: 0 8px 30px rgba(0, 0, 0, 0.08);
  display: flex;
  flex-direction: column;
}

.results-sidebar {
  display: flex;
  flex-direction: column;
  gap: var(--space-4);
}

/* 移动端适配 */
@media (max-width: 768px) {
  .translate-layout {
    grid-template-columns: 1fr;
    gap: var(--space-4);
  }
  
  .results-sidebar {
    order: -1;
  }
}
```

#### 4.3.2 视频区域设计
```css
.video-container {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  min-height: 400px;
  background: linear-gradient(
    135deg,
    var(--gray-50) 0%,
    var(--gray-100) 100%
  );
  border-radius: 16px;
  position: relative;
  overflow: hidden;
}

.video-placeholder {
  text-align: center;
  color: var(--text-secondary);
}

.placeholder-icon {
  width: 120px;
  height: 120px;
  margin: 0 auto var(--space-4);
  background: var(--gray-200);
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 3rem;
  color: var(--gray-400);
}

.permission-prompt {
  background: var(--background-primary);
  padding: var(--space-6);
  border-radius: 16px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.1);
  text-align: center;
  max-width: 400px;
}
```

### 4.4 学习模式页面

#### 4.4.1 学习进度仪表板
```css
.learning-dashboard {
  background: var(--background-primary);
  border-radius: 20px;
  padding: var(--space-8);
  margin-bottom: var(--space-6);
  box-shadow: 0 8px 30px rgba(0, 0, 0, 0.08);
}

.dashboard-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: var(--space-6);
}

.progress-overview {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: var(--space-6);
}

.progress-card {
  text-align: center;
  padding: var(--space-4);
  background: linear-gradient(135deg, rgba(233, 30, 99, 0.1) 0%, rgba(156, 39, 176, 0.1) 100%);
  border-radius: 16px;
}

.progress-number {
  font-size: 2.5rem;
  font-weight: 700;
  background: var(--primary-gradient);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  display: block;
}

.progress-label {
  color: var(--text-secondary);
  font-size: var(--font-size-small);
  text-transform: uppercase;
  letter-spacing: 0.5px;
}
```

#### 4.4.2 词汇学习卡片
```css
.vocabulary-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
  gap: var(--space-4);
}

.vocabulary-card {
  background: var(--background-primary);
  border-radius: 16px;
  overflow: hidden;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
  transition: all 0.3s ease;
  cursor: pointer;
}

.vocabulary-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 12px 40px rgba(0, 0, 0, 0.15);
}

.vocab-preview {
  height: 200px;
  background: var(--gray-100);
  display: flex;
  align-items: center;
  justify-content: center;
  position: relative;
  overflow: hidden;
}

.vocab-video {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.vocab-info {
  padding: var(--space-4);
}

.vocab-word {
  font-size: 1.25rem;
  font-weight: 600;
  color: var(--text-primary);
  margin-bottom: var(--space-2);
}

.vocab-description {
  color: var(--text-secondary);
  font-size: var(--font-size-small);
  margin-bottom: var(--space-3);
}

.vocab-stats {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.difficulty-badge {
  padding: var(--space-1) var(--space-3);
  border-radius: 12px;
  font-size: var(--font-size-xs);
  font-weight: 600;
  text-transform: uppercase;
}

.difficulty-beginner {
  background: rgba(76, 175, 80, 0.1);
  color: var(--success-color);
}

.difficulty-intermediate {
  background: rgba(255, 152, 0, 0.1);
  color: var(--accent-color);
}

.difficulty-advanced {
  background: rgba(244, 67, 54, 0.1);
  color: var(--error-color);
}
```

## 5. 交互设计

### 5.1 动画系统

#### 5.1.1 全局动画变量
```css
:root {
  /* 动画时长 */
  --animation-fast: 0.2s;
  --animation-base: 0.3s;
  --animation-slow: 0.5s;
  --animation-slower: 0.8s;
  
  /* 缓动函数 */
  --ease-out-quart: cubic-bezier(0.25, 1, 0.5, 1);
  --ease-in-out-quart: cubic-bezier(0.77, 0, 0.175, 1);
  --ease-spring: cubic-bezier(0.68, -0.55, 0.265, 1.55);
}
```

#### 5.1.2 页面过渡动画
```css
/* 页面进入动画 */
@keyframes fadeInUp {
  from {
    opacity: 0;
    transform: translateY(30px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.page-enter {
  animation: fadeInUp var(--animation-base) var(--ease-out-quart);
}

/* 卡片悬停动画 */
.interactive-card {
  transition: all var(--animation-base) var(--ease-out-quart);
}

.interactive-card:hover {
  transform: translateY(-8px) scale(1.02);
  box-shadow: 0 20px 60px rgba(0, 0, 0, 0.15);
}

/* 按钮点击动画 */
.btn-animated {
  position: relative;
  overflow: hidden;
}

.btn-animated::after {
  content: '';
  position: absolute;
  top: 50%;
  left: 50%;
  width: 0;
  height: 0;
  background: rgba(255, 255, 255, 0.3);
  border-radius: 50%;
  transform: translate(-50%, -50%);
  transition: width var(--animation-fast), height var(--animation-fast);
}

.btn-animated:active::after {
  width: 300px;
  height: 300px;
}
```

#### 5.1.3 加载动画
```css
/* 脉冲加载动画 */
@keyframes pulse {
  0%, 100% {
    opacity: 1;
    transform: scale(1);
  }
  50% {
    opacity: 0.7;
    transform: scale(1.05);
  }
}

.loading-pulse {
  animation: pulse 2s infinite;
}

/* 骨架屏动画 */
@keyframes shimmer {
  0% {
    background-position: -468px 0;
  }
  100% {
    background-position: 468px 0;
  }
}

.skeleton {
  background: linear-gradient(90deg, var(--gray-200) 25%, var(--gray-100) 50%, var(--gray-200) 75%);
  background-size: 400% 100%;
  animation: shimmer 1.5s infinite;
}

/* 旋转加载器 */
@keyframes spin {
  0% { transform: rotate(0deg); }
  100% { transform: rotate(360deg); }
}

.spinner {
  width: 40px;
  height: 40px;
  border: 4px solid var(--gray-200);
  border-top: 4px solid var(--primary-color);
  border-radius: 50%;
  animation: spin 1s linear infinite;
}
```

### 5.2 微交互设计

#### 5.2.1 表单交互
```css
/* 输入框焦点效果 */
.input-enhanced {
  position: relative;
  background: var(--background-primary);
  border: 2px solid transparent;
  background-clip: padding-box;
  transition: all var(--animation-base);
}

.input-enhanced::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: var(--primary-gradient);
  border-radius: inherit;
  z-index: -1;
  opacity: 0;
  transition: opacity var(--animation-base);
}

.input-enhanced:focus::before {
  opacity: 1;
}

/* 复选框自定义样式 */
.checkbox-custom {
  position: relative;
  cursor: pointer;
}

.checkbox-custom input[type="checkbox"] {
  opacity: 0;
  position: absolute;
}

.checkbox-custom .checkmark {
  display: inline-block;
  width: 24px;
  height: 24px;
  border: 2px solid var(--border-color);
  border-radius: 6px;
  transition: all var(--animation-base);
  position: relative;
}

.checkbox-custom input:checked + .checkmark {
  background: var(--primary-gradient);
  border-color: transparent;
}

.checkbox-custom .checkmark::after {
  content: '✓';
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%) scale(0);
  color: white;
  font-weight: 700;
  transition: transform var(--animation-base) var(--ease-spring);
}

.checkbox-custom input:checked + .checkmark::after {
  transform: translate(-50%, -50%) scale(1);
}
```

#### 5.2.2 状态反馈
```css
/* 成功状态 */
.status-success {
  background: linear-gradient(135deg, rgba(76, 175, 80, 0.1) 0%, rgba(139, 195, 74, 0.1) 100%);
  border-left: 4px solid var(--success-color);
  color: var(--success-color);
}

/* 错误状态 */
.status-error {
  background: linear-gradient(135deg, rgba(244, 67, 54, 0.1) 0%, rgba(255, 87, 34, 0.1) 100%);
  border-left: 4px solid var(--error-color);
  color: var(--error-color);
}

/* 警告状态 */
.status-warning {
  background: linear-gradient(135deg, rgba(255, 152, 0, 0.1) 0%, rgba(255, 193, 7, 0.1) 100%);
  border-left: 4px solid var(--warning-color);
  color: var(--warning-color);
}

/* 通知消息动画 */
@keyframes slideInRight {
  from {
    transform: translateX(100%);
    opacity: 0;
  }
  to {
    transform: translateX(0);
    opacity: 1;
  }
}

.notification {
  animation: slideInRight var(--animation-base) var(--ease-out-quart);
}
```

## 6. 响应式设计

### 6.1 断点系统

#### 6.1.1 媒体查询断点
```css
:root {
  /* 断点定义 */
  --breakpoint-xs: 375px;
  --breakpoint-sm: 576px;
  --breakpoint-md: 768px;
  --breakpoint-lg: 992px;
  --breakpoint-xl: 1200px;
  --breakpoint-xxl: 1400px;
}

/* 媒体查询混合类 */
@media (max-width: 575.98px) {
  /* 超小屏幕样式 */
  .container {
    padding: 0 var(--space-3);
  }
  
  .hero-title {
    font-size: 2.5rem;
  }
  
  .translate-layout {
    grid-template-columns: 1fr;
  }
}

@media (min-width: 576px) and (max-width: 767.98px) {
  /* 小屏幕样式 */
  .features-grid {
    grid-template-columns: 1fr;
  }
}

@media (min-width: 768px) and (max-width: 991.98px) {
  /* 中等屏幕样式 */
  .translate-layout {
    grid-template-columns: 2fr 1fr;
  }
}

@media (min-width: 992px) {
  /* 大屏幕样式 */
  .container {
    max-width: 1200px;
  }
}
```

#### 6.1.2 响应式组件
```css
/* 响应式卡片网格 */
.responsive-grid {
  display: grid;
  gap: var(--space-4);
  grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
}

@media (max-width: 575.98px) {
  .responsive-grid {
    grid-template-columns: 1fr;
    gap: var(--space-3);
  }
}

/* 响应式导航 */
.main-nav {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

@media (max-width: 767.98px) {
  .main-nav {
    flex-direction: column;
    gap: var(--space-4);
  }
  
  .nav-links {
    display: none;
  }
  
  .mobile-menu-toggle {
    display: block;
  }
}

/* 响应式按钮 */
.btn-responsive {
  padding: 12px 24px;
  font-size: var(--font-size-base);
}

@media (max-width: 575.98px) {
  .btn-responsive {
    width: 100%;
    padding: 16px;
    font-size: var(--font-size-large);
  }
}
```

### 6.2 移动端优化

#### 6.2.1 触摸友好设计
```css
/* 触摸目标大小 */
.touch-target {
  min-height: 44px;
  min-width: 44px;
  display: flex;
  align-items: center;
  justify-content: center;
}

/* 手势支持 */
.swipeable {
  touch-action: pan-y;
  user-select: none;
}

/* 移动端间距调整 */
@media (max-width: 767.98px) {
  .mobile-spacing {
    padding: var(--space-4) var(--space-3);
  }
  
  .mobile-text-size {
    font-size: 1.125rem;
    line-height: 1.6;
  }
}

/* 安全区域适配 */
.safe-area-padding {
  padding-top: env(safe-area-inset-top);
  padding-bottom: env(safe-area-inset-bottom);
  padding-left: env(safe-area-inset-left);
  padding-right: env(safe-area-inset-right);
}
```

#### 6.2.2 移动端导航
```css
.mobile-bottom-nav {
  position: fixed;
  bottom: 0;
  left: 0;
  right: 0;
  background: var(--background-primary);
  border-top: 1px solid var(--border-color);
  padding: var(--space-2) 0;
  padding-bottom: calc(var(--space-2) + env(safe-area-inset-bottom));
  display: flex;
  justify-content: space-around;
  z-index: 100;
}

.nav-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: var(--space-1);
  padding: var(--space-2);
  border-radius: 12px;
  transition: all var(--animation-base);
  text-decoration: none;
  color: var(--text-secondary);
}

.nav-item.active {
  color: var(--primary-color);
  background: rgba(233, 30, 99, 0.1);
}

.nav-icon {
  font-size: 1.5rem;
}

.nav-label {
  font-size: var(--font-size-xs);
  font-weight: 500;
}
```

## 7. 无障碍设计

### 7.1 可访问性基础

#### 7.1.1 颜色对比度
```css
/* 高对比度模式 */
@media (prefers-contrast: high) {
  :root {
    --text-primary: #000000;
    --text-secondary: #333333;
    --border-color: #000000;
    --background-primary: #ffffff;
  }
  
  .btn-primary {
    background: #000000;
    color: #ffffff;
    border: 2px solid #000000;
  }
  
  .card {
    border: 2px solid #000000;
  }
}

/* 减少动画偏好 */
@media (prefers-reduced-motion: reduce) {
  * {
    animation-duration: 0.01ms !important;
    animation-iteration-count: 1 !important;
    transition-duration: 0.01ms !important;
  }
}
```

#### 7.1.2 焦点管理
```css
/* 键盘焦点样式 */
.focus-visible {
  outline: 3px solid var(--primary-color);
  outline-offset: 2px;
  box-shadow: 0 0 0 3px rgba(233, 30, 99, 0.3);
}

/* 跳过链接 */
.skip-link {
  position: absolute;
  top: -40px;
  left: 6px;
  background: var(--primary-color);
  color: white;
  padding: 8px;
  text-decoration: none;
  z-index: 1000;
  border-radius: 4px;
}

.skip-link:focus {
  top: 6px;
}

/* 屏幕阅读器专用文本 */
.sr-only {
  position: absolute;
  width: 1px;
  height: 1px;
  padding: 0;
  margin: -1px;
  overflow: hidden;
  clip: rect(0, 0, 0, 0);
  white-space: nowrap;
  border: 0;
}
```

#### 7.1.3 ARIA标签和语义化
```html
<!-- 语义化HTML结构示例 -->
<main role="main" aria-labelledby="main-title">
  <h1 id="main-title">手语翻译</h1>
  
  <section aria-labelledby="video-section-title">
    <h2 id="video-section-title">视频捕获</h2>
    <button 
      aria-label="开始录制手语视频"
      aria-describedby="record-help"
      class="record-button"
    >
      录制
    </button>
    <div id="record-help" class="sr-only">
      点击开始录制手语动作，再次点击停止录制
    </div>
  </section>
  
  <section aria-labelledby="results-title" aria-live="polite">
    <h2 id="results-title">翻译结果</h2>
    <div class="translation-result" role="status">
      <!-- 翻译结果会动态更新 -->
    </div>
  </section>
</main>
```

### 7.2 听障用户优化

#### 7.2.1 视觉反馈增强
```css
/* 强化视觉反馈 */
.visual-feedback {
  position: relative;
}

.visual-feedback::after {
  content: '';
  position: absolute;
  top: -4px;
  left: -4px;
  right: -4px;
  bottom: -4px;
  border: 2px solid var(--primary-color);
  border-radius: inherit;
  opacity: 0;
  animation: flashBorder 0.6s ease-in-out;
}

@keyframes flashBorder {
  0%, 100% { opacity: 0; }
  50% { opacity: 1; }
}

/* 状态指示器 */
.status-indicator {
  width: 12px;
  height: 12px;
  border-radius: 50%;
  display: inline-block;
  margin-right: var(--space-2);
}

.status-recording {
  background: var(--error-color);
  animation: pulse 1s infinite;
}

.status-processing {
  background: var(--warning-color);
  animation: spin 1s linear infinite;
}

.status-ready {
  background: var(--success-color);
}
```

#### 7.2.2 文字优化
```css
/* 易读字体设置 */
.readable-text {
  font-family: 'Inter', 'PingFang SC', sans-serif;
  font-size: 1.125rem;
  line-height: 1.7;
  letter-spacing: 0.025em;
  color: var(--text-primary);
}

/* 重要信息突出显示 */
.important-message {
  background: linear-gradient(135deg, rgba(33, 150, 243, 0.1) 0%, rgba(3, 169, 244, 0.1) 100%);
  border: 2px solid var(--secondary-color);
  border-radius: 12px;
  padding: var(--space-4);
  font-weight: 600;
}

/* 错误信息清晰展示 */
.error-message {
  background: rgba(244, 67, 54, 0.1);
  border: 2px solid var(--error-color);
  border-radius: 12px;
  padding: var(--space-4);
  color: var(--error-color);
  font-weight: 600;
  display: flex;
  align-items: center;
  gap: var(--space-3);
}

.error-icon {
  font-size: 1.5rem;
  flex-shrink: 0;
}
```

## 8. 用户流程设计

### 8.1 首次使用流程

#### 8.1.1 引导页面设计
```css
.onboarding-container {
  display: flex;
  align-items: center;
  justify-content: center;
  min-height: 100vh;
  background: var(--primary-gradient);
  color: white;
}

.onboarding-card {
  background: white;
  border-radius: 24px;
  padding: var(--space-8);
  max-width: 480px;
  width: 90vw;
  text-align: center;
  box-shadow: 0 20px 60px rgba(0, 0, 0, 0.2);
}

.onboarding-step {
  opacity: 0;
  transform: translateX(50px);
  transition: all var(--animation-base) var(--ease-out-quart);
}

.onboarding-step.active {
  opacity: 1;
  transform: translateX(0);
}

.step-illustration {
  width: 200px;
  height: 200px;
  margin: 0 auto var(--space-4);
  background: var(--gray-100);
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 4rem;
  color: var(--primary-color);
}

.step-title {
  font-size: 1.5rem;
  font-weight: 700;
  color: var(--text-primary);
  margin-bottom: var(--space-3);
}

.step-description {
  color: var(--text-secondary);
  line-height: 1.6;
  margin-bottom: var(--space-6);
}

.step-navigation {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.progress-dots {
  display: flex;
  gap: var(--space-2);
}

.progress-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: var(--gray-300);
  transition: all var(--animation-base);
}

.progress-dot.active {
  background: var(--primary-color);
  transform: scale(1.25);
}
```

#### 8.1.2 权限请求界面
```css
.permission-modal {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.5);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
  backdrop-filter: blur(10px);
}

.permission-dialog {
  background: var(--background-primary);
  border-radius: 20px;
  padding: var(--space-8);
  max-width: 480px;
  width: 90vw;
  text-align: center;
  box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3);
  animation: scaleIn var(--animation-base) var(--ease-spring);
}

@keyframes scaleIn {
  from {
    opacity: 0;
    transform: scale(0.8);
  }
  to {
    opacity: 1;
    transform: scale(1);
  }
}

.permission-icon {
  width: 80px;
  height: 80px;
  margin: 0 auto var(--space-4);
  background: var(--primary-gradient);
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 2rem;
  color: white;
}

.permission-title {
  font-size: 1.5rem;
  font-weight: 700;
  margin-bottom: var(--space-3);
  color: var(--text-primary);
}

.permission-description {
  color: var(--text-secondary);
  line-height: 1.6;
  margin-bottom: var(--space-6);
}

.permission-actions {
  display: flex;
  gap: var(--space-3);
  justify-content: center;
}
```

### 8.2 主要操作流程

#### 8.2.1 翻译流程界面状态
```css
/* 准备状态 */
.state-ready {
  border: 2px dashed var(--border-color);
  background: var(--gray-50);
}

.state-ready .status-text {
  color: var(--text-secondary);
}

/* 录制状态 */
.state-recording {
  border: 2px solid var(--error-color);
  background: rgba(244, 67, 54, 0.05);
  position: relative;
  overflow: hidden;
}

.state-recording::before {
  content: '';
  position: absolute;
  top: 0;
  left: -100%;
  width: 100%;
  height: 100%;
  background: linear-gradient(90deg, transparent, rgba(244, 67, 54, 0.1), transparent);
  animation: shimmer 2s infinite;
}

/* 处理状态 */
.state-processing {
  border: 2px solid var(--warning-color);
  background: rgba(255, 152, 0, 0.05);
}

.processing-indicator {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: var(--space-3);
  padding: var(--space-4);
}

.processing-spinner {
  width: 24px;
  height: 24px;
  border: 3px solid var(--gray-200);
  border-top: 3px solid var(--warning-color);
  border-radius: 50%;
  animation: spin 1s linear infinite;
}

/* 完成状态 */
.state-complete {
  border: 2px solid var(--success-color);
  background: rgba(76, 175, 80, 0.05);
}

.success-indicator {
  color: var(--success-color);
  font-size: 2rem;
  animation: bounceIn var(--animation-base) var(--ease-spring);
}

@keyframes bounceIn {
  0% {
    opacity: 0;
    transform: scale(0.3);
  }
  50% {
    opacity: 1;
    transform: scale(1.1);
  }
  100% {
    opacity: 1;
    transform: scale(1);
  }
}
```

## 9. 主题系统

### 9.1 多主题支持

#### 9.1.1 主题切换系统
```css
/* 浅色主题 */
[data-theme="light"] {
  --background-primary: #ffffff;
  --background-secondary: #fafafa;
  --text-primary: #212121;
  --text-secondary: #757575;
  --border-color: #e0e0e0;
  --shadow-color: rgba(0, 0, 0, 0.1);
}

/* 深色主题 */
[data-theme="dark"] {
  --background-primary: #1e1e1e;
  --background-secondary: #121212;
  --text-primary: #ffffff;
  --text-secondary: #aaaaaa;
  --border-color: #333333;
  --shadow-color: rgba(0, 0, 0, 0.3);
  
  /* 深色模式下的渐变调整 */
  --primary-gradient: linear-gradient(135deg, #ff6b6b 0%, #ee5a52 25%, #ff6b9d 50%, #c44569 75%, #f8b500 100%);
}

/* 高对比度主题 */
[data-theme="high-contrast"] {
  --background-primary: #ffffff;
  --background-secondary: #ffffff;
  --text-primary: #000000;
  --text-secondary: #000000;
  --border-color: #000000;
  --primary-color: #000000;
  --error-color: #000000;
  --success-color: #000000;
  --warning-color: #000000;
}

/* 自动主题适应 */
@media (prefers-color-scheme: dark) {
  :root {
    --background-primary: #1e1e1e;
    --background-secondary: #121212;
    --text-primary: #ffffff;
    --text-secondary: #aaaaaa;
    --border-color: #333333;
  }
}
```

#### 9.1.2 主题切换组件
```css
.theme-switcher {
  display: flex;
  background: var(--gray-100);
  border-radius: 24px;
  padding: 4px;
  position: relative;
}

.theme-option {
  padding: 8px 16px;
  border-radius: 20px;
  border: none;
  background: transparent;
  color: var(--text-secondary);
  cursor: pointer;
  transition: all var(--animation-base);
  position: relative;
  z-index: 2;
}

.theme-option.active {
  color: var(--text-primary);
}

.theme-indicator {
  position: absolute;
  background: var(--background-primary);
  border-radius: 20px;
  box-shadow: 0 2px 8px var(--shadow-color);
  transition: all var(--animation-base) var(--ease-out-quart);
  z-index: 1;
}
```

### 9.2 个性化定制

#### 9.2.1 颜色主题变体
```css
/* 蓝色主题 */
[data-accent="blue"] {
  --primary-color: #2196f3;
  --primary-gradient: linear-gradient(135deg, #42a5f5 0%, #1976d2 100%);
}

/* 绿色主题 */
[data-accent="green"] {
  --primary-color: #4caf50;
  --primary-gradient: linear-gradient(135deg, #66bb6a 0%, #2e7d32 100%);
}

/* 紫色主题 */
[data-accent="purple"] {
  --primary-color: #9c27b0;
  --primary-gradient: linear-gradient(135deg, #ba68c8 0%, #6a1b9a 100%);
}

/* 橙色主题 */
[data-accent="orange"] {
  --primary-color: #ff9800;
  --primary-gradient: linear-gradient(135deg, #ffb74d 0%, #f57c00 100%);
}
```

#### 9.2.2 字体大小调节
```css
/* 字体大小等级 */
[data-font-size="small"] {
  --font-size-base: 0.875rem;
  --font-size-h1: 2rem;
  --font-size-h2: 1.75rem;
  --font-size-h3: 1.25rem;
}

[data-font-size="large"] {
  --font-size-base: 1.125rem;
  --font-size-h1: 3rem;
  --font-size-h2: 2.5rem;
  --font-size-h3: 1.75rem;
}

[data-font-size="extra-large"] {
  --font-size-base: 1.25rem;
  --font-size-h1: 3.5rem;
  --font-size-h2: 3rem;
  --font-size-h3: 2rem;
}
```

## 10. 设计资源

### 10.1 图标系统

#### 10.1.1 图标库选择
```css
/* 使用Heroicons或Feather Icons */
.icon {
  width: 24px;
  height: 24px;
  display: inline-block;
  vertical-align: middle;
}

.icon-sm { width: 16px; height: 16px; }
.icon-lg { width: 32px; height: 32px; }
.icon-xl { width: 48px; height: 48px; }

/* 图标颜色变体 */
.icon-primary { color: var(--primary-color); }
.icon-secondary { color: var(--text-secondary); }
.icon-success { color: var(--success-color); }
.icon-warning { color: var(--warning-color); }
.icon-error { color: var(--error-color); }
```

#### 10.1.2 自定义图标
```css
/* 手语相关图标 */
.icon-sign-language {
  background-image: url("data:image/svg+xml,%3Csvg xmlns='...'%3E");
  background-size: contain;
  background-repeat: no-repeat;
  background-position: center;
}

/* 摄像头图标 */
.icon-camera {
  background-image: url("data:image/svg+xml,%3Csvg xmlns='...'%3E");
}

/* 翻译图标 */
.icon-translate {
  background-image: url("data:image/svg+xml,%3Csvg xmlns='...'%3E");
}
```

### 10.2 插画和图像

#### 10.2.1 占位图设计
```css
.placeholder-image {
  background: linear-gradient(135deg, var(--gray-100) 0%, var(--gray-200) 100%);
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: var(--gray-400);
  font-size: 2rem;
  aspect-ratio: 16/9;
}

.avatar-placeholder {
  width: 48px;
  height: 48px;
  border-radius: 50%;
  background: var(--primary-gradient);
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
  font-weight: 700;
  font-size: 1.25rem;
}
```

#### 10.2.2 图像优化
```css
/* 响应式图像 */
.responsive-image {
  max-width: 100%;
  height: auto;
  border-radius: 12px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.1);
}

/* 懒加载图像 */
.lazy-image {
  background: var(--gray-100);
  background-image: linear-gradient(45deg, transparent 30%, rgba(255,255,255,0.5) 50%, transparent 70%);
  background-size: 200% 100%;
  animation: shimmer 1.5s infinite;
}

.lazy-image.loaded {
  animation: none;
  background: none;
}
```

---

## 设计规范总结

### 设计原则重点
1. **包容性优先**: 考虑听障用户的特殊需求
2. **Instagram风格**: 现代、简洁、渐变、圆角
3. **响应式设计**: 移动端优先的设计策略
4. **无障碍支持**: 完整的a11y支持
5. **性能优化**: 动画和交互的性能考虑

### 核心组件清单
- [x] 按钮系统 (主要/次要/图标按钮)
- [x] 卡片组件 (基础/渐变卡片)
- [x] 输入组件 (表单控件)
- [x] 视频捕获组件
- [x] 翻译结果展示
- [x] 进度指示器
- [x] 导航系统 (桌面/移动端)
- [x] 模态对话框
- [x] 通知系统

### 下一步实施建议
1. 创建组件库原型 (Figma/Sketch)
2. 建立设计系统文档
3. 前端框架集成 (Vue3 + TailwindCSS)
4. 可访问性测试
5. 多设备适配测试
6. 用户体验测试

---

*文档版本: v1.0*
*创建时间: 2025年1月31日*
*设计师: SignLang Live 设计团队*