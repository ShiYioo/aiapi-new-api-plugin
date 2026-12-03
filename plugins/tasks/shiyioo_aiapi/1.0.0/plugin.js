export const meta = {
  apiVersion: 1,
  key: "shiyioo_aiapi",
  name: "AIAPI",
  version: "1.0.0",
  author: { name: "ShiYioo", url: "https://github.com/ShiYioo" },
  website: "https://aiapi.codes",
  icon: "text:AIAPI",
  description: {
    en: "Connect AIAPI chat and Responses models",
    zh: "接入 AIAPI 的聊天和 Responses 模型",
  },
  baseUrl: "https://aiapi.codes",
  relay: [
    { incoming_path: "/v1/models", upstream_path: "/v1/models" },
    { incoming_path: "/v1/chat/completions", upstream_path: "/v1/chat/completions" },
    { incoming_path: "/v1/responses", upstream_path: "/v1/responses" },
  ],
};
