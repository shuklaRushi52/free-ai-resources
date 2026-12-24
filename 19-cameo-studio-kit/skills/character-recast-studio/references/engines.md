# Engines

Prices are fal list prices, checked on 20–22 Dec 2026. `recast.py quote` has them built in, discount included.
Prices change: check the model page on fal.ai before a big run.

## 1. HappyWan standard video edit (first choice)

- Endpoint `alibaba/happy-wan/edit-video` (Alibaba "HappyWan", the model the viral Shorts' creators credit).
- **Proven:** a 10 s dance clip from a film song became Doctor Doom and Thor at 1920×1080, true 24 fps (237/237
  distinct frames), in perfect sync, with the crowd recast. It took about 11 minutes on fal and cost about $2.
- Limits: the clip plus any reference videos total ≤45 s per pass. Up to 50 reference images. 480p, 720p or 1080p.
- Inputs: `prompt` (call the clip "Video 1" and the pictures "Image 1", "Image 2" and so on, in list order),
  `video_url`, `reference_image_urls`, optional `reference_video_urls` and `reference_audio_urls`, `resolution`,
  `audio` (true), `enable_safety_checker`.
- Price: $0.05, $0.10 or $0.20 per second (480p, 720p, 1080p), charged on the source seconds **and** the output
  seconds. 10 s at 1080p is $4 list. **It's 50% off until 2027-01-14 00:00 UTC**: about $2 per 10 s, about $9 for
  45 s.
- Known flaws: a few far-background people may stay as filmed in wide shots; burned-in channel logos survive; the
  output's own audio isn't the song, so `finish` puts the source audio back.

## 2. HappyWan Prime (only if the user asks for 4K)

- Endpoint `alibaba/happy-wan/prime/edit-video`. Same inputs, adds 4K.
- **Blocked in the test:** the same input as the standard run returned `content_policy_violation` /
  `model_moderated`. Expect it to refuse famous characters.
- Price: output $0.068/$0.14/$0.28/$0.51 per s (480p/720p/1080p/4K) plus source $0.0408/$0.084/$0.168/$0.31 per s,
  50% off until 2027-01-14.

## 3. Kling 4.0 Edit (the fallback when HappyWan blocks)

- Endpoint `kling/v4/video-to-video/edit`, on the same fal account.
- Inputs: `prompt` (call the clip **@Video1** and the pictures **@Image1**, @Image2…; `recast.py run --engine
  kling4` converts HappyWan-style prompts automatically), `video_url`, `image_urls`, `keep_audio` (true),
  `resolution` (720p, 1080p, 4k). Optional: `elements` (up to 7 saved characters), `video_urls` (up to 4
  references, 30 s in total), `voice_ids`, start/middle/end frame images, `duration`, `hdr`, `aspect_ratio`.
- Source limits: 3–30.05 s, at least 700×700 px, aspect 0.4–2.5, 23.9–60 fps, ≤300 MB. A 1080p 16:9 clip is fine;
  a 720p one fails the 700 px rule only if it's narrower than 700 on a side.
- Price: $0.094, $0.141 or $0.329 per billable second (720p, 1080p, 4K). Billable seconds = input + output, at
  least 2× the output. **About $2.82 per 10 s at 1080p**; a 30 s pass is about $8.46.
- In the relay test it passed Spider-Man where HappyWan refused him. Judge the preview the same way.

## Other routes, and why this kit doesn't use them

| Route | Why not |
|---|---|
| Higgsfield Recast / GenJutsu | Subscription only, no free trial; a 10 s 1080p swap works out at about $6–10 of plan credits (Dec 2026), and the credits reset every month |
| OpenJutsu (open source, built on MiniMax H3 open weights) | Recasts only the main 1–4 people (the crowd stays as filmed), 768p, and the H3 licence excludes several regions, outputs included |
| SCAIL-2 (open, Wan-based) | Good single-person swap, but 512–704p and one person: no crowd, no set |

## fal mechanics (what recast.py does)

1. Upload: POST `https://rest.fal.ai/storage/upload/initiate?storage_type=fal-cdn-v3` with
   `{"file_name", "content_type"}` → `{upload_url, file_url}`, then PUT the bytes to `upload_url`.
2. Queue: POST `https://queue.fal.run/<endpoint>` → `request_id`, `status_url`, `response_url`. Poll the status
   every 15 s until it is `COMPLETED`, then GET the response: `video.url`.
3. A block shows up as an error on the response (`content_policy_violation`, "flagged", "model_moderated"), which
   `run` turns into exit code 3.
4. The result is downloaded with curl, then the uploads are deleted
   (`POST https://rest.fal.ai/storage/files/delete {"file_url"}`) unless you pass `--keep-uploads`.
5. Auth header `Authorization: Key $FAL_KEY`, passed in a curl config on stdin so it never shows in a process list.
