#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把 Anti-AD 的规则集片段转换为完整、自包含的 Clash 去广告配置。

输入: antiad_source.yaml  (Anti-AD 官方 rule-set 格式)
输出: qu-guanggao.yaml     (完整 Clash 配置, 可直接订阅)
      antiad_version.txt   (上游版本号, 供 CI 判断是否更新)
"""
import os
import re
import sys

BASE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(BASE, "antiad_source.yaml")
OUTPUT = os.path.join(BASE, "qu-guanggao.yaml")
VERSION_FILE = os.path.join(BASE, "antiad_version.txt")
UPSTREAM_URL = "https://github.com/privacy-protection-tools/anti-AD"

if not os.path.exists(SOURCE):
    print("ERROR: 缺少 %s" % SOURCE)
    sys.exit(1)

with open(SOURCE, "r", encoding="utf-8") as f:
    content = f.read()

# 提取上游版本号 (#VER=20261129074952)
m = re.search(r"#VER=(\d+)", content)
version = m.group(1) if m else "unknown"
print("上游版本: %s" % version)

# 提取 '+.domain' 形式的域名
domains = []
for line in content.splitlines():
    mm = re.match(r"^\s*-\s*['\"](\+.+?)['\"]\s*$", line)
    if mm:
        d = mm.group(1)[2:]  # 去掉 "+."
        if d and " " not in d and ":" not in d:
            domains.append(d.lower())

seen = set()
uniq = []
for d in domains:
    if d not in seen:
        seen.add(d)
        uniq.append(d)
print("去重后广告域名: %d" % len(uniq))
if len(uniq) < 10000:
    print("WARN: 规则数偏少, 源文件格式可能已变化, 请检查上游!")
    sys.exit(2)

header = """# ============================================
# 去广告专用 Clash 配置 (纯净版)
# 规则来源: Anti-AD  %s
# 上游版本: %s
# 说明: 拦截广告域名, 其余流量全部直连
# ============================================

port: 7890
socks-port: 7891
allow-lan: false
mode: rule
log-level: warning
external-controller: 127.0.0.1:9090

# 虚拟直连占位节点: 仅用于通过客户端 "必须含 proxies" 的校验。
# type=direct, 无真实服务器, 规则中不会引用, 不代理任何流量。
proxies:
  - name: NO_PROXY_PLACEHOLDER
    type: direct

dns:
  enable: true
  enhanced-mode: fake-ip
  fake-ip-range: 198.18.0.1/16
  nameserver:
    - https://doh.pub/dns-query
    - https://doh.360.cn/dns-query
    - 223.5.5.5
    - 119.29.29.29

rules:
  # 本地/局域网优先直连, 避免误伤
  - DOMAIN-SUFFIX,local,DIRECT
  - DOMAIN-SUFFIX,localhost,DIRECT
  - IP-CIDR,127.0.0.0/8,DIRECT,no-resolve
  - IP-CIDR,10.0.0.0/8,DIRECT,no-resolve
  - IP-CIDR,172.16.0.0/12,DIRECT,no-resolve
  - IP-CIDR,192.168.0.0/16,DIRECT,no-resolve
  # ===== 广告域名拦截开始 (Anti-AD %s) =====
""" % (UPSTREAM_URL, version, version)

body = "".join("  - DOMAIN-SUFFIX,%s,REJECT\n" % d for d in uniq)

footer = """  # ===== 广告域名拦截结束 =====
  - GEOIP,CN,DIRECT
  - MATCH,DIRECT
"""

with open(OUTPUT, "w", encoding="utf-8", newline="\n") as f:
    f.write(header + body + footer)

with open(VERSION_FILE, "w", encoding="utf-8", newline="\n") as f:
    f.write(version + "\n")

size = os.path.getsize(OUTPUT)
print("已生成: %s" % OUTPUT)
print("大小: %d bytes (%.2f MB)" % (size, size / 1024 / 1024))
