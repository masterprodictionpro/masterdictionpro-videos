# Master Diction Pro - video queue

- `videos/` - ready-to-post 9:16 tongue-twister videos (public raw URLs are used by Facebook/Instagram).
- `captions.txt` - caption + hashtags for each video, keyed by file name.
- `posted.log` - one line per video already posted (file | date | post ids). Post the first video in `videos/` (sorted by name) that is not in this log.
- `make_videos.py` - renders new batches (edit the RAW list; outputs to /home/claude/out). `python3 make_videos.py 21 22` renders only those numbers.
- Videos 01-29 (old long style, 15-25s): every video starts with a 1.5s hook screen (big text per level, see HOOKS) to cut early swipe-aways. The hook shows "DAY N" (N = video number) and a follow line. Videos 04-20 were re-rendered with it on 2026-11-23; 01-03 were posted without it.
- `music.py` - original background music made from code (no samples, no license needed); make_videos.py adds it to every video.
- Captions from video 04 on: "Day N of the daily tongue twister!" + level line + a 💡 pronunciation tip + comment ask + follow ask; hashtags include #ESL #speakenglish #englishspeaking.
- SHORT style from video 30 on (changed 2026-12-19, Wagner's idea): 4-6 second videos (EASY 4s, MEDIUM/HARD 5s, SUPER HARD 6s), tongue twister on screen from the first frame, no hook screen, "SAY IT 3X FAST!" header. Twisters must be short: 8-12 words. Reason: on the long videos people left after 2-3 seconds; short videos get watched to the end and replayed.
- `archive_long/` - the old long versions of 30-40 (never posted, replaced by short versions). Not part of the queue.
- Captions from video 30 on add "Say it 3 times fast, then watch it again!" after the "Day N" line.
- ALTERNATE short and long (Wagner, 2026-12-19): from 30 on, odd numbers are LONG twisters (20-30 words), even numbers are SHORT twisters (8-12 words). Each new batch keeps this pattern. make_videos.py gives any twister over 14 words a 7-second video with the header "READ IT ALL IN TIME!" - the video stays short on purpose, so people pause or watch again. Their caption says "Can you read it all before it ends? Watch it again!" instead of "Say it 3 times fast, then watch it again!".
- `youtube.log` - one line per video uploaded to YouTube (file | date | YT video id). YouTube started on 2026-12-19 and catches up from Day 1 in order, up to 2 uploads a day (Wagner's choice). Windsor.ai's free plan allows only 1 YouTube upload a day (resets at midnight Pacific); if that limit error comes back, stop YouTube for that day - it is not a failure. YouTube settings: public, made_for_kids false, category 27 (Education), title "Tongue Twister Day N (LEVEL) - Can you say it without tripping? #shorts", description = caption + hashtags + #shorts.
