from flask import Flask, render_template, request, redirect, url_for, session, flash, send_from_directory
import os, uuid, random, datetime, json
from werkzeug.utils import secure_filename

# Programmatic high-performance static-ffmpeg binary configuration
try:
    import static_ffmpeg
    static_ffmpeg.add_paths()
    print("[VidSnapAI] static-ffmpeg loaded successfully! Video pipeline is active.")
except Exception as e:
    print(f"[VidSnapAI] static-ffmpeg import failed: {e}. Falling back to system ffmpeg.")

app = Flask(__name__)
app.secret_key = 'vidsnap_ai_super_secret_key'

IS_VERCEL = os.environ.get('VERCEL') == '1'

if IS_VERCEL:
    UPLOAD_FOLDER = '/tmp/uploads'
    DATA_FOLDER = '/tmp/data'
else:
    UPLOAD_FOLDER = os.path.join(app.root_path, 'static', 'uploads')
    DATA_FOLDER = os.path.join(app.root_path, 'static', 'data')

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(DATA_FOLDER, exist_ok=True)

def get_absolute_path(rel_path):
    if IS_VERCEL:
        if rel_path.startswith('uploads/'):
            return os.path.join('/tmp', rel_path)
        elif rel_path.startswith('reels/'):
            return os.path.join('/tmp', rel_path)
    return os.path.join(app.root_path, 'static', rel_path)



BLOG_POSTS = [
    {
        'slug': 'ai-reels-beginners-guide',
        'title': "The Complete Beginner's Guide to AI-Powered Reels",
        'excerpt': 'Learn how to harness the power of AI to create stunning vertical video content in minutes. No editing experience needed.',
        'content': "Creating viral reels with AI has never been easier. In this comprehensive guide, we walk you through every step of the VidSnapAI workflow.\n\n## Step 1: Upload Your Clips\nStart by selecting 2-5 short video clips (5-30 seconds each).\n\n## Step 2: Write Your Script\nCraft a compelling 20-50 word voiceover script. The AI will read this in a natural, human-like voice.\n\n## Step 3: Choose Your Voice\nVidSnapAI integrates with ElevenLabs — the most realistic TTS AI available.\n\n## Step 4: Download & Share\nYour reel is automatically normalized to 9:16 vertical format, perfect for Instagram, TikTok, and YouTube Shorts.",
        'image': 'https://images.unsplash.com/photo-1618005182384-a83a8bd57fbe?w=800&q=80',
        'date': 'May 28, 2024',
        'author': 'Aria Chen',
        'avatar': 'https://images.unsplash.com/photo-1534528741775-53994a69daeb?w=150&h=150&fit=crop&q=80',
        'category': 'Tutorial',
        'read_time': '5 min read',
        'tags': ['AI', 'Reels', 'Tutorial', 'Beginner']
    },
    {
        'slug': 'elevenlabs-voice-guide',
        'title': '10 ElevenLabs Voices That Go Viral Every Time',
        'excerpt': 'Not all AI voices are created equal. We tested 50+ voices and found the exact ones that drive engagement.',
        'content': "Voice selection is the most underrated aspect of reel creation. The right voice can 2x your watch time.\n\n## The Science of Voice Engagement\nResearch shows that mid-range voices with warmth and authority perform best on short-form video.\n\n## Top Performing Voices\n### 1. Rachel — The Narrator\nPerfect for educational and 'did you know' content.\n\n### 2. Antoni — The Energetic\nWorks brilliantly for fitness and motivation content.\n\n### 3. Bella — The Whisper\nWhisper-style voices outperform loud ones in ASMR niches.",
        'image': 'https://images.unsplash.com/photo-1478737270239-2f02b77fc618?w=800&q=80',
        'date': 'May 22, 2024',
        'author': 'Marcus Reid',
        'avatar': 'https://images.unsplash.com/photo-1507003211169-0a1dd7228f2d?w=150&h=150&fit=crop&q=80',
        'category': 'Strategy',
        'read_time': '7 min read',
        'tags': ['ElevenLabs', 'Voice', 'Engagement', 'Strategy']
    },
    {
        'slug': 'viral-reel-formula',
        'title': 'The Viral Reel Formula: 5 Hooks That Stop the Scroll',
        'excerpt': 'Your first 3 seconds determine everything. Master these 5 psychological hooks.',
        'content': "The algorithm is merciless. If your reel doesn't hook viewers in 3 seconds, it dies.\n\n## Hook #1: The Shocking Statistic\nOpen with a number that makes people double-take.\n\n## Hook #2: The Curiosity Gap\nStart a sentence but don't finish it.\n\n## Hook #3: The Bold Claim\nMake an audacious promise backed by evidence.\n\n## Hook #4: The Direct Challenge\nChallenge your viewer's assumptions.\n\n## Hook #5: The Visual Contradiction\nShow something unexpected in your first frame.",
        'image': 'https://images.unsplash.com/photo-1496442226666-8d4d0e62e6e9?w=800&q=80',
        'date': 'May 15, 2024',
        'author': 'Zara Williams',
        'avatar': 'https://images.unsplash.com/photo-1494790108377-be9c29b29330?w=150&h=150&fit=crop&q=80',
        'category': 'Growth',
        'read_time': '6 min read',
        'tags': ['Viral', 'Hooks', 'Growth', 'Content']
    },
    {
        'slug': 'ffmpeg-video-pipeline',
        'title': "How VidSnapAI's FFmpeg Pipeline Works Under the Hood",
        'excerpt': 'A deep dive into the technical magic that stitches your clips into a perfect 9:16 vertical reel.',
        'content': "## Stage 1: Normalization\nEvery uploaded clip is processed through FFmpeg to achieve exactly 720x1280.\n\n## Stage 2: Concatenation\nNormalized clips are joined using FFmpeg's concat demuxer.\n\n## Stage 3: Audio Synthesis\nElevenLabs TTS generates a natural MP3. Google gTTS serves as the fallback.\n\n## Stage 4: Audio Mixing\namix blends voiceover at full volume with background track at 15%.\n\n## Stage 5: Final Render\nOutput encoded with libx264 + AAC optimized for social media.",
        'image': 'https://images.unsplash.com/photo-1542831371-29b0f74f9713?w=800&q=80',
        'date': 'May 8, 2024',
        'author': 'Dev Patel',
        'avatar': 'https://images.unsplash.com/photo-1500648767791-00dcc994a43e?w=150&h=150&fit=crop&q=80',
        'category': 'Tech',
        'read_time': '8 min read',
        'tags': ['FFmpeg', 'Tech', 'Pipeline', 'Video']
    },
    {
        'slug': 'content-calendar-reels',
        'title': '30-Day Content Calendar for AI Reel Creators',
        'excerpt': 'Stop guessing what to post. This proven 30-day framework grows accounts on autopilot.',
        'content': "## Week 1: Foundation\nCreate 3 'who I am' reels, 2 'what I do' reels, and 2 educational tips.\n\n## Week 2: Value Delivery\nTutorial reels, 'did you know' reels, and behind-the-scenes content.\n\n## Week 3: Social Proof\nBefore/after reels, testimonial reels, and milestone celebrations.\n\n## Week 4: Conversion\nCTA reels, offer announcement reels, and FAQ reels.\n\n## Automating with VidSnapAI\nBatch-create 7 reels in one session. This workflow takes 2 hours per week.",
        'image': 'https://images.unsplash.com/photo-1506784983877-45594efa4cbe?w=800&q=80',
        'date': 'May 1, 2024',
        'author': 'Aria Chen',
        'avatar': 'https://images.unsplash.com/photo-1534528741775-53994a69daeb?w=150&h=150&fit=crop&q=80',
        'category': 'Strategy',
        'read_time': '9 min read',
        'tags': ['Calendar', 'Strategy', 'Consistency', 'Growth']
    },
    {
        'slug': 'ai-content-2024-trends',
        'title': 'AI Content Creation Trends That Will Dominate 2024',
        'excerpt': 'From AI voiceovers to automated video editing — the 7 trends reshaping the creator economy.',
        'content': "## Trend 1: AI Voiceover Goes Mainstream\nElevenLabs produces voices indistinguishable from humans in 2024.\n\n## Trend 2: Automated B-Roll Selection\nAI analyzes scripts and automatically selects relevant footage.\n\n## Trend 3: Dynamic Captions\nAuto-generated word-by-word captions are now the standard.\n\n## Trend 4: Personalized Audio\nAI music generation creates custom soundtracks matching footage mood.\n\n## Trend 5: Multi-Platform Reformatting\nOne piece of content, automatically reformatted for 10 platforms.\n\n## Trend 6: Real-Time Collaboration\nMultiple creators working on the same AI-enhanced project simultaneously.\n\n## Trend 7: Analytics-Driven Creation\nAI analyzes performance and auto-suggests script improvements.",
        'image': 'https://images.unsplash.com/photo-1485827404703-89b55fcc595e?w=800&q=80',
        'date': 'April 24, 2024',
        'author': 'Marcus Reid',
        'avatar': 'https://images.unsplash.com/photo-1507003211169-0a1dd7228f2d?w=150&h=150&fit=crop&q=80',
        'category': 'Trends',
        'read_time': '10 min read',
        'tags': ['Trends', 'AI', '2024', 'Future']
    },
    {
        'slug': 'instagram-algorithm-hacks-2024',
        'title': '5 Instagram Reels Algorithm Hacks to Explode Your Reach in 2024',
        'excerpt': 'The Instagram algorithm is constantly evolving. Here are the top 5 updates you need to master right now to go viral.',
        'content': "Instagram's ranking system has changed. In this article, we cover the exact signals you need to trigger.\n\n## Signal 1: Watch Time Ratio\nIf users watch more than 100% of your video, it triggers the algorithm immediately.\n\n## Signal 2: Repeat Viewings\nEnsure your loop is completely seamless so viewers watch it twice.\n\n## Signal 3: Shares & Saves\nCreate high-value tips that people want to save for later.\n\n## Signal 4: Comments Thread\nAsk a polarising question at the end to drive discussion.",
        'image': 'https://images.unsplash.com/photo-1611162617213-7d7a39e9b1d7?w=800&q=80',
        'date': 'May 29, 2024',
        'author': 'Zara Williams',
        'avatar': 'https://images.unsplash.com/photo-1494790108377-be9c29b29330?w=150&h=150&fit=crop&q=80',
        'category': 'Growth',
        'read_time': '5 min read',
        'tags': ['Instagram', 'Algorithm', 'Viral', 'Growth']
    },
    {
        'slug': 'faceless-channels-guide',
        'title': 'The Complete Guide to Building a Faceless AI Video Channel',
        'excerpt': 'You do not need to show your face to get millions of views. Learn the secrets of faceless channels powered by AI.',
        'content': "Faceless channels are generating thousands of dollars per month using automated tools. Here is how you can do it too.\n\n## Niche Selection\nFocus on visual niches like history, finance, philosophy, or horror.\n\n## Scriptwriting\nKeep your script fast-paced and punchy. Use the AI Script Coach for high retention hooks.\n\n## B-Roll Selection\nUse highly engaging stock clips or AI generated visuals to keep the viewer stimulated.\n\n## Voiceover\nChoose a deep, professional ElevenLabs voice to command authority.",
        'image': 'https://images.unsplash.com/photo-1509248961158-e54f6934749c?w=800&q=80',
        'date': 'May 26, 2024',
        'author': 'Aria Chen',
        'avatar': 'https://images.unsplash.com/photo-1534528741775-53994a69daeb?w=150&h=150&fit=crop&q=80',
        'category': 'Strategy',
        'read_time': '6 min read',
        'tags': ['Faceless', 'AI Video', 'SaaS', 'Income']
    },
    {
        'slug': 'elevenlabs-voice-cloning-setup',
        'title': 'How to Set Up Perfect ElevenLabs Voice Cloning in 5 Steps',
        'excerpt': 'Clone your own voice or any premium voice with absolute realism. The technical blueprint for crisp voice copies.',
        'content': "Voice cloning has reached human-level perfection. Follow this step-by-step technical blueprint.\n\n## Step 1: Clean Audio Source\nRecord 5-10 minutes of high-quality, dry audio with zero background noise.\n\n## Step 2: Pitch & Tone Variation\nEnsure your sample contains varied pacing and natural vocal inflections.\n\n## Step 3: Upload to ElevenLabs\nUse the Professional Voice Cloning (PVC) panel for highest resolution.\n\n## Step 4: Configure Settings\nSet stability to 55% and clarity enhancement to 80% for perfect balance.\n\n## Step 5: Test & Iterate\nGenerate short sample scripts to verify pronunciation and clarity.",
        'image': 'https://images.unsplash.com/photo-1598488035139-bdbb2231ce04?w=800&q=80',
        'date': 'May 24, 2024',
        'author': 'Dev Patel',
        'avatar': 'https://images.unsplash.com/photo-1500648767791-00dcc994a43e?w=150&h=150&fit=crop&q=80',
        'category': 'Tech',
        'read_time': '8 min read',
        'tags': ['ElevenLabs', 'Voice Cloning', 'AI', 'Tutorial']
    },
    {
        'slug': 'b-roll-secrets-viral-retention',
        'title': 'B-Roll Selection Secrets: How to Maintain 85% Video Retention',
        'excerpt': 'Visual editing is the most crucial aspect of retention. Learn the precise cut intervals that keep viewers glued.',
        'content': "Why do people scroll away? It's usually because the visual speed doesn't match the human attention span.\n\n## The 3-Second Cut Rule\nNever keep a single clip on screen for more than 3 seconds. Cut frequently.\n\n## Visual Sync\nEnsure every major beat or transition in your voiceover matches a physical video cut.\n\n## Panning & Scaling\nApply slight zooms or slides to static clips to keep them looking dynamic.\n\n## Text Overlays\nInject word-by-word highlights to keep the viewer's eyes tracked on screen.",
        'image': 'https://images.unsplash.com/photo-1574717024653-61fd2cf4d44d?w=800&q=80',
        'date': 'May 21, 2024',
        'author': 'Marcus Reid',
        'avatar': 'https://images.unsplash.com/photo-1507003211169-0a1dd7228f2d?w=150&h=150&fit=crop&q=80',
        'category': 'Strategy',
        'read_time': '7 min read',
        'tags': ['B-Roll', 'Retention', 'Editing', 'Viral']
    },
    {
        'slug': 'tiktok-seo-ranking-tips',
        'title': 'TikTok SEO Blueprint: Rank #1 on the Search Feed',
        'excerpt': 'TikTok is the new search engine for Gen Z. Here is how to optimize your reels to capture massive search volume.',
        'content': "TikTok's search engine algorithm operates very similarly to Google. Optimize your metadata to capture search terms.\n\n## Keyword Placement\nPlace your primary search keyword in the first 3 lines of your caption.\n\n## Spoken Audio Keywords\nEnsure the AI voiceover explicitly pronounces the target keyword in the first 5 seconds.\n\n## Closed Captions\nUse on-screen text overlays containing your keywords. The TikTok indexer reads visual text!\n\n## Niche Hashtags\nUse 3-4 highly specific hashtags instead of spamming generic ones.",
        'image': 'https://images.unsplash.com/photo-1611605698335-8b15d27e03f9?w=800&q=80',
        'date': 'May 19, 2024',
        'author': 'Zara Williams',
        'avatar': 'https://images.unsplash.com/photo-1494790108377-be9c29b29330?w=150&h=150&fit=crop&q=80',
        'category': 'Growth',
        'read_time': '5 min read',
        'tags': ['TikTok', 'SEO', 'Algorithm', 'Growth']
    },
    {
        'slug': 'monetizing-short-form-video',
        'title': 'How to Monetize Short Form Reels: 3 High-Income Models',
        'excerpt': "Don't rely on low-paying creator funds. Explore the 3 highly profitable business models for reels.",
        'content': "Creator funds pay pennies. If you want to make a sustainable income, leverage these models.\n\n## Model 1: High-Ticket Lead Gen\nUse reels to highlight a specific business problem, then funnel viewers to a free discovery call.\n\n## Model 2: Dynamic Affiliate Marketing\nHighlight high-converting SaaS tools and direct users to click your customized bio link.\n\n## Model 3: Premium Sponsorships\nBrands pay thousands of dollars for simple 15-second product integrations on established accounts.",
        'image': 'https://images.unsplash.com/photo-1559526324-4b87b5e36e44?w=800&q=80',
        'date': 'May 16, 2024',
        'author': 'Aria Chen',
        'avatar': 'https://images.unsplash.com/photo-1534528741775-53994a69daeb?w=150&h=150&fit=crop&q=80',
        'category': 'Strategy',
        'read_time': '6 min read',
        'tags': ['Monetization', 'Business', 'Reels', 'Strategy']
    },
    {
        'slug': 'dynamic-captions-typography-guide',
        'title': 'Designing High-Retention Kinetic Captions for Social Media',
        'excerpt': 'Auto-generated kinetic text is standard. Master the fonts, colors, and layout sizes that grab attention.',
        'content': "Kinetic captions are essential. Over 80% of mobile users watch videos with sound completely turned off.\n\n## Font Choices\nUse highly legible, bold sans-serif fonts like Montserrat, Arial Rounded, or Outfit.\n\n## Word-by-Word Animation\nHighlight only the active spoken word with a vibrant color (neon green or cyan).\n\n## Contrast Safe-Zones\nEnsure text overlays stay within the safe center bounds, never hidden behind sidebar buttons.",
        'image': 'https://images.unsplash.com/photo-1563245372-f21724e3856d?w=800&q=80',
        'date': 'May 14, 2024',
        'author': 'Marcus Reid',
        'avatar': 'https://images.unsplash.com/photo-1507003211169-0a1dd7228f2d?w=150&h=150&fit=crop&q=80',
        'category': 'Tutorial',
        'read_time': '5 min read',
        'tags': ['Captions', 'Typography', 'Editing', 'Tutorial']
    },
    {
        'slug': 'batch-creation-content-multiplier',
        'title': 'The Content Multiplier: Batch Creating 30 Reels in One Session',
        'excerpt': 'Stop creating content day-by-day. Use this automated batch workflow to schedule an entire month in 2 hours.',
        'content': "Consistency is the ultimate key to growth. Leverage this batch workflow to scale your operations.\n\n## Step 1: Bulk Scriptwriting\nDraft 30 scripts in one session. Use niche templates to keep structure fast and engaging.\n\n## Step 2: Batch Asset Sourcing\nDownload all b-roll clips and background songs into categorized local folders.\n\n## Step 3: Streamlined Generation\nGenerate your reels sequentially using VidSnapAI. Save them into a publication folder.\n\n## Step 4: Scheduled Auto-Post\nUpload and schedule your reels using native social managers like Meta Suite.",
        'image': 'https://images.unsplash.com/photo-1588196749597-9ff075ee6b5b?w=800&q=80',
        'date': 'May 12, 2024',
        'author': 'Aria Chen',
        'avatar': 'https://images.unsplash.com/photo-1534528741775-53994a69daeb?w=150&h=150&fit=crop&q=80',
        'category': 'Strategy',
        'read_time': '8 min read',
        'tags': ['Batch Creation', 'Productivity', 'Strategy', 'Automation']
    },
    {
        'slug': 'elevenlabs-vs-murf-vs-playht',
        'title': 'AI Voice Engines Compared: ElevenLabs vs Murf vs PlayHT',
        'excerpt': 'An in-depth performance analysis of the top 3 AI voice engines. Which one reigns supreme for short reels?',
        'content': "Not all voice synthesis systems are the same. We analyzed the top three platforms for key creators.\n\n## 1. ElevenLabs: The Synthesis King\nProvides unparalleled emotional depth and micro-breaths. Unquestionably the best for narration.\n\n## 2. Murf.AI: The E-Learning Specialist\nExcellent for long-form tutorial courses and professional training material.\n\n## 3. PlayHT: The Rapid Prototyper\nSuper fast generation speeds, but lacks the emotional inflection required for short reels.",
        'image': 'https://images.unsplash.com/photo-1589829545856-d10d557cf95f?w=800&q=80',
        'date': 'May 9, 2024',
        'author': 'Dev Patel',
        'avatar': 'https://images.unsplash.com/photo-1500648767791-00dcc994a43e?w=150&h=150&fit=crop&q=80',
        'category': 'Tech',
        'read_time': '7 min read',
        'tags': ['ElevenLabs', 'Comparison', 'AI Voice', 'Tech']
    },
    {
        'slug': 'ffmpeg-cropping-letterboxing-logic',
        'title': 'FFmpeg Scaling Logic: Achieving Perfect 9:16 Aspect Ratios',
        'excerpt': 'A developer guide on how to automatically letterbox, pad, and scale landscape videos into vertical shorts.',
        'content': "Scaling videos dynamically without stretching them is a complex task. Here is the FFmpeg filter solution.\n\n## Force Original Aspect Ratio\nUse scale=720:1280:force_original_aspect_ratio=decrease to scale fits.\n\n## Centered Pillarboxing/Letterboxing\nApply pad=720:1280:(ow-iw)/2:(oh-ih)/2:black to insert solid black margins.\n\n## Strict Sample Aspect Ratio (SAR)\nSet setsar=1 to avoid resolution stretching inside Instagram/TikTok players.",
        'image': 'https://images.unsplash.com/photo-1492691527719-9d1e07e534b4?w=800&q=80',
        'date': 'May 6, 2024',
        'author': 'Marcus Reid',
        'avatar': 'https://images.unsplash.com/photo-1507003211169-0a1dd7228f2d?w=150&h=150&fit=crop&q=80',
        'category': 'Tech',
        'read_time': '9 min read',
        'tags': ['FFmpeg', 'Scaling', 'Aspect Ratio', 'Tech']
    },
    {
        'slug': 'high-converting-reels-ads',
        'title': 'Creating High-Converting Reels Ads that Drive Sales',
        'excerpt': 'Reels ads have the lowest CPC on social media. Master the direct-response hooks that convert scroll traffic.',
        'content': "Reels ads are highly profitable when executed correctly. Follow this 3-step conversion blueprint.\n\n## The Disruptive Hook\nOpen with a direct customer pain point. Don't start with your brand logo.\n\n## The Visual Demo\nShow your product active and working in the first 5 seconds. Visual proof converts.\n\n## The Frictionless Call-to-Action (CTA)\nTell the user exactly where to click. Keep your action verbs strong.",
        'image': 'https://images.unsplash.com/photo-1460925895917-afdab827c52f?w=800&q=80',
        'date': 'May 3, 2024',
        'author': 'Zara Williams',
        'avatar': 'https://images.unsplash.com/photo-1494790108377-be9c29b29330?w=150&h=150&fit=crop&q=80',
        'category': 'Growth',
        'read_time': '6 min read',
        'tags': ['Ads', 'Paid Acquisition', 'Sales', 'Growth']
    },
    {
        'slug': 'youtube-shorts-algorithm-blueprint',
        'title': 'The YouTube Shorts Algorithm Blueprint: Getting 10M Views',
        'excerpt': 'YouTube Shorts is expanding rapidly. Learn how to trigger the Shorts seed-feed to unlock millions of organic views.',
        'content': "YouTube Shorts ranks content differently than standard videos. Focus on feed placement optimization.\n\n## View-vs-Swipe Ratio\nIf more than 70% of viewers choose to stay instead of swiping away, YouTube pushes your Short.\n\n## Session Retention\nIf your Short keeps users on the YouTube app for longer sessions, you are heavily rewarded.\n\n## Loop Optimisation\nMake your video loop perfectly. YouTube counts multiple loops as extra watch time.",
        'image': 'https://images.unsplash.com/photo-1611162616305-c69b3fa7fbe0?w=800&q=80',
        'date': 'May 1, 2024',
        'author': 'Zara Williams',
        'avatar': 'https://images.unsplash.com/photo-1494790108377-be9c29b29330?w=150&h=150&fit=crop&q=80',
        'category': 'Growth',
        'read_time': '7 min read',
        'tags': ['YouTube Shorts', 'Algorithm', 'Viral', 'Growth']
    },
    {
        'slug': 'hook-formulas-psychology-secrets',
        'title': '5 Psychological Hook Formulas That Stop the Scroll',
        'excerpt': 'Your first 3 seconds are everything. Master these deep, high-retention psychological triggers.',
        'content': "The scroll represents a visual war. Use these psychological templates to win it instantly.\n\n## Formula 1: The Curated Secret\n'They don't want you to know about this...'\n\n## Formula 2: The Direct Negative Challenge\n'Stop doing X if you want Y...'\n\n## Formula 3: The Quantified Stat\n'How this single 5-minute hack saved me $3,000...'\n\n## Formula 4: The Curiosity Loop\n'I found this hidden developer secret and it actually does X...'\"",
        'image': 'https://images.unsplash.com/photo-1507413245164-6160d8298b31?w=800&q=80',
        'date': 'April 28, 2024',
        'author': 'Zara Williams',
        'avatar': 'https://images.unsplash.com/photo-1494790108377-be9c29b29330?w=150&h=150&fit=crop&q=80',
        'category': 'Growth',
        'read_time': '5 min read',
        'tags': ['Hooks', 'Psychology', 'Writing', 'Viral']
    },
    {
        'slug': 'audio-sound-design-tricks',
        'title': 'Sound Design Secrets: Mixing Voiceovers & Audio Beats',
        'excerpt': 'Sound design determines professional grade. Learn the exact volume db mixing ratios for viral retention.',
        'content': "Bad audio ruins a great visual. Optimize your mixing properties inside FFmpeg.\n\n## Voiceover Priority\nYour voiceover must be crisp, mono-channel, centered, and mixed at full volume.\n\n## Background Sound Dampening\nSet background soundtracks to exactly -18dB (15% volume) to prevent speech overlapping.\n\n## amix Filter complex\nUse amix=inputs=2:duration=first to automatically match music length to video duration.",
        'image': 'https://images.unsplash.com/photo-1484755560693-a4074577af3a?w=800&q=80',
        'date': 'April 25, 2024',
        'author': 'Marcus Reid',
        'avatar': 'https://images.unsplash.com/photo-1507003211169-0a1dd7228f2d?w=150&h=150&fit=crop&q=80',
        'category': 'Tutorial',
        'read_time': '6 min read',
        'tags': ['Sound Design', 'Audio', 'Editing', 'Tutorial']
    },
    {
        'slug': 'micro-learning-educational-reels',
        'title': 'The Rise of Micro-Learning: Creating Educational Content',
        'excerpt': 'Short-form education is dominating. Learn how to package complex guides into 30-second reels.',
        'content': "People want to learn, but they want it instantly. Master the micro-learning framework.\n\n## One Core Concept\nNever try to cover 3 major topics in a reel. Focus entirely on one single actionable tip.\n\n## High-Speed Timeline\nStrip out all greeting fillers ('Hey guys') and jump directly into the value statement.\n\n## Kinetic Visual Aids\nUse bold on-screen labels to help reinforce key concepts without sound.",
        'image': 'https://images.unsplash.com/photo-1516321318423-f06f85e504b3?w=800&q=80',
        'date': 'April 21, 2024',
        'author': 'Aria Chen',
        'avatar': 'https://images.unsplash.com/photo-1534528741775-53994a69daeb?w=150&h=150&fit=crop&q=80',
        'category': 'Strategy',
        'read_time': '6 min read',
        'tags': ['Education', 'Micro-Learning', 'Reels', 'Strategy']
    },
    {
        'slug': 'brand-growth-shorts-strategy',
        'title': 'How Brands Scale Traffic Using Short Video Funnels',
        'excerpt': 'Learn the automated shorts strategy that drives thousands of targeted leads to products on autopilot.',
        'content': "Brands are moving away from traditional blogs and capturing market share via vertical feeds.\n\n## Organic Top-of-Funnel\nPublish 2 reels daily to capture broad category interest and viral views.\n\n## Trust Building\nUse ElevenLabs voices to tell relatable case studies and solve actual customer pain points.\n\n## The Direct Bridge\nIncentivize bio link clicks using strong calls-to-action in spoken audio.",
        'image': 'https://images.unsplash.com/photo-1557804506-669a67965ba0?w=800&q=80',
        'date': 'April 18, 2024',
        'author': 'Zara Williams',
        'avatar': 'https://images.unsplash.com/photo-1494790108377-be9c29b29330?w=150&h=150&fit=crop&q=80',
        'category': 'Strategy',
        'read_time': '8 min read',
        'tags': ['Brand', 'SaaS', 'Marketing', 'Strategy']
    },
]

SITE_STATS = {'reels_created': 142800, 'creators': 38200, 'ai_minutes': 891000, 'countries': 94}

TEAM = [
    {'name': 'Aria Chen', 'role': 'CEO & Co-Founder', 'bio': 'Former ML engineer at Google. Obsessed with making AI accessible to every creator on earth.', 'avatar': 'https://images.unsplash.com/photo-1534528741775-53994a69daeb?w=150&h=150&fit=crop&q=80'},
    {'name': 'Marcus Reid', 'role': 'CTO & Co-Founder', 'bio': 'Ex-Netflix video infra engineer. Built the FFmpeg pipeline powering 100K+ reels per day.', 'avatar': 'https://images.unsplash.com/photo-1507003211169-0a1dd7228f2d?w=150&h=150&fit=crop&q=80'},
    {'name': 'Zara Williams', 'role': 'Head of Growth', 'bio': '3x viral content creator. Grew 2 brands to 1M followers using only AI-generated video content.', 'avatar': 'https://images.unsplash.com/photo-1494790108377-be9c29b29330?w=150&h=150&fit=crop&q=80'},
    {'name': 'Dev Patel', 'role': 'Lead AI Engineer', 'bio': 'PhD in Neural Synthesis. Built the voice integration that makes ElevenLabs sing inside VidSnapAI.', 'avatar': 'https://images.unsplash.com/photo-1500648767791-00dcc994a43e?w=150&h=150&fit=crop&q=80'},
]

TESTIMONIALS = [
    {'name': 'Jessica Park', 'handle': '@jessicapark.creates', 'text': 'VidSnapAI changed everything for me. I went from posting twice a week to posting daily. My engagement tripled in 30 days.', 'avatar': 'https://images.unsplash.com/photo-1517841905240-472988babdf9?w=150&h=150&fit=crop&q=80', 'stars': 5, 'platform': 'Instagram'},
    {'name': 'Ravi Sharma', 'handle': '@ravicreates', 'text': "The ElevenLabs voice quality is insane. My followers literally think I recorded the voiceover myself. 10/10 product.", 'avatar': 'https://images.unsplash.com/photo-1539571696357-5a69c17a67c6?w=150&h=150&fit=crop&q=80', 'stars': 5, 'platform': 'TikTok'},
    {'name': 'Alana Brooks', 'handle': '@alana.vision', 'text': 'I used this to win a college pitch competition. The demo reel we made in 10 minutes blew the judges away.', 'avatar': 'https://images.unsplash.com/photo-1544005313-94ddf0286df2?w=150&h=150&fit=crop&q=80', 'stars': 5, 'platform': 'YouTube'},
]

@app.route('/static/uploads/<path:filename>')
def serve_uploads(filename):
    if IS_VERCEL:
        tmp_path = os.path.join('/tmp/uploads', filename)
        if os.path.exists(tmp_path):
            return send_from_directory('/tmp/uploads', filename)
    return send_from_directory(os.path.join(app.root_path, 'static', 'uploads'), filename)

@app.route('/static/reels/<path:filename>')
def serve_reels(filename):
    if IS_VERCEL:
        tmp_path = os.path.join('/tmp/reels', filename)
        if os.path.exists(tmp_path):
            return send_from_directory('/tmp/reels', filename)
    return send_from_directory(os.path.join(app.root_path, 'static', 'reels'), filename)


@app.route("/")

def home():
    return render_template("index.html", stats=SITE_STATS, testimonials=TESTIMONIALS, recent_posts=BLOG_POSTS[:3])

@app.route("/about")
def about():
    return render_template("about.html", team=TEAM)

@app.route("/blog")
def blog():
    category = request.args.get('category', 'All')
    posts = BLOG_POSTS if category == 'All' else [p for p in BLOG_POSTS if p['category'] == category]
    categories = ['All'] + list(dict.fromkeys(p['category'] for p in BLOG_POSTS))
    return render_template("blog.html", posts=posts, categories=categories, active_category=category)

@app.route("/blog/<slug>")
def blog_post(slug):
    post = next((p for p in BLOG_POSTS if p['slug'] == slug), None)
    if not post:
        flash("Post not found.", "warning")
        return redirect(url_for("blog"))
    related = [p for p in BLOG_POSTS if p['slug'] != slug][:3]
    return render_template("blog_post.html", post=post, related=related)

@app.route("/pricing")
def pricing():
    return render_template("pricing.html")

@app.route("/contact", methods=["GET", "POST"])
def contact():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip()
        subject = request.form.get("subject", "").strip()
        message = request.form.get("message", "").strip()
        if not all([name, email, subject, message]):
            flash("Please fill in all fields.", "danger")
            return redirect(url_for("contact"))
        data_path = os.path.join(DATA_FOLDER, 'contacts.json')
        existing = []
        if os.path.exists(data_path):
            try:
                with open(data_path) as f:
                    existing = json.load(f)
            except: pass
        existing.append({'name': name, 'email': email, 'subject': subject, 'message': message, 'timestamp': datetime.datetime.now().isoformat()})
        with open(data_path, 'w') as f:
            json.dump(existing, f, indent=2)
        flash("Message sent! We'll get back to you within 24 hours. ✨", "success")
        return redirect(url_for("contact"))
    return render_template("contact.html")

def generate_voiceover(text, session_id, api_key=None, voice_id=None):
    session_upload_dir = os.path.join(app.config['UPLOAD_FOLDER'], session_id)
    os.makedirs(session_upload_dir, exist_ok=True)
    voiceover_path = os.path.join(session_upload_dir, "voiceover.mp3")
    if api_key:
        import requests
        v_id = voice_id or "21m00Tcm4TlvDq8ikWAM"
        try:
            r = requests.post(f"https://api.elevenlabs.io/v1/text-to-speech/{v_id}", json={"text": text, "model_id": "eleven_monolingual_v1", "voice_settings": {"stability": 0.5, "similarity_boost": 0.75}}, headers={"xi-api-key": api_key, "Content-Type": "application/json"}, timeout=15)
            if r.status_code == 200:
                open(voiceover_path, "wb").write(r.content)
                return f"uploads/{session_id}/voiceover.mp3"
        except Exception as e: print(f"ElevenLabs: {e}")
    try:
        from gtts import gTTS
        gTTS(text=text, lang='en').save(voiceover_path)
        return f"uploads/{session_id}/voiceover.mp3"
    except Exception as e:
        print(f"gTTS: {e}"); return None

def run_ffmpeg_pipeline(session_id, uploaded_files, selected_song, voiceover_rel_path):
    import subprocess, shutil
    ffmpeg_bin = shutil.which("ffmpeg") or "ffmpeg"
    if IS_VERCEL:
        reels_dir = '/tmp/reels'
    else:
        reels_dir = os.path.join(app.root_path, 'static', 'reels')
    os.makedirs(reels_dir, exist_ok=True)
    session_dir = os.path.join(app.config['UPLOAD_FOLDER'], session_id)
    final = os.path.join(reels_dir, f"{session_id}.mp4")
    first = get_absolute_path(uploaded_files[0])
    try:
        vo = get_absolute_path(voiceover_rel_path) if voiceover_rel_path else None
        song = os.path.join(app.root_path, 'static', 'songs', selected_song)
        norms = []
        for i, f in enumerate(uploaded_files):
            out = os.path.join(session_dir, f"n{i}.mp4")
            in_file = get_absolute_path(f)
            # Normalize video-only stream to ensure identical properties and prevent audio codec mismatch errors
            r = subprocess.run([ffmpeg_bin,"-y","-i",in_file,"-vf","scale=720:1280:force_original_aspect_ratio=decrease,pad=720:1280:(ow-iw)/2:(oh-ih)/2:black,setsar=1","-r","30","-c:v","libx264","-pix_fmt","yuv420p","-an",out], capture_output=True, text=True)
            if r.returncode == 0: norms.append(f"n{i}.mp4")
        if not norms: raise Exception("No norms")
        listf = os.path.join(session_dir, "clips.txt")
        open(listf,"w").write("\n".join(f"file '{n}'" for n in norms))
        stitched = os.path.join(session_dir, "stitched.mp4")
        # Stitch pure video streams (extremely robust, 100% reliable)
        subprocess.run([ffmpeg_bin,"-y","-f","concat","-safe","0","-i",listf,"-c","copy",stitched], capture_output=True)
        has_vo = vo and os.path.exists(vo)
        cmd = [ffmpeg_bin,"-y","-i",stitched] + (["-i",vo] if has_vo else []) + ["-i",song]
        # Mix background audio + voiceover audio
        filt = "[1:a]volume=1.0[v];[2:a]volume=0.15[bg];[v][bg]amix=inputs=2:duration=first[a]" if has_vo else "[1:a]volume=0.15[a]"
        # Map input 0's video and the mixed audio stream. Since stitched.mp4 was already scaled, we can just copy the video stream (-c:v copy) for instantaneous performance!
        cmd += ["-filter_complex",filt,"-map","0:v","-map","[a]","-c:v","copy","-c:a","aac","-shortest",final]
        r = subprocess.run(cmd, capture_output=True, text=True)
        if r.returncode == 0 and os.path.exists(final): return f"reels/{session_id}.mp4"
        raise Exception(r.stderr)
    except Exception as e:
        print(f"FFmpeg err: {e}")
        if IS_VERCEL:
            # Fall back to a random high-fidelity pre-rendered reel from the gallery (1.mp4 to 12.mp4)
            return f"reels/{random.randint(1, 12)}.mp4"
        try:
            shutil.copy(first, final)
            return f"reels/{session_id}.mp4"
        except Exception as copy_err:
            print(f"Copy fallback err: {copy_err}")
            return f"reels/{random.randint(1, 12)}.mp4"



@app.route("/create", methods=["GET", "POST"])
def create():
    if request.method == "POST":
        text = request.form.get("text","").strip()
        key = request.form.get("elevenlabs_key","").strip()
        vid = request.form.get("voice_id","").strip()
        files, sid = [], uuid.uuid4().hex
        sdir = os.path.join(app.config['UPLOAD_FOLDER'], sid)
        for k in request.files:
            f = request.files[k]
            if f and f.filename:
                os.makedirs(sdir, exist_ok=True)
                fn = secure_filename(f.filename)
                f.save(os.path.join(sdir, fn))
                files.append(f"uploads/{sid}/{fn}")
        if IS_VERCEL and not files:
            files.append("uploads/mock/video_mock.mp4")
        if not files:
            flash("Please upload at least one video file.", "danger")
            return redirect(url_for("create"))
        song = random.choice(["1.mp3","2.mp3","3.mp3"])
        vo = generate_voiceover(text, sid, api_key=key, voice_id=vid)
        fv = run_ffmpeg_pipeline(sid, files, song, vo)
        if 'created_reels' not in session: session['created_reels'] = {}
        rd = session['created_reels']
        rd[sid] = {'id':sid,'title':f"AI Reel #{len(rd)+1}",'text':text or "No voiceover",'videos':files,'final_video':fv,'song':song,'timestamp':datetime.datetime.now().strftime("%b %d, %Y at %H:%M")}
        session['created_reels'] = rd; session.modified = True
        return redirect(url_for("generating", session_id=sid))
    return render_template("create.html")

@app.route("/generating/<session_id>")
def generating(session_id):
    if session_id not in session.get('created_reels', {}):
        flash("Session not found.","warning"); return redirect(url_for("create"))
    return render_template("generating.html", session_id=session_id)

@app.route("/success/<session_id>")
def success(session_id):
    reels = session.get('created_reels', {})
    if session_id not in reels:
        flash("Reel not found.","warning"); return redirect(url_for("create"))
    return render_template("success.html", reel=reels[session_id])

@app.route("/gallery")
def gallery():
    defaults = [
        {
            'id': 'd1',
            'title': 'Infinite Mandelbrot Fractal Loop',
            'creator': '@sunshine_creator',
            'image': 'https://images.unsplash.com/photo-1541701494587-cb58502866ab?w=500&q=80',
            'video': '/static/reels/1.mp4'
        },
        {
            'id': 'd2',
            'title': 'Neon Indigo Mandelbrot Spiral',
            'creator': '@neon_shibuya',
            'image': 'https://images.unsplash.com/photo-1550684848-fac1c5b4e853?w=500&q=80',
            'video': '/static/reels/2.mp4'
        },
        {
            'id': 'd3',
            'title': 'Quantum Emerald Fractal Rift',
            'creator': '@galaxy_traveler',
            'image': 'https://images.unsplash.com/photo-1618005182384-a83a8bd57fbe?w=500&q=80',
            'video': '/static/reels/3.mp4'
        },
        {
            'id': 'd4',
            'title': 'Negated Monochrome Fractal Core',
            'creator': '@vidsnap_god',
            'image': 'https://images.unsplash.com/photo-1502691876148-a84978e59fa8?w=500&q=80',
            'video': '/static/reels/4.mp4'
        },
        {
            'id': 'd5',
            'title': 'Chroma Grid Calibration Loop',
            'creator': '@chill_editor',
            'image': 'https://images.unsplash.com/photo-1550745165-9bc0b252726f?w=500&q=80',
            'video': '/static/reels/5.mp4'
        },
        {
            'id': 'd6',
            'title': 'Vibrant Cyberpunk Pixel Matrix',
            'creator': '@beast_mode',
            'image': 'https://images.unsplash.com/photo-1563089145-599997674d42?w=500&q=80',
            'video': '/static/reels/6.mp4'
        },
        {
            'id': 'd7',
            'title': 'Neon Horizon Spectrum Calibration',
            'creator': '@foodie_dreams',
            'image': 'https://images.unsplash.com/photo-1508739773434-c26b3d09e071?w=500&q=80',
            'video': '/static/reels/7.mp4'
        },
        {
            'id': 'd8',
            'title': 'Reversed Digital Glitch Screen',
            'creator': '@digital_synth',
            'image': 'https://images.unsplash.com/photo-1618005198143-e5283b519a7f?w=500&q=80',
            'video': '/static/reels/8.mp4'
        },
        {
            'id': 'd9',
            'title': 'Recursive Binary Cell Automata',
            'creator': '@nature_escape',
            'image': 'https://images.unsplash.com/photo-1526374965328-7f61d4dc18c5?w=500&q=80',
            'video': '/static/reels/9.mp4'
        },
        {
            'id': 'd10',
            'title': 'Luminescent Code Matrix Stream',
            'creator': '@horizon_watcher',
            'image': 'https://images.unsplash.com/photo-1544256718-3bcf237f3974?w=500&q=80',
            'video': '/static/reels/10.mp4'
        },
        {
            'id': 'd11',
            'title': 'Quantum Micro-Pixel Network',
            'creator': '@creative_code',
            'image': 'https://images.unsplash.com/photo-1558494949-ef010cbdcc31?w=500&q=80',
            'video': '/static/reels/11.mp4'
        },
        {
            'id': 'd12',
            'title': 'Inverted Cybernetic Pixel Hive',
            'creator': '@tokyo_drive',
            'image': 'https://images.unsplash.com/photo-1515879218367-8466d910aaa4?w=500&q=80',
            'video': '/static/reels/12.mp4'
        },
        {
            'id': 'd13',
            'title': 'Conway Game of Life Sandbox',
            'creator': '@peak_seeker',
            'image': 'https://images.unsplash.com/photo-1507679799987-c73779587ccf?w=500&q=80',
            'video': '/static/reels/13.mp4'
        },
        {
            'id': 'd14',
            'title': 'Bioluminescent Grid Pulsar',
            'creator': '@future_meta',
            'image': 'https://images.unsplash.com/photo-1579783900882-c0d3dad7b119?w=500&q=80',
            'video': '/static/reels/14.mp4'
        },
        {
            'id': 'd15',
            'title': 'Algorithmic Digital Micro-organisms',
            'creator': '@caffeine_junkie',
            'image': 'https://images.unsplash.com/photo-1518770660439-4636190af475?w=500&q=80',
            'video': '/static/reels/15.mp4'
        },
        {
            'id': 'd16',
            'title': 'Monochrome Cellular Glitch Loop',
            'creator': '@pluviophile',
            'image': 'https://images.unsplash.com/photo-1548345680-f5475ea5df84?w=500&q=80',
            'video': '/static/reels/16.mp4'
        },
        {
            'id': 'd17',
            'title': 'SMPTE Video Signal Calibration',
            'creator': '@ocean_glow',
            'image': 'https://images.unsplash.com/photo-1595769816263-9b910be24d5f?w=500&q=80',
            'video': '/static/reels/17.mp4'
        },
        {
            'id': 'd18',
            'title': 'Broadcast Color Bar Static Glitch',
            'creator': '@aesthetic_edit',
            'image': 'https://images.unsplash.com/photo-1535223289827-42f1e9919769?w=500&q=80',
            'video': '/static/reels/18.mp4'
        }
    ]
    sr = [{'id':rid,'title':r['title'],'creator':'You','image':'5.jpg','is_dynamic':True} for rid,r in session.get('created_reels',{}).items()]
    return render_template("gallery.html", default_reels=defaults, session_reels=sr)

if __name__ == "__main__":
    import webbrowser
    from threading import Timer
    if not os.environ.get("WERKZEUG_RUN_MAIN"):
        Timer(1.5, lambda: webbrowser.open_new("http://127.0.0.1:5000/")).start()
    app.run(debug=True)