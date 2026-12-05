# Types of Girlfriends — 3D shorts

Short, vertical (1080×1920, 60 fps) 3D comedy shorts about relatable couple moments with one quietly impossible twist. Starring Theo and Mia.

## Episodes

| # | Episode | Video |
|---|---|---|
| 1 | The "give me 5 minutes" one | [gf-01-give-me-5-minutes.mp4](exports/gf-01-give-me-5-minutes.mp4) |
| 2 | The "I'm not hungry" one | [gf-02-not-hungry.mp4](exports/gf-02-not-hungry.mp4) |
| 3 | The "I'm not even cold" one | [gf-03-not-even-cold.mp4](exports/gf-03-not-even-cold.mp4) |
| 4 | The "I can hear you from 3 rooms away" one | [gf-04-three-rooms-away.mp4](exports/gf-04-three-rooms-away.mp4) |
| 5 | The "I remember what you said in 2019" one | [gf-05-march-4th-2019.mp4](exports/gf-05-march-4th-2019.mp4) |
| 6 | The "her bag holds everything" one | [gf-06-her-bag.mp4](exports/gf-06-her-bag.mp4) |
| 7 | The "just looking" one | [gf-07-just-looking.mp4](exports/gf-07-just-looking.mp4) |
| 8 | The "cold feet" one | [gf-08-cold-feet.mp4](exports/gf-08-cold-feet.mp4) |
| 9 | The "one more episode" one | [gf-09-one-more-episode.mp4](exports/gf-09-one-more-episode.mp4) |
| 10 | The "I'm fine" one | [gf-10-im-fine.mp4](exports/gf-10-im-fine.mp4) |
| 11 | The "keep going" (parking) one | [gf-11-keep-going.mp4](exports/gf-11-keep-going.mp4) |
| 12 | The "can I have a bite" one | [gf-12-one-bite.mp4](exports/gf-12-one-bite.mp4) |

Profile pictures: [channel avatar](exports/profile-picture.png) · [happy](exports/profile-happy.png) · [annoyed](exports/profile-annoyed.png)

## Make or edit the videos

Open [`gf-shorts-studio.html`](gf-shorts-studio.html) in Chrome or Edge (it needs an internet connection for the 3D engine), pick an episode and press **Record & download** to render an MP4.

- Dialogue and voices: edit `make_voices.py`, then run `py -m pip install edge-tts` and `py make_voices.py --force` to rebuild `voices.js`.
- Scripts and ideas for more episodes: [`girlfriend-shorts-scripts.md`](girlfriend-shorts-scripts.md).

Voices are generated with Microsoft neural text-to-speech voices; characters, scenes and animation are rendered in the browser with three.js.
