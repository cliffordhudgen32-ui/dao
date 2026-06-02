// AI模型提供商配置
export function getProviders() {
  return {
    openai: {
      name: 'OpenAI',
      endpoint: process.env.OPENAI_ENDPOINT || 'https://api.openai.com/v1/chat/completions',
      apiKey: process.env.OPENAI_API_KEY,
      models: ['gpt-4', 'gpt-4-turbo', 'gpt-3.5-turbo', 'gpt-4o', 'gpt-4o-mini']
    },
    claude: {
      name: 'Xiaomi MiMo',
      endpoint: process.env.CLAUDE_ENDPOINT || 'https://token-plan-sgp.xiaomimimo.com/anthropic/v1/messages',
      apiKey: process.env.CLAUDE_API_KEY,
      models: ['mimo-v2-pro']
    },
    gemini: {
      name: 'Google Gemini',
      endpoint: process.env.GEMINI_ENDPOINT || 'https://generativelanguage.googleapis.com/v1beta/models/gemini-pro:generateContent',
      apiKey: process.env.GEMINI_API_KEY,
      models: ['gemini-pro', 'gemini-1.5-flash', 'gemini-1.5-pro']
    }
  };
}

export function getProviderConfig(provider) {
  const providers = getProviders();
  const config = providers[provider];
  if (!config) {
    throw new Error(`不支持的提供商: ${provider}`);
  }
  if (!config.apiKey) {
    throw new Error(`${provider} API密钥未配置`);
  }
  return config;
}

export function getSupportedModels() {
  const providers = getProviders();
  return Object.entries(providers).flatMap(([key, provider]) =>
    provider.models.map(model => ({
      id: model,
      provider: key,
      name: `${provider.name} - ${model}`
    }))
  );
}
