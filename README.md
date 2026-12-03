# AIAPI 渠道插件

适用于支持 Provider 插件和阶梯计费表达式价格同步的 New API 版本。插件标识为 `shiyioo_aiapi`。使用 AIAPI API Key，支持获取模型、Chat Completions 和 Responses。

## 安装渠道

1. 在 New API 的插件市场里添加自定义市场源 `https://raw.githubusercontent.com/ShiYioo/aiapi-new-api-plugin/main/index.json`。
2. 安装 AIAPI，创建一个绑定 AIAPI 的插件渠道，填写 AIAPI API Key。
3. 插件预填公开目录的模型。点击「获取模型」核对当前密钥可用的型号，再保存需要的模型。

如果 1.0.0 导致新建渠道报错，请更新并启用 1.0.1。

## 同步价格

1. 打开「计费 → 模型定价 → 上游价格同步」，选择 AIAPI 渠道。
2. 将「同步端点」设为 `https://raw.githubusercontent.com/ShiYioo/aiapi-new-api-plugin/main/pricing-cny.json`。
3. 选择模型，点击「除以汇率」，核对预览后应用同步。站点汇率应为 **1 美元兑换的人民币金额**。源文件的系数来自 AIAPI 的人民币报价，New API 用美元计费。直接选「保留来源价格」会把人民币数值按美元入账。

价格源取自 AIAPI [公开目录](https://aiapi.codes/api/public/catalog) 的 `effective`，包含文本输入、输出、缓存读取和缓存写入单价。公开目录的模型范围可能小于账号通过「获取模型」看到的列表。同步按模型 ID 应用到 New API 的模型定价，其他渠道如果使用同一个模型 ID，也会用到这份定价。

## 刷新价格

[GitHub Actions](https://github.com/ShiYioo/aiapi-new-api-plugin/actions/workflows/refresh-pricing.yml)
每天北京时间 09:23 拉取一次 AIAPI 公开目录，价格变化时才更新 `pricing-cny.json`。需要提前刷新时，在该工作流页面点击 **Run workflow**。New API 下次点「获取价格」时会读取更新后的快照，实际保存仍需在 New API 里确认。

也可以在本地运行 `python3 tools/refresh.py`。使用 `--cny-per-usd <汇率>` 另生成 `pricing-usd.json`，同步自己发布的 USD 文件时选「保留来源价格」。

来源请求失败、单价缺失或出现暂未支持的计费档时，工作流保留上一份有效价格。
