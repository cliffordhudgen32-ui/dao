import express from 'express';
import cors from 'cors';
import helmet from 'helmet';
import rateLimit from 'express-rate-limit';
import dotenv from 'dotenv';
import { fileURLToPath } from 'url';
import { dirname, join } from 'path';
import { createLogger } from './logger.js';
import { authMiddleware } from './auth.js';
import { handleProxy } from './proxy.js';

dotenv.config();

const __filename = fileURLToPath(import.meta.url);
const __dirname = dirname(__filename);

const app = express();
const PORT = process.env.PORT || 3000;
const logger = createLogger();

// 中间件
app.use(helmet({
  contentSecurityPolicy: false,
  crossOriginEmbedderPolicy: false
}));
app.use(cors());
app.use(express.json({ limit: '50mb' }));

// 静态文件
app.use(express.static(join(__dirname, '../public')));

// 速率限制
const limiter = rateLimit({
  windowMs: 15 * 60 * 1000, // 15分钟
  max: 100, // 每个IP最多100个请求
  message: { error: '请求过于频繁，请稍后再试' }
});
app.use('/api/', limiter);

// 请求日志
app.use((req, res, next) => {
  const start = Date.now();
  res.on('finish', () => {
    const duration = Date.now() - start;
    logger.info(`${req.method} ${req.path} ${res.statusCode} ${duration}ms`);
  });
  next();
});

// 健康检查
app.get('/health', (req, res) => {
  res.json({ status: 'ok', timestamp: new Date().toISOString() });
});

// API路由
app.post('/api/v1/chat/completions', authMiddleware, handleProxy('openai'));
app.post('/api/v1/messages', authMiddleware, handleProxy('claude'));
app.post('/api/v1/gemini', authMiddleware, handleProxy('gemini'));

// 获取支持的模型列表
app.get('/api/v1/models', authMiddleware, (req, res) => {
  res.json({
    models: [
      { id: 'gpt-4', provider: 'openai', name: 'GPT-4' },
      { id: 'gpt-4-turbo', provider: 'openai', name: 'GPT-4 Turbo' },
      { id: 'gpt-3.5-turbo', provider: 'openai', name: 'GPT-3.5 Turbo' },
      { id: 'claude-3-opus-20240229', provider: 'claude', name: 'Claude 3 Opus' },
      { id: 'claude-3-sonnet-20240229', provider: 'claude', name: 'Claude 3 Sonnet' },
      { id: 'claude-3-haiku-20240229', provider: 'claude', name: 'Claude 3 Haiku' },
      { id: 'gemini-pro', provider: 'gemini', name: 'Gemini Pro' }
    ]
  });
});

// 错误处理
app.use((err, req, res, next) => {
  logger.error(err.stack);
  res.status(500).json({ error: '服务器内部错误' });
});

// 启动服务器
app.listen(PORT, () => {
  logger.info(`🚀 AI Token Proxy 运行在端口 ${PORT}`);
  logger.info(`📖 健康检查: http://localhost:${PORT}/health`);
  logger.info(`🔑 API密钥: ${process.env.API_KEY || '未设置'}`);
});

export default app;
