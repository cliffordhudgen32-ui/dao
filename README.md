# DocMind AI — 多 Agent 智能文档知识库问答与自动总结系统

基于多智能体协作架构的文档知识库系统展示页面，演示了文档解析、知识图谱构建、智能问答与自动摘要生成的完整 AI 处理链路。

## 系统架构

系统采用 **5 个专业 Agent + 1 个路由调度 Agent** 的协作架构：

| Agent | 职责 | 核心能力 |
|-------|------|----------|
| **Parser Agent** | 文档解析 | 100+ 格式智能解析、OCR 识别、表格提取、元数据标注 |
| **KG Agent** | 知识图谱 | 实体关系抽取、语义关联构建、向量化索引存储 |
| **Q&A Agent** | 智能问答 | RAG 检索增强生成、多轮对话、答案源追溯 |
| **Summary Agent** | 自动总结 | 全文总结、分段摘要、要点提取、对比分析 |
| **Verify Agent** | 质量校验 | 事实一致性检查、幻觉过滤、置信度评分 |

## 功能特性

- **多模态理解** — 支持文本、表格、图片、公式等多种内容形式
- **深度语义检索** — 基于向量嵌入的语义级搜索
- **可解释性** — 每个答案附带引用来源与置信度评分
- **实时更新** — 文档变更时自动重新解析与索引
- **高度可扩展** — 插件化 Agent 架构，可灵活添加新智能体
- **企业级安全** — 支持私有化部署、数据加密与访问控制

## 在线查看

```bash
# 启动本地服务
python -m http.server 8080
# 访问 http://localhost:8080/agent-system.html
```

或直接访问在线演示：[GitHub Pages](https://cliffordhudgen32-ui.github.io/dao/agent-system.html)

## 交互演示

页面内置了以下交互功能：

- **智能问答 Demo** — 点击建议问题或输入自定义问题，模拟多 Agent 协作回答，包含来源引用和置信度
- **自动总结 Demo** — 切换摘要模式（全文总结/分段摘要/要点提取/对比分析），调整长度风格
- **Agent 架构图** — 可视化展示各 Agent 之间的协作关系
- **工作流程动画** — 展示从文档上传到质量校验的完整处理链路

## 技术栈

- 纯前端实现（HTML5 + CSS3 + Vanilla JS）
- Canvas 粒子网络背景动画
- CSS Grid / Flexbox 响应式布局
- CSS 自定义属性主题系统
- Intersection Observer 滚动动画
- 无外部依赖

## 项目结构

```
├── agent-system.html        # 多 Agent 系统展示主页面
├── css/
│   ├── agent-system.css     # Agent 系统样式
│   └── style.css            # 荔枝页面样式
├── js/
│   └── agent-system.js      # Agent 系统交互逻辑
├── index.html               # 荔枝物语宣传页面
└── pomodoro.py              # 番茄钟桌面应用
```

## 其他项目

### 荔枝物语 — 荔枝文化宣传页面

清新自然风格的荔枝宣传网站，包含品种介绍、美图欣赏、文化故事等板块。

```bash
# 访问 http://localhost:8080/index.html
```

### 番茄钟桌面应用

基于 Python + tkinter 的桌面效率工具，支持专注/休息模式切换和任务管理。

```bash
python pomodoro.py
```

## License

MIT
