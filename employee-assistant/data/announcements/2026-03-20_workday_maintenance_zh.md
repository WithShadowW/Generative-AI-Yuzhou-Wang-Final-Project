---
title: Workday 系统停机维护通知
doc_type: announcements
language: zh
date: 2026-03-20
version: 1.0
owner: IT 运维
---

# 通知：Workday 系统停机维护

**发布时间：2026-03-20，发布人：IT 运维（IT Operations）。**

## 维护时间窗口
**北京时间 2026-04-05（周日）00:00 – 06:00**
（对应 UTC 2026-04-04 16:00 – 22:00 / 美东 12:00–18:00 / 中欧 18:00–24:00）

## 影响范围
- Workday 全模块（人力资源、学习、薪酬、Time Off、Benefits）将完全不可用。
- 凡是登录入口跳转到 Workday SSO 的内部系统（含 Concur、ServiceNow、EHS-Connect），在维护窗口内会出现登录失败。
- 已通过 SSO 登录、且 Token 未过期的会话，可继续使用至当前 Token 失效（最多 8 小时）。

## 影响有限的系统
- Outlook / Teams / SharePoint：不受影响。
- LIMS：不受影响（独立认证）。
- VPN / GlobalProtect：不受影响。

## 建议事项
- 计划在该时段提交报销、请假、培训完成签到的同事，请提前在窗口前完成；如有审批截止时间在窗口内的，请提前与审批人沟通。
- 如系统恢复后出现异常（如登录失败超过 30 分钟、数据丢失、记录回滚），请立即在 ServiceNow 提交 P2 工单，标题以 `[Post-Maintenance]` 开头。
- 维护期间请勿尝试通过 VPN "绕过" 系统不可用 —— 不是网络问题。

## 联系方式
- IT 服务台：itsupport@acmechem.com / 中国区热线 8911 转 1
- 维护期间紧急 IT 事件请直接拨打 7x24 IT 热线。
