---
name: "agnes-video-generator"
description: "Generate videos using Agnes Video V2.0 API. Invoke when user wants to create AI videos, text-to-video, or video generation tasks."
---

# Agnes Video V2.0 Generator

## Overview

This skill generates videos using Agnes Video V2.0 model via OpenAI-compatible SDK.

## Prerequisites

- Python 3.7+ with `openai` package installed
- Valid API key in `.env` file (`AGNES_API_KEY=sk-xxxxx`)
- API Base URL: `https://apihub.agnes-ai.com/v1`

## Quick Start

```python
from openai import OpenAI

client = OpenAI(
    api_key=os.getenv('AGNES_API_KEY'),
    base_url='https://apihub.agnes-ai.com/v1'
)

# Create video task
video = client.videos.create(
    model='agnes-video-v2.0',
    prompt='your prompt here',
    seconds='5.0',
    size='1280x720'
)

# Poll for completion
video = client.videos.retrieve(video.id)
while video.status != 'completed':
    time.sleep(15)
    video = client.videos.retrieve(video.id)

# Download video
content = client.videos.download_content(video.id)
content.write_to_file('output.mp4')
```

## Key Parameters

| Parameter | Value | Notes |
|-----------|-------|-------|
| model | `agnes-video-v2.0` | Required |
| prompt | string | Detailed description of desired video |
| size | `'1280x720'` | Resolution (720p recommended) |
| num_frames | `241` | **Required for duration control** - must satisfy `8n+1` (valid: 81,121,161,201,**241**,281,321,361,401,441). 241 frames ≈ 10 seconds at 24fps |
| image | string | Reference image URL for character consistency (image-to-video mode) |

## Critical: Using `num_frames` Parameter

**IMPORTANT:** The `num_frames` parameter must be passed as an **integer**, not a string. OpenAI SDK's `extra_body` may serialize integers as strings, causing API errors.

**Solution:** Use `requests` directly with `json.dumps()` to ensure proper type serialization:

```python
import json
import requests

payload = {
    'model': 'agnes-video-v2.0',
    'prompt': 'your prompt here',
    'size': '1280x720',
    'num_frames': 241,  # Integer - will be serialized correctly
    'image': 'https://example.com/reference.png'  # String URL
}

headers = {
    'Authorization': f'Bearer {api_key}',
    'Content-Type': 'application/json'
}

response = requests.post(
    'https://apihub.agnes-ai.com/v1/videos',
    headers=headers,
    data=json.dumps(payload),  # Preserves integer types
    timeout=120
)
```

**Valid `num_frames` values (must equal 8n+1):**
- 81 (≈3.4s), 121 (≈5s), 161 (≈6.7s), 201 (≈8.4s), **241 (≈10s)**, 281, 321, 361, 401, 441 (max)

## Best Practices

### Prompt Writing
- Use detailed, descriptive prompts
- Include lighting, mood, and style keywords
- Specify camera movements if needed
- Keep prompts focused on single actions/scenes
- For character consistency: reference image URL + "same creature from reference image with exact same colors and details"

### Error Handling
- API may queue requests during peak hours (1-5 minute delays)
- Use `requests` + `json.dumps()` for task creation to ensure `num_frames` is integer
- Implement retry logic with exponential backoff
- Set timeout >= 120 seconds for task creation
- Check status: `queued` -> `processing` -> `completed`/`failed`

### Character Consistency with Reference Images
- Upload reference image to image hosting (ImgBB, Imgur, etc.)
- Pass image URL as string in `extra_body`
- Include in prompt: "same [character description] from reference image with identical appearance"
- Add style keywords: "exact same colors", "consistent lighting", "matching textures"

### Download
- **Method 1 (Recommended):** Use `requests` library to download from URL
  ```python
  import requests
  
  def download_video(video_url, output_path, api_key):
      headers = {}
      if 'apihub.agnes-ai.com' in video_url:
          headers['Authorization'] = f'Bearer {api_key}'
      
      response = requests.get(video_url, headers=headers, timeout=300, stream=True)
      response.raise_for_status()
      
      total_size = int(response.headers.get('content-length', 0))
      with open(output_path, 'wb') as f:
          for chunk in response.iter_content(chunk_size=1024*1024):
              if chunk:
                  f.write(chunk)
  ```
- **Method 2:** Use `client.videos.download_content(video.id)` (may fail)
- Extract URL from video object:
  - `video.remixed_from_video_id` (most common)
  - `video.video_url`
  - `video.url`
- Save to `./outputs/` directory
- Verify file size > 0 after download

## Known Issues & Solutions

### `num_frames` Serialization Error
- **Problem:** `Error code: 400 - json: cannot unmarshal string into Go struct field .Alias.num_frames of type int`
- **Cause:** OpenAI SDK serializes `extra_body` parameters, converting integers to strings
- **Solution:** Use `requests` directly with `json.dumps()` to preserve integer types (see above)

### `image` Array vs String Error
- **Problem:** `json: cannot unmarshal array into Go struct field .Alias.image of type string`
- **Cause:** Passing `image` as array `['url']` instead of string
- **Solution:** Use `image: reference_image_url` (string only, not array)

### API Slow Response
- During peak hours, API may take 1-5 minutes to respond
- Solution: Use retry mechanism with exponential backoff
- Script `generate_monster.py` demonstrates robust implementation with `requests` + `json.dumps()`

### Download Fails with `download_content()`
- The SDK method `client.videos.download_content()` may fail
- **Solution:** Extract video URL from `video.remixed_from_video_id` and use `requests` to download directly

### Task Not Found (404)
- Do NOT use `/agnesapi?video_id=` endpoint with urllib
- Always use `client.videos.retrieve(video.id)` via OpenAI SDK

## Complete Working Example

See `generate_monster.py` for a complete, tested implementation that:
- Creates video tasks with `requests` + `json.dumps()` (ensures `num_frames` is integer)
- Polls status with OpenAI SDK
- Downloads videos with `requests` library
- Handles 3-segment video generation workflow with character consistency
- Supports interactive feedback loop for iterative refinement

## Interactive Feedback Loop

After each video segment is generated, users can provide feedback:

1. **Accept (1)** - Video looks good, move to next segment
2. **Modify (2)** - Provide modification suggestions, regenerate with updated prompt
3. **Skip (3)** - Skip this segment, move to next

When modifying, the user's feedback is appended to the current prompt, allowing iterative refinement without limit.

```
Example interaction:
  USER FEEDBACK - Segment 1: Awakening
  1. Accept - Video looks good, move to next segment
  2. Modify - I have feedback, regenerate with changes
  3. Skip - Skip this segment, move to next
  
  Enter your choice (1/2/3): 2
  Please enter your modification suggestions...
```

## Common Patterns

### Segmented Video Generation
For complex scenes, split into multiple segments:
1. Generate each segment separately
2. Use consistent style/prompts across segments
3. Stitch videos together using video editor (CapCut/剪映)

### Polling Loop Example
```python
max_attempts = 60
poll_interval = 15  # seconds

for i in range(max_attempts):
    time.sleep(poll_interval)
    video = client.videos.retrieve(video_id)
    
    if video.status == 'completed':
        break
    elif video.status == 'failed':
        raise Exception(video.error)
```

## Reference Scripts

- `generate_monster.py` - **Production-ready** multi-segment video generator with interactive feedback (recommended)
