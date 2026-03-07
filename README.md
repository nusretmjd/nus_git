# 俄罗斯方块 (Tetris)

使用 Python 和 Pygame 实现的经典俄罗斯方块游戏。

## 环境要求

- Python 3.7+
- 依赖：pygame

## 安装与运行

### 1. 进入项目目录

```bash
cd "/Users/nusret/Documents/Gursor/俄罗斯方块"
```

### 2. 激活虚拟环境

```bash
source venv/bin/activate   # macOS/Linux
# 或 Windows: venv\Scripts\activate
```

### 3. 安装依赖（若尚未安装）

```bash
pip install -r requirements.txt
```

### 4. 运行游戏

```bash
python tetris.py
```

## 操作说明

| 按键 | 功能     |
|------|----------|
| ← →  | 左右移动 |
| ↑    | 旋转方块 |
| ↓    | 软降落   |
| 空格 | 硬降落   |
| R    | 重新开始 |
| Q    | 退出游戏 |

## 计分规则

- 消除 1 行：100 × 等级
- 消除 2 行：300 × 等级
- 消除 3 行：500 × 等级
- 消除 4 行：800 × 等级
- 软降落每格：+1 分
- 硬降落每格：+2 分

等级随消除行数提升，下落速度会加快。
