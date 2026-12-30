# The 10 video editing prompts

The exact words from the video. Say which video you mean ("use today.mp4 in this folder"), then paste a prompt.
Go in this order: sound first, then the picture, then the words on screen.

First time? Type `set up my free video stack` and Claude takes you through the tools one at a time.

## 1. Take the noise out

```
Clean up my voice and remove the background noise.
```

Takes out a fan, traffic and honking. Your voice stays yours. **Tool:** DeepFilterNet

## 2. Fix the room

```
Remove the clothes and the mess behind me and keep my room.
```

Or, if you don't like the room at all:

```
Cut me out and put me in a different room.
```

Film a few seconds of the empty room first, without moving the phone. **Tool:** IOPaint

## 3. Fix the light

```
Add some soft light to my face and take down the shine.
```

Ask for less if it starts to look like a filter. **Tool:** MediaPipe

## 4. Cut the fumbles

```
Find my fumbles and repeated lines and show me the list before you cut anything.
```

When you fumble, don't stop recording. Pause, say the line again and carry on. Read the list before you say yes.
**Tool:** faster-whisper

## 5. Words behind you

```
Bring these words from both sides and land the last one behind my head.
```

Add the words you want on the next line. You don't need a green screen. **Tool:** RobustVideoMatting

## 6. Move the camera

```
Move the camera slowly towards me like it's on a slider.
```

Best on short moments with some space behind you. **Tool:** Video Depth Anything

## 7. Add graphics

```
Turn what I just said into three simple animated cards.
```

Not happy with them? Say "make the cards bigger" or "slow them down". **Tool:** HyperFrames

## 8. Add captions

```
Put every word on screen exactly when I say it.
```

Check the names before you post. **Tool:** Remotion

## 9. Show a web page

```
Open this page, film a slow scroll and put the source in the corner.
```

Paste the link on the next line. **Tool:** Playwright

## 10. Make the thumbnail picture

```
Find a moment where I look good and cut me out for a thumbnail.
```

Put a simple background behind you and add three or four big words. **Tool:** rembg

## Last step: put it together

```
Put it all together and give me the final video.
```

**Tool:** FFmpeg

## Good to know

- Try each prompt on 5 seconds of your video first, then do the whole thing.
- Your original recording is never changed. Claude saves a new file next to it.
- Everything runs on your own computer, so a long video takes a while.
