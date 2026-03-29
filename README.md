# 用户行为分析平台

面向在线游戏公司的用户行为分析系统，提供留存分析、转化漏斗和风险评分三大核心功能。

## 功能概述

### 1. 留存分析（Cohort Analysis）
- 按周注册队列的 Day 1 ~ Day 30 留存率热力图
- 颜色编码：绿色（>50%）、黄色（20%-50%）、红色（<20%）
- 支持按注册来源、VIP等级、国家筛选

### 2. 漏斗分析（Funnel Analysis）
- 完整用户转化漏斗：访问 → 注册 → 首充 → 二充 → VIP
- 每步显示人数、转化率、流失率
- 支持两个时间段并排对比

### 3. 风险评分（Risk Scoring）
- 标记用户风险评分表（0-100分）
- 风险因子徽章：充值速率异常、金额模式异常、设备指纹不匹配等
- 点击展开查看风险因子详情
- 支持CSV导出

## 技术栈

| 层级 | 技术选型 |
|------|----------|
| 前端框架 | Vue 3 + TypeScript |
| 构建工具 | Vite |
| UI样式 | Tailwind CSS |
| 图表库 | ECharts (vue-echarts) |
| 后端框架 | Python FastAPI |
| 运行环境 | uvicorn |
| 容器化 | Docker + docker-compose |

## 快速开始

### 本地开发

```bash
# 安装依赖
make install

# 启动开发服务
make dev
```

前端运行在 http://localhost:3000，后端运行在 http://localhost:8000

### Docker 部署

```bash
docker-compose up --build -d
```

### 手动启动

```bash
# 后端
cd backend
pip install -r requirements.txt
uvicorn main:app --reload --port 8000

# 前端
cd frontend
npm install
npm run dev
```

## API 接口

| 接口 | 方法 | 说明 |
|------|------|------|
| `/api/health` | GET | 健康检查 |
| `/api/cohort` | GET | 留存队列数据（支持 source / vip_level / country 筛选） |
| `/api/funnel` | GET | 转化漏斗数据（支持 start_date / end_date 参数） |
| `/api/risk` | GET | 风险评分列表（支持 min_score / sort_by / order / limit / offset） |

## 项目结构

```
user-analytics/
├── frontend/          # Vue 3 前端
│   ├── src/
│   │   ├── views/     # 页面组件
│   │   ├── router/    # 路由配置
│   │   └── assets/    # 样式
│   └── vite.config.ts
├── backend/           # Python FastAPI 后端
│   ├── main.py        # API 路由
│   └── mock_data.py   # 模拟数据生成器（600+ 用户）
├── docker-compose.yml
├── Makefile
└── README.md
```

## 数据说明

本项目使用模拟数据，`mock_data.py` 生成 600 名用户，包含真实的 iGaming 行为模式：
- 基于 VIP 等级的充值金额分布
- 指数衰减的留存曲线
- 多维度风险因子评估（充值速率、设备指纹、地理位置等）
