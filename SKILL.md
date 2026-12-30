# YouTube to Japanese Commentary Markdown

## Prepare and verify the video

- Take the YouTube URL from the user and extract the video ID from it.

- When the user gives multiple URLs, process them one at a time in the order given. Skip only a video that fails the eligibility checks below (original audio in a language other than Japanese or English, no captions, private, age restricted or deleted), report the reason for that one video, and continue with the rest instead of stopping the whole batch.

- Support Japanese and English original audio. Take the transcript in the video's original language, and always write the commentary markdown in Japanese, whatever the video's language.

- For a video whose original audio is neither Japanese nor English, proceed only when the user explicitly asks for that language in that run, and still write the commentary in Japanese unless the user asks for another commentary language.

- Open the video in a live browser with `browser.browse` and confirm the page plays without a private, age restricted or deleted error.

- Record the full title, the channel name, the duration and the chapter list from the description.

- Check the player settings and continue only when the audio track shows Japanese or English as the original language. When the settings have no audio track item, judge the original language from the caption track label together with the title and description, and record that basis in the proofreading log.

- Stop and tell the user when the original audio is neither Japanese nor English and they did not ask for another language. In a multi-URL batch, skip that video, report the reason, and continue with the remaining videos.

## Get the transcript

- Use the Wave internal API as the default route, through the bundled client `scripts/wave_transcript.py` in this skill directory: `python3 scripts/wave_transcript.py "<video URL>" --lang ja` (or `--lang en`). It posts to `https://wave.co/api/tools/youtube-transcript` with the language explicitly set to the video's original language (Japanese or English), because leaving the language unset returned an English transcript for a Japanese video in the 2026-12-04 test. Verified on 2026-12-31: no login, cookie, token or CSRF was required, and the response carries `videoId`, `language`, `available` languages and timestamped `segments`. This is an internal endpoint, not Wave's official API, so it may change without notice; when it fails, use the fallbacks below instead of retrying in a loop.

- Extract the full transcript with its timestamps and keep the raw text unchanged as the working source. With the API client, the raw text is its timestamped line output; save it as the raw transcript file before proofreading. Note that Wave's transcript is the YouTube captions themselves (including auto generated ones), merged into segments; it is not an independent speech recognition, so caption errors remain and proofreading is still required.

- When the API route fails, fall back to the Wave transcript tool in the browser at https://wave.co/ja/tools/youtube-transcript, setting the language explicitly to the original language and preferring the txt download retrieved in the cloud browser. Fall back to the YouTube transcript panel only when Wave (API and browser tool) is unavailable, hits its limit, or returns no transcript for the video. Open the panel from the description area and select the transcript in the video's original language (Japanese or English), including the auto generated one. Do not fetch multiple routes just to compare them.

- Respect the Wave limit (the tool page states 30 uses per browser per day; how the API route counts toward it is unverified) and tell the user when that limit forces a fallback or blocks acquisition. Space out batch requests instead of firing them in parallel.

- Record the acquisition route in the proofreading log for every run: which route was used (Wave API, Wave browser tool, or YouTube panel), the reason when a fallback was used, how the raw text was obtained (API client output, retrieved download or screen transcription), the language setting used, and the raw line count.

- Skip the direct `youtube-transcript-api` route from this machine, because a test on 2026-12-04 failed with a proxy connection error before any transcript data returned.

- Stop and tell the user when the video has no captions, is private or is age restricted, instead of inventing a transcript. In a multi-URL batch, skip that video, report the reason, and continue with the remaining videos.

## Proofread the transcript

- Proofread every transcript before saving it, because Japanese auto generated captions on the test video carried an error in roughly every one to two lines.

- For a Japanese transcript, load the known error patterns from [references/proofreading-dictionary.md](references/proofreading-dictionary.md) and check each pattern against its context before replacing anything. The dictionary covers Japanese captions only; for an English transcript, check homophones, proper nouns and numbers against the title, description and on-screen text instead.

- Replace a word only when the surrounding sentence, the video title, the description or an on screen caption supports the correction.

- Check proper nouns against the channel name, the video title, the description and on screen text, and fix names that the captions split, shorten or never render correctly.

- Replacing a captioned proper noun with a different entity's name (for example captions reading one organization's name where the context points to another) changes who the claim is about, so treat it separately from ordinary word correction. Replace it without a flag only when the audio itself was checked and confirms the replacement. Without an audio check, the captions may be misrecognizing the name or the speaker may actually have misspoken, and the two cannot be told apart from text alone: write the contextually intended name followed by a flag in the form [要確認: captions say "<captioned name>"; context suggests "<intended name>"], and record the judgment and its grounds in the proofreading log. The commentary may use the contextually intended name, as long as the log records that the replacement was not audio-confirmed.

- Check every number against its context, nearby calculations and on screen slides, because caption errors in numbers change the facts.

- Mark a number or name you cannot verify with [要確認] in the text and list it in the proofreading log, instead of silently changing it or dropping it.

- Join the short caption chunks into sentences, repair punctuation, remove stray spaces inside words and break the text into paragraphs at chapter boundaries.

- Keep timestamps at the start of each paragraph by default, and remove them only when the user asks for plain text without timestamps.

- Write a short proofreading log that lists each correction you made and each item you flagged, and always includes the acquisition record (route, fallback reason if any, how the raw text was obtained, language setting, raw line count) and every proper-noun replacement to a different entity with whether it was audio-confirmed. Save it locally under `~/workspace/transcripts/` as `<sanitized title>_<video ID>_proofreading-log.md`, keep it out of the transcript itself, and do not deliver it to the user unless they ask for it.

- Never add content the speaker did not say, and never present the proofread text as error free when flagged items remain.

## Write the commentary markdown

- Write a commentary markdown file from the proofread transcript as a standard output of every run, alongside the txt file. Write the commentary in Japanese even when the video and transcript are in English: translate the speaker's claims faithfully, keep numbers unchanged, and give each proper noun in its original spelling at first mention, adding an established Japanese rendering when one exists.

- Name the file with the full video title and the .md extension, and save it under `~/workspace/transcripts/`. Sanitize the title for use in a file name first: replace each of `/ \ : * ? " < > |` and any control character with an underscore, and trim leading and trailing spaces and dots. Apply the same sanitization to every file name built from the title. When a commentary file with the same name already exists for a different video ID, append `_<video ID>` before the .md extension instead of overwriting that other video's file.

- Start the file with a single topic tag line with no spaces, chosen from the video's central topic (such as #投資 for an investment video; use the tag the user specified when they give one), a blank line, a date line in the form date: YYYY-MM-DD carrying the date the commentary was created in the user's local timezone, a URL line with the video URL the user gave, a blank line, a separator line of 43 ━ characters, a blank line, and the heading Muse の回答.

- Open the commentary with the conclusion first, stating the speaker's central claim in bold before any detail.

- Follow the flow of the video in time order after the opening, and give each chapter a Japanese heading that names its content and carries its start timestamp. When the video's own chapter titles are in English, put the original chapter title in parentheses after the Japanese heading.

- Keep paragraphs short, put the key claims in bold, and carry numbers inside the narrative instead of isolating them in tables in the main body.

- Write the casual chat chapters briefly and keep promotions and self introductions to the minimum a reader needs for context.

- Paraphrase in your own words and keep any direct quote from the transcript to a short phrase.

- Cross check every number and proper noun in the commentary against the proofread transcript before using it, including numbers that arrive in a draft from the user or from another AI.

- Correct an error in the commentary when evidence inside the video supports the correction, such as a later restatement, an on screen caption or a calculation that only works one way, and record the correction and its grounds in the proofreading log.

- Fill a gap that a calculation can restore only as a labelled calculated value, and say plainly that the speaker did not state that number.

- Present a claim that no outside source can verify, such as the contents of a private institutional report, as the speaker's claim, attributed to the speaker in the narrative, and note it as unverified in the proofreading log.

- Leave out any passage that cannot be reconstructed, instead of inventing text for it, and record it as unused in the proofreading log.

- End the commentary with the narrative body, followed by a blank line and a final separator line of 43 ━ characters (━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━) as the very last line of the file. Do not append a table of key numbers, a glossary, an evaluation of the speaker's claims or a verification memo after or before that separator, because the user found those sections unnecessary on 2026-12-04 and removed them from the standard format.

- Record in the proofreading log, for every [要確認] item, how the commentary handled it and on what evidence, so the audit trail lives in the log instead of in the commentary file.

## Deliver the commentary markdown

- Create `~/workspace/transcripts/` first when it does not exist.

- Save the proofread transcript as a txt file under `~/workspace/transcripts/` with a file name built from the sanitized video title, the video ID and the transcript language code (ja for Japanese, en for English). The txt, the raw transcript and the proofreading log are local working files only; do not deliver them unless the user asks for them.

- Save the commentary markdown under `~/workspace/transcripts/`, and copy the deliverable into `~/workspace/your_files/` so it also appears in the Library for download. When a file with the same name already exists in `~/workspace/your_files/`, check its URL line: overwrite it only when it is the same video, and append `_<video ID>` before the .md extension when it belongs to a different video.

- Deliver the commentary markdown only, as a chat attachment the user can download in the Muse UI. Do not save anything to Google Drive.

- When exactly one video succeeded, attach its .md file as-is. When two or more succeeded, pack only their commentary markdown files into a single flat zip named `youtube-md_YYYY-MM-DD.zip` (the creation date in the user's local timezone; append `_HHMMSS` when that name already exists in `~/workspace/your_files/`), place the zip in `~/workspace/your_files/`, verify its file list before attaching, and attach the zip instead of the individual files. Inside the zip, keep each file's commentary name, appending `_<video ID>` where names would collide.

- When no video succeeded, attach nothing and report the reason for each skipped video.

## Report the result

- Report the video title, the transcript language, that the commentary is in Japanese, and the name of the attached file (the .md file, or the zip and the markdown files inside it). For a multi-URL batch, report each processed video this way and list each skipped video with its reason.

- Summarize the proofreading with the number of corrections made and the number of items flagged as [要確認].

- Name any flagged number or proper noun the user should check first.

## Available connectors

- No connector is needed for delivery: the commentary markdown is attached in chat and copied to `~/workspace/your_files/` for the Library. Use `muse.connector_search` to find other connectors and `muse.skill_search` to find related skills when a run needs something else.

- If nothing here fits, look on the web for a maintained API or MCP server and set it up with [Custom Connectors and MCPs](/opt/muse/skills/custom-connector-setup/SKILL.md), or build a custom connector.

## Websites

- [YouTube](https://www.youtube.com/) for the video page, the player language check and the transcript panel. Carry the exact video URL into the browser task and verify the title, channel and audio track there.

- [Wave YouTube transcript tool](https://wave.co/ja/tools/youtube-transcript) as the default transcript route, for the transcript download in txt or srt form. Carry the video URL and set the language explicitly to the video's original language (Japanese or English) before fetching.

## Alternatives for better results

- Ask the user for a preferred spelling list when they run this skill often for one channel, and add their confirmed spellings to the proofreading dictionary.

- Save both the raw transcript and the proofread transcript when the user wants to audit the corrections later. Keep the raw transcript locally under `~/workspace/transcripts/` as `<sanitized title>_<video ID>_raw.txt` and do not deliver it unless the user asks for it.
