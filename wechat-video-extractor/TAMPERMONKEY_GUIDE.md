#   油猴脚本安装指南（最简单的方法）

##   第一步：安装Tampermonkey插件

### Chrome浏览器
1. 打开 Chrome 网上应用店
2. 搜索 **Tampermonkey**
3. 点击 **添加到 Chrome**
4. 确认安装

### Edge浏览器
1. 打开 Edge 加载项
2. 搜索 **Tampermonkey**
3. 点击 **获取**
4. 确认安装

### 直接安装链接
- Chrome: https://chrome.google.com/webstore/detail/tampermonkey/dhdgffkkebhmkfjojejmpbldmpobfkfo
- Edge: https://microsoftedge.microsoft.com/addons/detail/tampermonkey/iikmkjmpaadaobahmlepeloendndfphd

---

##   第二步：安装视频下载脚本

### 方法一：直接安装（推荐）

1. 点击浏览器右上角的 **Tampermonkey图标**
2. 选择 **添加新脚本**
3. **删除**编辑器中的所有内容
4. **复制粘贴**下面的代码：

```javascript
// ==UserScript==
// @name         微信视频号视频下载助手
// @namespace    http://tampermonkey.net/
// @version      1.0
// @description  在微信视频号页面添加一键下载按钮
// @match        https://weixin.qq.com/sph/*
// @match        https://channels.weixin.qq.com/*
// @grant        GM_xmlhttpRequest
// @grant        GM_addStyle
// @connect      *
// @run-at       document-idle
// ==/UserScript==

(function() {
    'use strict';
    // ... 完整代码见 tampermonkey-script.js
})();
```

5. 按 **Ctrl + S** 保存

### 方法二：从文件安装

1. 打开 Tampermonkey 面板
2. 点击 **实用工具** 标签
3. 在 **从URL安装** 中输入：
   ```
   file:///D:/firstCC/wechat-video-extractor/tampermonkey-script.js
   ```
4. 点击 **安装**

---

##   第三步：使用方法

### 1. 打开视频号页面

在电脑浏览器中打开任意视频号视频，例如：
```
https://weixin.qq.com/sph/AOiJnolekv
```

### 2. 播放视频

正常播放视频，脚本会自动检测视频URL

### 3. 点击下载按钮

页面右下角会出现绿色的 **「下载视频」** 按钮：

```
┌─────────────────────┐
│                     │
│      视频播放区域    │
│                     │
│                     │
│              ┌──────┴──────┐
│              │  下载视频    │  ← 点击这个按钮
│              └─────────────┘
└─────────────────────┘
```

### 4. 选择视频下载

点击按钮后会弹出面板，显示检测到的视频列表：

```
┌─────────────────────────┐
│ ✕                       │
│   找到的视频             │
├─────────────────────────┤
│ 视频 1        [下载]    │
│ 视频 2        [下载]    │
└─────────────────────────┘
```

点击 **「下载」** 按钮即可保存视频！

---

## ❓ 常见问题

### Q: 没有出现下载按钮？

**检查：**
1. Tampermonkey是否已启用（图标应为彩色）
2. 脚本是否已启用（Tampermonkey面板中显示绿色开关）
3. 页面是否是视频号页面

### Q: 点击下载没反应？

**尝试：**
1. 刷新页面重新加载
2. 先播放视频再点击下载
3. 检查浏览器是否阻止了弹窗

### Q: 下载的视频无法播放？

**可能原因：**
- 视频格式特殊
- 下载不完整

**解决：** 使用 VLC 播放器打开

---

##   脚本功能

- ✅ 自动检测视频URL
- ✅ 页面右下角显示下载按钮
- ✅ 一键下载视频
- ✅ 支持多个视频
- ✅ 支持SPA页面（自动适应页面切换）

---

## ⚠️ 注意事项

1. 仅供学习研究使用
2. 请遵守相关法律法规
3. 请尊重视频创作者的版权

---

##   卸载脚本

1. 点击 Tampermonkey 图标
2. 找到「微信视频号视频下载助手」
3. 点击开关关闭，或点击删除
