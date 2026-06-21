"""
Monster Video Generator V2 - Interactive Iteration Version
Uses OpenAI SDK for status polling
Uses requests for task creation and video download
Supports interactive feedback loop for each segment

Usage:
1. Each video segment generation completes, user is prompted for feedback
2. If user provides modification suggestions, regenerate with updated prompt
3. If user accepts, move to next segment
4. All segments processed -> script exits
"""

import os
import time
import json
from openai import OpenAI
import requests

# Load API key
api_key = None
reference_image_url = None
with open('.env', 'r', encoding='utf-8') as f:
    for line in f:
        if line.startswith('AGNES_API_KEY='):
            api_key = line.split('=', 1)[1].strip()
        elif line.startswith('REFERENCE_IMAGE_URL='):
            reference_image_url = line.split('=', 1)[1].strip()

# Fallback to environment variable or local file
if not reference_image_url:
    reference_image_url = os.environ.get('REFERENCE_IMAGE_URL')

if not reference_image_url:
    reference_image_path = './octopus-monkey.png'
    if os.path.exists(reference_image_path):
        print('Warning: REFERENCE_IMAGE_URL not set in .env')
        print(f'Using local image: {reference_image_path}')
        reference_image_url = reference_image_path
    else:
        print('Error: No reference image found!')
        print('Please add REFERENCE_IMAGE_URL=https://... to .env file')
        exit(1)

print('=' * 70)
print('Monster Video Generator V2 (Interactive Iteration)')
print('With character consistency using reference image')
print('=' * 70)
print(f'API Key: {api_key[:10]}...')
print(f'Reference Image URL: {reference_image_url}')
print()

# Initialize client
client = OpenAI(
    api_key=api_key,
    base_url='https://apihub.agnes-ai.com/v1'
)

# Define 3 segments with reference image for character consistency
segments = [
    {
        'name': 'Segment 1: Awakening (恐怖起身)',
        'filename': 'monster_full.mp4',
        'prompt': '''
        Episode1: The protagonist of the video is an octopus monkey creature, rendered in vivid 3D based on the reference images. 
        The initial scene of the video should show the octopus monkey lying on the ground, sleeping with its eyes closed. 
        After a while, it suddenly opens its eyes, slowly stands up, spins around, screams in terror, and then quickly crawls towards the audience. 
        Finally, it jumps up and lunges towards the audience. Throughout the entire process, the octopus monkey's expression should be rich, 
        with its eyes and mouth moving, and its head also moving. 
        The creature's distinctive head with large expressive eyes featuring detailed irises and pupils, 
        textured wrinkled skin with visible pores and veins, thick muscular tentacles with intricate suction cup patterns and realistic skin folds hanging lifeless, 
        tentacles spread out and completely still on damp earthy ground with visible water puddles and moisture. 
        Suddenly the tentacles start twitching and slowly lifting one by one like spider legs, wet suction cups peeling off the ground with visible moisture trails and realistic detail, 
        unnatural jerky motion matching the creature's appearance in reference image, biomechanical horror style, photorealistic rendering with physically-based materials, 
        bright natural forest lighting with dappled sunlight filtering through canopy, warm golden hour tones, consistent lighting and color grading from reference image with enhanced brightness, 
        ray-traced lighting, soft volumetric god rays, ultra-detailed textures, 8K quality, realistic subsurface scattering on skin, 
        moist glistening surface effects, natural color palette with vibrant greens and earthy browns, visible wet footprints and tentacle drag marks forming on the ground.
        
        Episode2: The same octopus-monkey creature now fully upright and standing, continuing from previous scene where creature just awakened, 
        creature always centered and visible in frame, continuous presence, crawling forward on same mossy forest ground,
        creature's distinctive tentacles and body structure identical to reference image with realistic textures and detailed skin patterns,
        thick muscular tentacles with visible vein structures and intricate suction cup arrangements, tentacles moving in asymmetric rhythm, 
        left and right sides moving differently with organic fluidity, left tentacles dragging forward while right tentacles pushing and supporting body weight,
        body swaying unnaturally, non-human locomotion style, wet suction cups leaving visible moisture marks and sticky trails on the ground, 
        sticky and organic movement, maintaining exact color scheme and lighting from reference image,bright natural forest environment with dappled sunlight, 
        warm golden and amber tones, physically-based rendering, photorealistic materials, realistic wet surface reflections catching light,
        cinematic horror style, vibrant natural atmosphere, ray-traced global illumination, enhanced scene brightness with soft ambient light fill, 
        detailed foliage in background, same mossy forest floor with fallen leaves and wet puddles, 
        continuous water trails and tentacle drag marks connecting to previous scene, persistent glistening moisture on creature body reflecting sunlight.
         
        Episode3: The same terrifying octopus-monkey creature continuing forward approach from previous crawling scene, creature always facing camera, 
        centered in frame, never leaves view, approaching the camera directly, creature's face and tentacles identical to reference image with exact same colors, 
        textures and intricate details, expressive detailed eyes with realistic reflections and pupil dilation, wrinkled textured skin with visible pores,
        thick muscular tentacles with complex suction cup patterns and natural skin folds, tentacles moving faster and more aggressively than before with dynamic motion blur,
        camera slowly moving backward creating sense of dread, the creature staring directly at the viewer with its distinctive realistic eyes without blinking,
        wet texture visible on creature's skin and tentacles, realistic glistening liquid droplets effect, horror atmosphere maintained, 
        consistent bright natural lighting from reference image, extreme close-up showing detailed features matching reference image exactly,
        photorealistic 3D rendering, physically-based materials, subsurface scattering on skin, ultra-realistic wet surface effects catching light, 8K resolution, 
        cinematic depth of field, bright forest environment with sunbeams, warm color grading with enhanced saturation,
        detailed background with bokeh effect, vibrant natural colors, same continuous forest setting with moss, fallen leaves and wet ground,
        long trail of water marks and tentacle drag prints extending backward showing creature's path, 
        persistent moisture gleam on creature body reflecting dappled sunlight.'''
    },

    {
        'name': 'Segment 2: Crawling (非对称行走)',
        'filename': 'monster_crawling.mp4',
        'prompt': '''the same octopus-monkey creature now fully upright and standing, continuing from previous scene where creature just awakened, creature always centered and visible in frame, continuous presence, crawling forward on same mossy forest ground,
creature's distinctive tentacles and body structure identical to reference image with realistic textures and detailed skin patterns,
thick muscular tentacles with visible vein structures and intricate suction cup arrangements,
tentacles moving in asymmetric rhythm, left and right sides moving differently with organic fluidity,
left tentacles dragging forward while right tentacles pushing and supporting body weight,
body swaying unnaturally, non-human locomotion style,
wet suction cups leaving visible moisture marks and sticky trails on the ground,
sticky and organic movement, maintaining exact color scheme and lighting from reference image,
bright natural forest environment with dappled sunlight, warm golden and amber tones,
physically-based rendering, photorealistic materials, realistic wet surface reflections catching light,
cinematic horror style, vibrant natural atmosphere, ray-traced global illumination,
enhanced scene brightness with soft ambient light fill, detailed foliage in background,
same mossy forest floor with fallen leaves and wet puddles, continuous water trails and tentacle drag marks connecting to previous scene,
persistent glistening moisture on creature body reflecting sunlight'''
    },

    {
        'name': 'Segment 3: Approach (压迫逼近)',
        'filename': 'monster_approach.mp4',
        'prompt': '''the same terrifying octopus-monkey creature continuing forward approach from previous crawling scene, creature always facing camera, centered in frame, never leaves view, approaching the camera directly,
creature's face and tentacles identical to reference image with exact same colors, textures and intricate details,
expressive detailed eyes with realistic reflections and pupil dilation, wrinkled textured skin with visible pores,
thick muscular tentacles with complex suction cup patterns and natural skin folds,
tentacles moving faster and more aggressively than before with dynamic motion blur,
camera slowly moving backward creating sense of dread,
the creature staring directly at the viewer with its distinctive realistic eyes without blinking,
wet texture visible on creature's skin and tentacles, realistic glistening liquid droplets effect,
horror atmosphere maintained, consistent bright natural lighting from reference image,
extreme close-up showing detailed features matching reference image exactly,
photorealistic 3D rendering, physically-based materials, subsurface scattering on skin,
ultra-realistic wet surface effects catching light, 8K resolution, cinematic depth of field,
bright forest environment with sunbeams, warm color grading with enhanced saturation,
detailed background with bokeh effect, vibrant natural colors,
same continuous forest setting with moss, fallen leaves and wet ground,
long trail of water marks and tentacle drag prints extending backward showing creature's path,
persistent moisture gleam on creature body reflecting dappled sunlight'''
    }
]

def get_video_url(video_obj):
    """Extract video URL from video object"""
    if hasattr(video_obj, 'remixed_from_video_id') and video_obj.remixed_from_video_id:
        return video_obj.remixed_from_video_id
    if hasattr(video_obj, 'video_url') and video_obj.video_url:
        return video_obj.video_url
    if hasattr(video_obj, 'url') and video_obj.url:
        return video_obj.url
    return None

def download_video(video_url, output_path, api_key):
    """Download video using requests with progress bar"""
    print(f'  Downloading from: {video_url[:80]}...')
    
    headers = {}
    if 'apihub.agnes-ai.com' in video_url:
        headers['Authorization'] = f'Bearer {api_key}'
    
    try:
        response = requests.get(video_url, headers=headers, timeout=3000, stream=True)
        response.raise_for_status()
        
        total_size = int(response.headers.get('content-length', 0))
        block_size = 1024 * 1024  # 1 MB
        
        with open(output_path, 'wb') as f:
            downloaded = 0
            for chunk in response.iter_content(chunk_size=block_size):
                if chunk:
                    f.write(chunk)
                    downloaded += len(chunk)
                    if total_size > 0:
                        percent = (downloaded / total_size) * 100
                        print(f'\r  Progress: {percent:.1f}%', end='', flush=True)
        
        print()
        return True
    except Exception as e:
        print(f'\n  Download error: {e}')
        return False

def ask_user_feedback(segment_name, current_prompt, iteration=1):
    """
    Interactive feedback prompt for user to review generated video.
    
    Returns:
        tuple: (should_proceed: bool, modified_prompt: str)
    """
    print()
    print('=' * 70)
    print(f'USER FEEDBACK - {segment_name}')
    print(f'(Iteration {iteration})')
    print('=' * 70)
    print()
    print('Please review the generated video and choose an option:')
    print()
    print('  1. Accept - Video looks good, move to next segment')
    print('  2. Modify - I have feedback, regenerate with changes')
    print('  3. Skip - Skip this segment, move to next')
    print()
    
    while True:
        choice = input('Enter your choice (1/2/3): ').strip()
        
        if choice == '1':
            print('  --> Proceeding to next segment...')
            return True, current_prompt
        
        elif choice == '2':
            print()
            print('Current prompt:')
            print('-' * 70)
            print(current_prompt)
            print('-' * 70)
            print()
            print('Please enter your modification suggestions (press Enter twice to finish):')
            print('Examples: "Make the lighting darker", "Add more tentacle movement", etc.')
            print()
            
            feedback_lines = []
            while True:
                line = input()
                if line.strip() == '' and feedback_lines:
                    break
                feedback_lines.append(line)
            
            feedback = '\n'.join(feedback_lines).strip()
            
            if not feedback:
                print('  --> No feedback provided, keeping current prompt.')
                return True, current_prompt
            
            # Combine original prompt with feedback
            modified_prompt = current_prompt + '\n\n[MODIFICATION REQUEST]: ' + feedback
            print(f'\n  --> Applying modifications...')
            print(f'  --> New prompt prepared (iteration {iteration + 1})')
            return False, modified_prompt
        
        elif choice == '3':
            print('  --> Skipping this segment...')
            return 'skip', current_prompt
        
        else:
            print('  Invalid choice. Please enter 1, 2, or 3.')

def generate_segment(seg, reference_image_url, api_key, client):
    """
    Generate a single video segment with interactive feedback loop.
    
    Args:
        seg: Segment dict with name, filename, prompt
        reference_image_url: URL for character consistency
        api_key: API key for authorization
        client: OpenAI client for status polling
    
    Returns:
        tuple: (success: bool, output_path: str or None)
    """
    segment_name = seg['name']
    filename = seg['filename']
    prompt = seg['prompt']
    output_dir = './outputs/monster_video'
    os.makedirs(output_dir, exist_ok=True)
    output_path = os.path.join(output_dir, filename)
    
    iteration = 1
    current_prompt = prompt
    
    while True:
        print()
        print('=' * 70)
        print(f'Segment: {segment_name}')
        print(f'Iteration: {iteration}')
        print('=' * 70)
        
        # Step 1: Create task
        print(f'\n[Step 1/3] Creating video task...')
        try:
            payload = {
                'model': 'agnes-video-v2.0',
                'prompt': current_prompt,
                'size': '1280x720',
                'image': reference_image_url,
                'num_frames': 409
            }
            
            headers = {
                'Authorization': f'Bearer {api_key}',
                'Content-Type': 'application/json'
            }
            
            response = requests.post(
                'https://apihub.agnes-ai.com/v1/videos',
                headers=headers,
                data=json.dumps(payload),
                timeout=120
            )
            
            if response.status_code != 200:
                print(f'  ❌ Error: HTTP {response.status_code} - {response.text}')
                return False, None
            
            result = response.json()
            video_id = result.get('id')
            video_status = result.get('status')
            
            if not video_id:
                print(f'  ❌ No video ID in response: {result}')
                return False, None
            
            print(f'  ✅ Task ID: {video_id}')
            print(f'  Status: {video_status}')
            
        except Exception as e:
            print(f'  ❌ Error: {e}')
            return False, None
        
        # Step 2: Wait for completion
        print(f'\n[Step 2/3] Waiting for completion...')
        print('  This may take 2-10 minutes. Please wait...')
        
        try:
            max_attempts = 600 # Poll every 15 seconds for up to 2.5 hours
            for i in range(max_attempts):
                time.sleep(15)
                
                video = client.videos.retrieve(video_id)
                status = video.status
                progress = getattr(video, 'progress', 0)
                
                print(f'  Poll {i+1}/{max_attempts} - Status: {status}, Progress: {progress}%')
                
                if status == 'completed':
                    print('\n  ✅ Video completed!')
                    break
                elif status == 'failed':
                    error = getattr(video, 'error', 'Unknown error')
                    print(f'  ❌ Failed: {error}')
                    return False, None
            else:
                print(f'\n  ❌ Timeout after {max_attempts} attempts')
                return False, None
                
        except Exception as e:
            print(f'  ❌ Error: {e}')
            return False, None
        
        # Step 3: Download
        print(f'\n[Step 3/3] Downloading video...')
        
        video_url = get_video_url(video)
        
        if not video_url:
            print('  ❌ No video URL found')
            print(f'  Available attributes: {[attr for attr in dir(video) if not attr.startswith("_")]}')
            return False, None
        
        print(f'  Video URL: {video_url}')
        
        success = download_video(video_url, output_path, api_key)
        
        if success and os.path.exists(output_path) and os.path.getsize(output_path) > 0:
            file_size_mb = os.path.getsize(output_path) / (1024 * 1024)
            print(f'  ✅ Saved: {output_path} ({file_size_mb:.2f} MB)')
        else:
            print(f'  ❌ Download failed or file is empty')
            return False, None
        
        # Step 4: User feedback
        print()
        proceed, modified_prompt = ask_user_feedback(segment_name, current_prompt, iteration)
        
        if proceed == 'skip':
            print(f'\n  --> Skipping segment: {filename}')
            return 'skip', output_path
        
        if proceed:
            print(f'\n  --> Segment accepted! Moving to next segment.')
            return True, output_path
        
        # User wants to modify - update prompt and retry
        current_prompt = modified_prompt
        iteration += 1
        print(f'\n  --> Regenerating with modifications (iteration {iteration})...')

def main():
    """Main execution with interactive feedback loop."""
    output_dir = './outputs/monster_video'
    os.makedirs(output_dir, exist_ok=True)
    
    total_segments = len(segments)
    results = {}
    
    print()
    print('=' * 70)
    print('STARTING VIDEO GENERATION WITH INTERACTIVE FEEDBACK')
    print(f'Total segments: {total_segments}')
    print('=' * 70)
    
    for idx, seg in enumerate(segments, 1):
        print()
        print('#' * 70)
        print(f'# SEGMENT {idx}/{total_segments}')
        print('#' * 70)
        
        success, output_path = generate_segment(
            seg, reference_image_url, api_key, client
        )
        
        results[seg['filename']] = {
            'success': success,
            'path': output_path
        }
        
        if success == 'skip':
            print(f'\n  ⚠️  Segment skipped: {seg["name"]}')
        elif success:
            print(f'\n  ✅ Segment completed: {output_path}')
        else:
            print(f'\n  ❌ Segment failed: {seg["name"]}')
        
        # Check if there are more segments
        if idx < total_segments:
            print()
            print('-' * 70)
            next_choice = input('Press Enter to continue to next segment, or type "quit" to exit: ').strip()
            if next_choice.lower() == 'quit':
                print('  --> Exiting early.')
                break
            print('-' * 70)
    
    # Final summary
    print()
    print('=' * 70)
    print('GENERATION COMPLETE - SUMMARY')
    print('=' * 70)
    
    completed = sum(1 for r in results.values() if r['success'] is True)
    skipped = sum(1 for r in results.values() if r['success'] == 'skip')
    failed = sum(1 for r in results.values() if r['success'] is False)
    
    print(f'Completed: {completed}/{total_segments}')
    print(f'Skipped: {skipped}')
    print(f'Failed: {failed}')
    print()
    
    for filename, result in results.items():
        status_icon = '✅' if result['success'] is True else ('⏭️' if result['success'] == 'skip' else '❌')
        print(f'  {status_icon} {filename}: {result["path"] if result["path"] else "N/A"}')
    
    print()
    print('Next Steps:')
    print('1. Review the generated videos')
    print('2. Use CapCut (剪映) to splice the segments')
    print('3. Add transitions at connection points')
    print('=' * 70)

if __name__ == '__main__':
    main()
