# 16 · Voicebox setup guide (Windows): clone your voice for free

One page to get Voicebox, a free and open-source voice studio, running on your own PC. You'll clone your voice, make it speak in other languages, and use hold-to-talk dictation. Everything runs on your machine. Checked against Voicebox **v0.7.3** (released 11 Dec 2026).

Clone only your own voice, or a voice whose owner has said yes.

---

## 1. Install (5 minutes)

1. Go to **https://voicebox.sh** and click **Download → Windows 64-bit (MSI)**. The same installer is on GitHub at https://github.com/jamiepine/voicebox/releases/latest (`Voicebox_0.7.3_x64_en-US.msi`).
2. Run the installer and open Voicebox.
3. **NVIDIA graphics card?** Voicebox downloads its CUDA (GPU) version from inside the app. Let it finish, because it's much faster.
   **No NVIDIA card?** It still works on the CPU, just slower. Pick **LuxTTS** for English (it is light and quick on CPU).
4. The first time you use an engine, Voicebox downloads that model. Stay online for that one download. After that it works offline.

Mac: same steps with the macOS download. Linux: https://voicebox.sh/linux-install

---

## 2. Record a clean sample (the part that decides the quality)

Voicebox can clone from as little as **3 seconds**, but a clean **15–20 second** sample sounds far more like you. The record button takes up to 30 seconds.

- Quiet room, no fan or music. Phone or headset mic is fine; hold it a hand's width from your mouth.
- Talk the way you want the clone to sound: normal speed, normal energy.
- No long pauses, no laughing, no "umm".

**Read this out loud (about 20 seconds):**

> Hi, this is my voice on a normal day. I'm reading this slowly and clearly, so the app can learn how I sound. Some words go up, some go down, and that's fine. I like coffee in the morning, quiet music at night, and short emails. One, two, three, four, five. Thanks for listening.

It mixes rising and falling sentences, a list and numbers, so the clone hears a bit of everything.

---

## 3. Make the clone

1. Click **Create Voice** (or **Clone voice**).
2. Pick **Record** and read the script above. You can also **Upload** a WAV, MP3, FLAC or WebM file.
3. In **Reference Text**, paste the **exact** words you said. If you read the script, paste the script. This matters: a mismatch makes the clone drift.
4. Give it a name, pick the language you spoke in, and click **Create Profile**.

---

## 4. Make it talk

1. Pick your profile, type a line in the generate box and press the generate button.
2. Choose the engine for the job:

| You want | Pick this engine |
|---|---|
| Best clone of you in English | **Qwen3-TTS 1.7B** (0.6B if your GPU is small) |
| Another language (Hindi, Arabic, Swedish, Turkish and more: 23 in total) | **Chatterbox Multilingual** |
| Fast and light, English only, or no GPU | **LuxTTS** |
| A ready-made voice, no cloning | **Kokoro** or **Qwen CustomVoice** presets |

3. Long scripts are fine. It splits text up to 50,000 characters for you.
4. **Stories** (left menu) puts several voices on one timeline: drag clips, trim, and export a podcast or a story as one audio file.

---

## 5. Hold-to-talk dictation

1. Open **Settings** and turn on the dictation hotkey.
2. On Windows, hold **Ctrl + Alt**, talk, and let go. You can change the keys in Settings.
3. On a Mac the text pastes straight into the app you're typing in. On Windows it goes into the focused text box or your clipboard (press **Ctrl + V** if it doesn't appear).

---

## 6. Bonus: give Claude Code your voice

Voicebox has a built-in MCP server, so Claude Code can speak to you in your cloned voice (for example, "done" when a long task finishes). With Voicebox open, run:

```
claude mcp add --transport http voicebox http://127.0.0.1:17493/mcp --header "X-Voicebox-Client-Id: claude-code"
```

Then in **Voicebox → Settings → MCP**, pick which voice Claude Code uses, and ask Claude: *"When you finish a task, say 'done' out loud with voicebox_speak."*

---

## If something's off

| Problem | Fix |
|---|---|
| The clone sounds like someone else | Re-record 15–20 s in a quieter room and check the Reference Text matches word for word |
| Very slow | Let the CUDA download finish (NVIDIA), or switch to LuxTTS / Qwen3-TTS 0.6B |
| Wrong accent in another language | Use Chatterbox Multilingual and set the language to the one you're generating |
| Dictation text doesn't show up | Click into the text box first; on Windows, press Ctrl + V |

Sources: voicebox.sh and the project README (github.com/jamiepine/voicebox, MIT licence).
