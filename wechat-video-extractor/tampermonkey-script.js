// ==UserScript==
// @name         微信视频号视频下载助手
// @namespace    http://tampermonkey.net/
// @version      1.0
// @description  在微信视频号页面添加一键下载按钮
// @author       You
// @match        https://weixin.qq.com/sph/*
// @match        https://channels.weixin.qq.com/*
// @match        https://findervideo.qq.com/*
// @grant        GM_xmlhttpRequest
// @grant        GM_addStyle
// @connect      *
// @run-at       document-idle
// ==/UserScript==

(function() {
    'use strict';

    // 添加样式
    GM_addStyle(`
        .video-download-btn {
            position: fixed;
            bottom: 20px;
            right: 20px;
            z-index: 99999;
            background: linear-gradient(135deg, #07c160 0%, #06ad56 100%);
            color: white;
            border: none;
            border-radius: 50px;
            padding: 12px 24px;
            font-size: 14px;
            font-weight: 600;
            cursor: pointer;
            box-shadow: 0 4px 15px rgba(7, 193, 96, 0.4);
            display: flex;
            align-items: center;
            gap: 8px;
            transition: all 0.3s ease;
        }

        .video-download-btn:hover {
            transform: translateY(-2px);
            box-shadow: 0 6px 20px rgba(7, 193, 96, 0.5);
        }

        .video-download-btn:active {
            transform: translateY(0);
        }

        .video-download-btn.downloading {
            background: #999;
            cursor: wait;
        }

        .video-download-btn svg {
            width: 18px;
            height: 18px;
        }

        .video-download-panel {
            position: fixed;
            bottom: 80px;
            right: 20px;
            z-index: 99998;
            background: white;
            border-radius: 12px;
            padding: 16px;
            box-shadow: 0 4px 20px rgba(0,0,0,0.15);
            max-width: 320px;
            display: none;
        }

        .video-download-panel.show {
            display: block;
        }

        .video-download-panel h3 {
            margin: 0 0 12px 0;
            font-size: 14px;
            color: #333;
        }

        .video-download-panel .video-list {
            max-height: 200px;
            overflow-y: auto;
        }

        .video-download-panel .video-item {
            display: flex;
            align-items: center;
            justify-content: space-between;
            padding: 8px;
            background: #f5f5f5;
            border-radius: 8px;
            margin-bottom: 8px;
        }

        .video-download-panel .video-item:last-child {
            margin-bottom: 0;
        }

        .video-download-panel .video-name {
            font-size: 12px;
            color: #666;
            flex: 1;
            overflow: hidden;
            text-overflow: ellipsis;
            white-space: nowrap;
            margin-right: 8px;
        }

        .video-download-panel .video-download-single {
            background: #07c160;
            color: white;
            border: none;
            border-radius: 6px;
            padding: 6px 12px;
            font-size: 12px;
            cursor: pointer;
        }

        .video-download-panel .close-btn {
            position: absolute;
            top: 8px;
            right: 8px;
            background: none;
            border: none;
            font-size: 18px;
            cursor: pointer;
            color: #999;
        }

        .video-download-panel .tip {
            font-size: 11px;
            color: #999;
            margin-top: 8px;
        }
    `);

    // 视频URL列表
    let videoUrls = [];
    let panel = null;
    let btn = null;

    // 创建下载按钮
    function createDownloadButton() {
        if (btn) return;

        btn = document.createElement('button');
        btn.className = 'video-download-btn';
        btn.innerHTML = `
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"></path>
                <polyline points="7 10 12 15 17 10"></polyline>
                <line x1="12" y1="15" x2="12" y2="3"></line>
            </svg>
            下载视频
        `;
        btn.onclick = togglePanel;
        document.body.appendChild(btn);
    }

    // 创建面板
    function createPanel() {
        if (panel) return;

        panel = document.createElement('div');
        panel.className = 'video-download-panel';
        panel.innerHTML = `
            <button class="close-btn">&times;</button>
            <h3>  找到的视频</h3>
            <div class="video-list" id="videoList">
                <div style="text-align: center; color: #999; padding: 20px; font-size: 12px;">
                    正在检测视频...
                </div>
            </div>
            <div class="tip">提示：点击下载按钮保存视频到本地</div>
        `;
        panel.querySelector('.close-btn').onclick = () => panel.classList.remove('show');
        document.body.appendChild(panel);
    }

    // 切换面板
    function togglePanel() {
        if (!panel) createPanel();
        panel.classList.toggle('show');
        updateVideoList();
    }

    // 更新视频列表
    function updateVideoList() {
        const list = document.getElementById('videoList');
        if (!list) return;

        if (videoUrls.length === 0) {
            list.innerHTML = `
                <div style="text-align: center; color: #999; padding: 20px; font-size: 12px;">
                    暂未检测到视频<br>请先播放视频
                </div>
            `;
            return;
        }

        list.innerHTML = videoUrls.map((url, index) => `
            <div class="video-item">
                <span class="video-name">视频 ${index + 1}</span>
                <button class="video-download-single" onclick="window.__downloadVideo('${url}', '视频_${index + 1}')">
                    下载
                </button>
            </div>
        `).join('');
    }

    // 下载视频
    window.__downloadVideo = function(url, name) {
        GM_xmlhttpRequest({
            method: 'GET',
            url: url,
            responseType: 'blob',
            onload: function(response) {
                const blob = response.response;
                const blobUrl = URL.createObjectURL(blob);
                const a = document.createElement('a');
                a.href = blobUrl;
                a.download = name + '.mp4';
                document.body.appendChild(a);
                a.click();
                document.body.removeChild(a);
                URL.revokeObjectURL(blobUrl);
            },
            onerror: function(error) {
                console.error('下载失败:', error);
                // 备用方案：新窗口打开
                window.open(url, '_blank');
            }
        });
    };

    // 拦截网络请求
    const originalXHR = window.XMLHttpRequest;
    const originalFetch = window.fetch;

    // 拦截XHR
    window.XMLHttpRequest = function() {
        const xhr = new originalXHR();
        const originalOpen = xhr.open;
        const originalSend = xhr.send;

        xhr.open = function(method, url) {
            this._url = url;
            return originalOpen.apply(this, arguments);
        };

        xhr.send = function() {
            this.addEventListener('load', function() {
                if (this._url && (
                    this._url.includes('.mp4') ||
                    this._url.includes('.m3u8') ||
                    this._url.includes('video') ||
                    this._url.includes('play')
                )) {
                    try {
                        const response = this.responseText;
                        // 尝试从响应中提取视频URL
                        const urlMatches = response.match(/https?:\/\/[^\s"']+\.mp4[^\s"']*/g);
                        if (urlMatches) {
                            urlMatches.forEach(url => {
                                if (!videoUrls.includes(url)) {
                                    videoUrls.push(url);
                                    updateVideoList();
                                    showNotification('发现视频URL！');
                                }
                            });
                        }
                    } catch (e) {}
                }
            });
            return originalSend.apply(this, arguments);
        };

        return xhr;
    };

    // 拦截Fetch
    window.fetch = function() {
        return originalFetch.apply(this, arguments).then(response => {
            const url = response.url;
            if (url && (
                url.includes('.mp4') ||
                url.includes('.m3u8') ||
                url.includes('video')
            )) {
                if (!videoUrls.includes(url)) {
                    videoUrls.push(url);
                    updateVideoList();
                    showNotification('发现视频URL！');
                }
            }
            return response;
        });
    };

    // 监听video元素
    function observeVideos() {
        // 查找现有的video元素
        const videos = document.querySelectorAll('video');
        videos.forEach(video => {
            if (video.src && !videoUrls.includes(video.src)) {
                videoUrls.push(video.src);
                updateVideoList();
            }
        });

        // 监听新增的video元素
        const observer = new MutationObserver(mutations => {
            mutations.forEach(mutation => {
                mutation.addedNodes.forEach(node => {
                    if (node.tagName === 'VIDEO') {
                        if (node.src && !videoUrls.includes(node.src)) {
                            videoUrls.push(node.src);
                            updateVideoList();
                            showNotification('发现视频！');
                        }
                    }
                    // 查找子元素中的video
                    if (node.querySelectorAll) {
                        node.querySelectorAll('video').forEach(video => {
                            if (video.src && !videoUrls.includes(video.src)) {
                                videoUrls.push(video.src);
                                updateVideoList();
                            }
                        });
                    }
                });
            });
        });

        observer.observe(document.body, {
            childList: true,
            subtree: true
        });
    }

    // 显示通知
    function showNotification(message) {
        const notification = document.createElement('div');
        notification.style.cssText = `
            position: fixed;
            top: 20px;
            left: 50%;
            transform: translateX(-50%);
            background: #07c160;
            color: white;
            padding: 12px 24px;
            border-radius: 8px;
            font-size: 14px;
            z-index: 99999;
            box-shadow: 0 4px 15px rgba(0,0,0,0.2);
        `;
        notification.textContent = message;
        document.body.appendChild(notification);
        setTimeout(() => notification.remove(), 3000);
    }

    // 监听页面变化（SPA）
    let lastUrl = location.href;
    const urlObserver = new MutationObserver(() => {
        if (location.href !== lastUrl) {
            lastUrl = location.href;
            videoUrls = [];
            setTimeout(() => {
                observeVideos();
            }, 2000);
        }
    });

    urlObserver.observe(document, { subtree: true, childList: true });

    // 初始化
    function init() {
        createDownloadButton();
        createPanel();
        observeVideos();
        console.log('[视频下载助手] 已加载');
    }

    // 等待页面加载
    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', init);
    } else {
        init();
    }

    // 定期扫描视频
    setInterval(() => {
        const videos = document.querySelectorAll('video');
        videos.forEach(video => {
            if (video.src && !videoUrls.includes(video.src)) {
                videoUrls.push(video.src);
                updateVideoList();
            }
            // 检查source子元素
            video.querySelectorAll('source').forEach(source => {
                if (source.src && !videoUrls.includes(source.src)) {
                    videoUrls.push(source.src);
                    updateVideoList();
                }
            });
        });
    }, 2000);

})();
