import { createLogger } from './logger.js';

const logger = createLogger();

export function authMiddleware(req, res, next) {
  const authHeader = req.headers.authorization;

  if (!authHeader) {
    logger.warn('缺少Authorization头');
    return res.status(401).json({
      error: {
        message: '缺少API密钥',
        type: 'authentication_error',
        code: 401
      }
    });
  }

  const token = authHeader.replace(/^Bearer\s+/i, '');

  if (token !== process.env.API_KEY) {
    logger.warn(`无效的API密钥: ${token.substring(0, 10)}...`);
    return res.status(403).json({
      error: {
        message: '无效的API密钥',
        type: 'authentication_error',
        code: 403
      }
    });
  }

  logger.debug('API密钥验证成功');
  next();
}
