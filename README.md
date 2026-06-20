# Agnes Video V2.0 视频生成指南

本文档详细介绍如何使用 `generate_monster.py` 脚本生成高质量 AI 视频。

## 前置准备

### 1. 安装依赖

确保已安装 Python 3.7+，然后安装所需包：

```bash
pip install openai requests
```

### 2. 准备参考图片

- 准备一张角色参考图片（PNG/JPG 格式）
- 将图片上传到图床服务（推荐 ImgBB 或 Imgur）
- 获取图片的直接访问链接（例如：`https://i.ibb.co/xxxxx/image.png`）

### 3. 创建 `.env` 文件

在项目根目录创建 `.env` 文件，填入以下内容：

```env
AGNES_API_KEY=sk-your-api-key-here
REFERENCE_IMAGE_URL=https://i.ibb.co/your-image-url.png
```

- `AGNES_API_KEY`：你的 Agnes API 密钥
- `REFERENCE_IMAGE_URL`：参考图片的公开访问链接

## 运行脚本

### 基本用法

```bash
python generate_monster.py
```

### 工作流程

脚本会按以下步骤执行：

1. **初始化** - 读取 API Key 和参考图片 URL
2. **分段生成** - 依次生成 3 个视频片段：
   - 片段 1：恐怖起身（怪物从躺卧状态苏醒）
   - 片段 2：非对称行走（怪物爬行前进）
   - 片段 3：压迫逼近（怪物向镜头靠近）
3. **交互反馈** - 每个片段生成完成后，会提示你进行反馈

### 交互反馈选项

每个视频片段生成完毕后，你会看到如下提示：

```
======================================================================
USER FEEDBACK - Segment 1: Awakening (恐怖起身)
(Iteration 1)
======================================================================

Please review the generated video and choose an option:

  1. Accept - Video looks good, move to next segment
  2. Modify - I have feedback, regenerate with changes
  3. Skip - Skip this segment, move to next

Enter your choice (1/2/3):
```

#### 选项说明

| 选项 | 功能 | 说明 |
|------|------|------|
| `1` | 接受 | 视频满意，进入下一段 |
| `2` | 修改 | 输入修改意见，重新生成该段 |
| `3` | 跳过 | 跳过当前段，进入下一段 |

#### 修改示例

选择 `2` 后，你可以输入具体的修改意见：

```
Please enter your modification suggestions (press Enter twice to finish):
Examples: "Make the lighting darker", "Add more tentacle movement", etc.

> Make the lighting brighter
> Add more detail to the monster's eyes
> 

--> Applying modifications...
--> New prompt prepared (iteration 2)
```

修改意见会被追加到原始提示词中，脚本会使用更新后的提示词重新生成视频。此过程可以无限迭代，直到你满意为止。

### 段间导航

完成一个片段后，如果有更多片段待生成，你会看到：

```
----------------------------------------------------------------------
Press Enter to continue to next segment, or type "quit" to exit:
----------------------------------------------------------------------
```

- 按 **Enter** 继续下一段
- 输入 `quit` 提前退出

## 输出结果

### 保存位置

生成的视频保存在 `./outputs/monster_video/` 目录下：

```
outputs/
└── monster_video/
    ├── monster_awakening.mp4
    ├── monster_crawling.mp4
    └── monster_approach.mp4
```

### 文件信息

脚本会显示每个文件的详细信息：

```
✅ Saved: ./outputs/monster_video/monster_awakening.mp4 (45.23 MB)
```

## 最终步骤

所有片段生成完成后：

1. **审查视频** - 检查每个片段的质量
2. **拼接视频** - 使用 CapCut（剪映）将 3 段视频拼接
3. **添加转场** - 在衔接处添加淡入淡出或直接硬切

## 常见问题

### Q: API 响应很慢怎么办？

A: Agnes API 在高峰期可能需要 1-5 分钟才能响应。脚本已内置超时处理，请耐心等待。

### Q: 视频下载失败？

A: 确保网络连接正常。脚本使用 `requests` 库下载，支持断点续传和进度显示。

### Q: 角色不一致？

A: 确保 `.env` 中的 `REFERENCE_IMAGE_URL` 指向正确的图片链接。脚本会自动将该图片作为角色参考。

### Q: 如何修改视频时长？

A: 编辑脚本中的 `num_frames` 参数。合法值为 `8n+1`：
- 81（约 3.4 秒）、121（约 5 秒）、161（约 6.7 秒）、201（约 8.4 秒）、**241（约 10 秒）**、281、321、361、401、441（最大值）

### Q: 如何自定义提示词？

A: 编辑脚本中的 `segments` 列表，修改每个片段的 `prompt` 字段。提示词应包含：
- 角色描述（使用参考图片中的角色）
- 动作描述
- 场景和环境
- 光照和色调
- 风格关键词（如 photorealistic 3D render）

## 技术要点

### 确保 `num_frames` 为整数

脚本使用 `requests` + `json.dumps()` 直接调用 API，确保 `num_frames` 参数不会被序列化为字符串。

### 正确的 `image` 参数格式

`image` 必须是**字符串**（图片 URL），不能是数组：

```python
# 正确
'image': reference_image_url

# 错误
'image': [reference_image_url]
```

### 视频 URL 提取顺序

脚本按以下顺序尝试获取视频 URL：
1. `video.remixed_from_video_id`（最常用）
2. `video.video_url`
3. `video.url`
