import { v4 as uuidv4 } from 'uuid';
import { getProviderConfig } from './providers.js';
import { createLogger } from './logger.js';

const logger = createLogger();

export function handleProxy(provider) {
  return async (req, res) => {
    const requestId = uuidv4();
    const startTime = Date.now();

    try {
      const config = getProviderConfig(provider);
      const { model, messages, ...rest } = req.body;

      logger.info(`[${requestId}] ${provider} 请求开始 - 模型: ${model}`);

      const headers = {
        'Content-Type': 'application/json',
      };

      let requestBody;

      if (provider === 'openai') {
        headers['Authorization'] = `Bearer ${config.apiKey}`;
        requestBody = {
          model,
          messages,
          ...rest
        };
      } else if (provider === 'claude') {
        headers['x-api-key'] = config.apiKey;
        headers['anthropic-version'] = '2023-06-01';
        // Claude API格式转换
        requestBody = {
          model,
          messages,
          max_tokens: rest.max_tokens || 4096,
          ...rest
        };
      } else if (provider === 'gemini') {
        headers['Authorization'] = `Bearer ${config.apiKey}`;
        // Gemini API格式
        requestBody = {
          contents: messages.map(m => ({
            role: m.role === 'assistant' ? 'model' : 'user',
            parts: [{ text: m.content }]
          })),
          generationConfig: {
            maxOutputTokens: rest.max_tokens || 4096
          }
        };
      }

      const response = await fetch(config.endpoint, {
        method: 'POST',
        headers,
        body: JSON.stringify(requestBody)
      });

      const duration = Date.now() - startTime;

      if (!response.ok) {
        const error = await response.text();
        logger.error(`[${requestId}] ${provider} 错误 ${response.status}: ${error}`);
        return res.status(response.status).json({
          error: {
            message: error,
            type: 'proxy_error',
            code: response.status
          }
        });
      }

      const data = await response.json();
      logger.info(`[${requestId}] ${provider} 成功 - 耗时: ${duration}ms`);

      res.json(data);

    } catch (error) {
      const duration = Date.now() - startTime;
      logger.error(`[${requestId}] ${provider} 异常: ${error.message} - 耗时: ${duration}ms`);
      res.status(500).json({
        error: {
          message: '代理服务器错误',
          type: 'proxy_error',
          details: error.message
        }
      });
    }
  };
}
