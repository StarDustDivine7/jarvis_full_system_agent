# 🌐 Browser Control Guide

## Overview

Jarvis can now fully interact with web browsers - click on videos, scroll pages, navigate back/forward, and control YouTube playback.

## YouTube Music Workflow

### Example: "Play Bollywood Music"

```
You: "Jarvis"
Jarvis: "Yes, I'm listening"

You: "Open YouTube and play Bollywood music"
Jarvis: "Opening YouTube and searching for Bollywood music..."
[YouTube opens with search results]
Jarvis: "Playing first video"
[First video starts playing]

You: "I don't like this song"
Jarvis: "Going back to search results..."
[Browser goes back]
Jarvis: "Scrolling to see more videos..."
[Page scrolls down]
Jarvis: "Playing another video"
[Different video plays]

You: "Yes, I like this one"
Jarvis: "Great! Enjoy the music"
```

## Available Browser Controls

### Navigation
- **"Go back"** - browser_back()
- **"Go forward"** - browser_forward()
- **"Refresh page"** - refresh_page()
- **"Open new tab"** - new_tab()
- **"Close tab"** - close_tab()

### Scrolling
- **"Scroll down"** - scroll_page("down", 3)
- **"Scroll up"** - scroll_page("up", 3)
- **"Scroll down more"** - scroll_page("down", 5)

### Clicking
- **"Click at 500 300"** - click_on_screen(500, 300)
- **"Click on first video"** - youtube_play_first_video()

### Keyboard
- **"Press space"** - press_key("space")
- **"Press enter"** - press_key("enter")
- **"Press escape"** - press_key("escape")
- **"Type hello"** - type_text("hello")

### YouTube Specific

#### Playback Control
- **"Play"** / **"Pause"** - youtube_play_pause()
- **"Next video"** - youtube_next_video()
- **"Previous video"** - youtube_previous_video()

#### Volume Control
- **"Volume up"** - youtube_volume_up()
- **"Volume down"** - youtube_volume_down()

#### Display
- **"Fullscreen"** - youtube_fullscreen()
- **"Exit fullscreen"** - youtube_fullscreen() (toggles)

## Common Scenarios

### Scenario 1: Find and Play Specific Music

```
You: "Play Arijit Singh songs on YouTube"

Jarvis will:
1. Open YouTube with search "Arijit Singh songs"
2. Click on first video
3. Start playing

If you don't like it:
You: "I don't like this, play another one"

Jarvis will:
1. Go back to search results
2. Scroll to see more videos
3. Click on a different video
```

### Scenario 2: Control Playback

```
You: "Pause the video"
Jarvis: "Pausing video"
[Video pauses]

You: "Make it louder"
Jarvis: "Increasing volume"
[Volume increases]

You: "Make it fullscreen"
Jarvis: "Entering fullscreen"
[Video goes fullscreen]
```

### Scenario 3: Browse Multiple Videos

```
You: "Show me more videos"
Jarvis: "Scrolling down to show more videos"
[Page scrolls]

You: "Go back"
Jarvis: "Going back"
[Browser goes back]

You: "Play the third video"
Jarvis: "Clicking on third video"
[Clicks and plays]
```

## Tips for Best Results

### 1. Be Specific
❌ "Play music"
✅ "Open YouTube and play Bollywood music"

### 2. Give Feedback
- Say "I like this" or "I don't like this"
- Jarvis will learn your preferences

### 3. Use Natural Language
- "I don't like this song, play another one"
- "This is too loud, turn it down"
- "Go back and try a different video"

### 4. Wait for Actions
- Jarvis will tell you what it's doing
- Wait for "Playing video" before giving next command
- Pages need time to load

## Advanced Usage

### Get Screen Coordinates

```
You: "What's my screen size?"
Jarvis: "Screen size: 1920x1080 pixels"

You: "Click at center of screen"
Jarvis: [Calculates 960, 540 and clicks]
```

### Chain Multiple Actions

```
You: "Open YouTube, search for meditation music, play first video, and make it fullscreen"

Jarvis will:
1. Open YouTube
2. Search for "meditation music"
3. Click first video
4. Enter fullscreen mode
```

### Navigate Complex Pages

```
You: "Scroll down three times"
Jarvis: [Scrolls down 3 times]

You: "Click at position 800 400"
Jarvis: [Clicks at that position]

You: "Press space"
Jarvis: [Presses space key]
```

## Troubleshooting

### Video Not Playing

**Problem**: Jarvis opens YouTube but doesn't play video

**Solution**:
```
You: "Click on the first video"
# or
You: "Play first video"
```

### Wrong Video Playing

**Problem**: Not the video you wanted

**Solution**:
```
You: "Go back"
You: "Scroll down"
You: "Play another video"
```

### Can't Find Element

**Problem**: Jarvis can't click on something

**Solution**:
```
You: "What's my screen size?"
# Then calculate position manually
You: "Click at 500 300"
```

### Page Not Loaded

**Problem**: Action happens too fast

**Solution**:
- Wait a few seconds after opening page
- Say "Wait" or "Hold on"
- Then give next command

## Keyboard Shortcuts Reference

### YouTube Shortcuts (when video is playing)
- **Space**: Play/Pause
- **K**: Play/Pause (alternative)
- **J**: Rewind 10 seconds
- **L**: Forward 10 seconds
- **M**: Mute/Unmute
- **F**: Fullscreen
- **Shift+N**: Next video
- **Shift+P**: Previous video
- **Up Arrow**: Volume up
- **Down Arrow**: Volume down
- **Left Arrow**: Rewind 5 seconds
- **Right Arrow**: Forward 5 seconds
- **0-9**: Jump to 0%-90% of video

### Browser Shortcuts
- **Cmd+T** (Mac) / **Ctrl+T** (Win/Linux): New tab
- **Cmd+W** / **Ctrl+W**: Close tab
- **Cmd+[** / **Alt+Left**: Back
- **Cmd+]** / **Alt+Right**: Forward
- **Cmd+R** / **Ctrl+R**: Refresh

## Example Commands

### Music Discovery
```
"Open YouTube and play Bollywood music"
"I don't like this, play another one"
"This is good, make it louder"
"Make it fullscreen"
"Pause for a moment"
"Resume playing"
```

### Video Navigation
```
"Go back to search results"
"Scroll down to see more videos"
"Play the first video"
"Skip to next video"
"Go to previous video"
```

### Volume & Display
```
"Turn up the volume"
"Turn down the volume"
"Make it fullscreen"
"Exit fullscreen"
"Mute the video"
```

## Learning System

Jarvis learns from your interactions:
- Remembers which videos you liked
- Learns your music preferences
- Improves click accuracy over time
- Adapts to your browsing patterns

View learning insights:
```
# In text mode
You: insights
```

## Safety Features

- **Failsafe**: Move mouse to corner to abort
- **Pause**: 0.3s delay between actions
- **Confirmation**: Asks before dangerous operations
- **Logging**: All actions logged for review

## Limitations

1. **Visual Recognition**: Can't "see" page content (yet)
   - Uses approximate positions
   - May need manual coordinates

2. **Page Load Times**: Needs time for pages to load
   - Wait 2-3 seconds after opening page
   - Be patient with slow connections

3. **Dynamic Content**: Page layouts vary
   - First video position may differ
   - May need to adjust coordinates

4. **Browser Differences**: Works best with Chrome/Firefox
   - Some shortcuts may vary
   - Test with your browser

## Future Improvements

- [ ] Computer vision for element detection
- [ ] OCR for reading page text
- [ ] Automatic wait for page load
- [ ] Smart video selection based on preferences
- [ ] Playlist management
- [ ] Download videos
- [ ] Screenshot and analysis

---

**Ready to control your browser with voice!** 🎤

Say "Jarvis, open YouTube and play some music" and enjoy! 🎵
