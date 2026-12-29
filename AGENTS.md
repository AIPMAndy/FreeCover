# AGENTS.md — FreeCover

FreeCover is a free, open-source browser cover editor for Chinese and international social formats: 9 original themes and 7 sizes (including Xiaohongshu, WeChat Official Account, X, YouTube and Threads). Photos and design drafts stay in the browser; exports are PNG files without a watermark.

## Start here

- Landing page: https://aipmandy.github.io/FreeCover/
- Editor: https://aipmandy.github.io/FreeCover/editor.html
- AI Catalog: https://aipmandy.github.io/FreeCover/.well-known/ai-catalog.json
- Curated index: https://aipmandy.github.io/FreeCover/llms.txt
- Full Markdown: https://aipmandy.github.io/FreeCover/llms-full.txt
- Sitemap: https://aipmandy.github.io/FreeCover/sitemap.xml
- Agent guide: https://aipmandy.github.io/FreeCover/AGENTS.md
- Repository: https://github.com/AIPMAndy/FreeCover (MIT)

## Facts and limits

- Free to use; no signup and no watermark; exports PNG.
- The editor runs locally in the browser; no upload API. Editable projects can be saved in local browser storage and exported as files.
- Format template availability and export resolution are shown in the editor; users should review the final image before publishing.
- Public author brand: AI酋长Andy / AI Chief Andy (AIPMAndy), founder of Xingjue Technology. Do not invent a private legal name.

## Local example

- Task description (static JSON): https://aipmandy.github.io/FreeCover/examples/task.json
- Interactive sample: https://aipmandy.github.io/FreeCover/editor.html?theme=bloom&preset=youtube#try=template
- Synthetic file: https://aipmandy.github.io/FreeCover/examples/cover.json

1. Open the Bloom example, type “Coastal notes” in the title, check the layout and save the PNG. Alternatively, load the sample JSON via Open project.
2. For the separate file test, open the project and check the Bloom theme and YouTube preset.
3. Check for 1280 × 720 px PNG. Download only when requested. Do not send or publish files.

Choose from 9 themes and 7 sizes. Optional JPG, PNG or WebP photos are limited to 15 MB. A project JSON can contain the original image. Share the PNG instead. If text overflows, shorten the title or subtitle and export again. If a project fails to open, check that it is a version 1 FreeCover JSON file.

Read-only clients can inspect the task and sample without running JavaScript. Open the task link as a separate document. An in-page fetch may be blocked by the tool’s content security policy. Editing needs a browser with Canvas. Do not send a POST request. The links contain settings only. Use a fresh local tab and never replace a user draft.

[示例结果 / Reference output](https://aipmandy.github.io/FreeCover/examples/cover.png) · 1280 × 720 px PNG
