# 手机去广告 · Clash 纯净订阅

基于 [Anti-AD](https://github.com/privacy-protection-tools/anti-AD) 规则库生成的**纯去广告 Clash 配置**：不含任何代理节点，所有正常流量直连，只拦截广告域名。

## 订阅链接

- **主链接（GitHub raw）**：
  `https://raw.githubusercontent.com/fcf147/qu-guanggao/main/qu-guanggao.yaml`
- **备用（jsDelivr CDN，国内有时更快）**：
  `https://cdn.jsdelivr.net/gh/fcf147/qu-guanggao@main/qu-guanggao.yaml`

## 使用方法

1. 手机打开 Clash Meta → 「配置」→ 右上角 **`+`**
2. 选择 **从 URL 导入**，粘贴上面的订阅链接，命名（例如「去广告」）
3. 选中该配置 → 返回主页 → **开启代理（VPN）**

> ⚠️ 必须开启 VPN 连接，配置才会生效；只导入不启动是没用的。

## 自动更新

GitHub Actions 会**每天**检查 Anti-AD 官方规则的版本号（官方文件头部的 `#VER=`）：

- 上游一更新 → 自动重新生成 `qu-guanggao.yaml` 并提交
- 版本号没变 → 跳过，不做无意义提交
- 也可以在仓库 Actions 页面点 **Run workflow** 手动触发

当前同步的上游版本记录在 [`antiad_version.txt`](antiad_version.txt)。

## 为什么不直接订阅 Anti-AD 官方文件

官方的 `anti-ad-clash.yaml` 是**规则集片段**（只有一个 `payload:` 和十万条 `+.域名`），不是完整配置。直接用它当主配置导入，Clash 会报错：

```
profile does not contain 'proxies' or 'proxy-providers'
```

本仓库把它转换成完整配置：

- 十万+ 条 `DOMAIN-SUFFIX,...,REJECT` 内联规则（自包含，不依赖网络下载）
- 一个 `type: direct` 的**虚拟占位节点**，仅用于通过客户端校验，**不代理任何流量**
- `GEOIP,CN,DIRECT` + `MATCH,DIRECT`：正常上网全部直连，不影响速度、不消耗节点流量

## 效果与边界

**能挡**：App 开屏广告、网页弹窗广告、App 向第三方广告平台发起的请求（腾讯广点通、百度推广、Google 广告等）。

**挡不住**：App 内置信息流广告（如短视频/短剧里插入的内容广告）——广告内容和视频一起从 App 自身服务器下发，网络层无法区分。这是**不 root** 的固有边界，任何 DNS/规则方案都一样。

## 本地重新生成

```bash
# 下载上游规则
curl -L -o antiad_source.yaml \
  https://raw.githubusercontent.com/privacy-protection-tools/anti-AD/master/anti-ad-clash.yaml

# 生成配置
python3 make_config.py
```

脚本会把上游规则转成 `qu-guanggao.yaml`，并把上游 `#VER=` 写进配置注释，方便追溯。

## 免责声明

本项目仅用于个人减少广告骚扰。使用时请遵守当地法律法规及相应 App 的服务条款。
