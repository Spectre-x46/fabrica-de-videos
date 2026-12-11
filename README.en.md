*[Versión en español](README.md)*

# Video factory — open engine

An engine that turns a question into a finished explainer video: script, voice and audiovisual production by code, directed by AI agents with a human approving every step that matters.

**The intended use is literal: you hand your AI agent the topic and it starts working.** It chains research, scriptwriting, voice and production on its own; it asks you when a real choice has to be made (which premise, which voice take, whether to publish) and stops there to wait for you.

This is not a one-click generator. It's the full pipeline, with automated checks at every stage and a human at the points where what to tell and what to publish get decided.

## Requirements before you start

1. **A tool-using AI coding agent** on your PATH, signed in — it directs the whole process. It was built and tested with Claude Code; the design (skills in `.claude/skills/`, instructions in `CLAUDE.md`) follows that convention, but any compatible agent works. No AI API key is required for the text stages.
2. **A Chromium instance open with remote debugging, already signed in to your Google and OpenAI accounts**, for two things that happen through the browser, not an API:
   - **Images**: `fabrica/herramientas/gemini_imagenes.cjs` generates backgrounds and characters by asking Gemini through the web UI, with your own account (free or Pro, whatever you have).
   - **Cold reads of the script**: `fabrica/herramientas/chatgpt_consultar.cjs` shows the script to ChatGPT through the web UI so it can flag weak spots, as a second opinion from another model.

   To open that Chromium: `chromium --remote-debugging-port=9222 --user-data-dir=<your-profile>` (or whatever browser you already drive with Playwright), log into Gemini and ChatGPT once, and leave it open. The scripts connect to that port (`9222` in the example) via `playwright.chromium.connectOverCDP`; they never store or ask for your password.
3. **The voice is optional, and it's yours.** To have the narrator sound like a real person (not required, but it's what worked best in practice):
   - Create an account at [elevenlabs.io](https://elevenlabs.io) and clone your own voice in **Voice Lab** (2-3 minutes telling a story out loud works better than reading — reading tends to sound "read"). Only clone your own voice, or one you have explicit written consent for: cloning someone else's voice without consent has real legal and ethical problems (detail in `investigacion-fabrica-videos/09-tecnologia-y-costos/monetizacion-y-propiedad-intelectual.md`).
   - Copy the **voice_id** ElevenLabs gives you and pass it with `--voz <your-voice-id>` wherever the skills show `VOICE_ID_EJEMPLO_*` (those are just example placeholders — swap in your own).
   - Put your key in `fabrica/guionista/.env` (copy `fabrica/guionista/.env.example`).
   - If you'd rather not clone anything: use a stock voice from ElevenLabs' free library, Gemini TTS, or your own voice backend. The engine works the same either way — only the generator changes.

With (1) and (2) you can already ask your agent to make you a video end to end.

## What it actually does

Given a topic, the engine:

1. Researches and proposes 2-3 premises (question, reveal, decisive scene) so you can pick one seeing only the title and thumbnail, without the full explanation.
2. Writes the case file (facts with a source, never invented) and the script, with an automated judge that checks facts and narrative before showing it to you.
3. Runs the script through a cold read with ChatGPT (through the browser) to find where someone would get lost.
4. Directs the narration by intent per paragraph (not flat SSML) over a voice clone or a stock voice.
5. Builds the scenes by code — layers, Gemini images, GSAP animation, synced to the exact timing of each word — and renders them.
6. Checks the result against measurable criteria (visual continuity, gaps, loudness) before proposing it for publishing.

Nothing paid happens, and nothing gets published, on its own: every expensive stage (voice, images) is an explicit call that you or your agent trigger, never an automatic loop, and publishing is always a human decision.

## What this repository does NOT include

This engine is topic-agnostic. **How you decide what topic to tell — your own idea-selection method — is not in here.** You plug your own source of topics (a curriculum, a competitor list, trends, whatever) into the "premises" step; the engine doesn't impose or assume one.

Also not included: already-produced episodes, real audience or monetization figures, or other creators' material (reference videos were audited to understand what works, but those transcripts and frame grabs aren't redistributed here — they belong to their authors).

## Structure

| Folder | What it is |
|---|---|
| `fabrica/guionista/` | Script engine: research → premises → outline → script → checks → narration direction. Python CLI. |
| `fabrica/productor/` | Audiovisual production coordinator: scenes, cache, QA, packaging. |
| `fabrica/herramientas/` | The scripts that actually wire everything together: Gemini/browser images, ChatGPT cold reads, voice anchors, cuts, audio mixing. |
| `blueprints/` | Architecture and build plan for both engines (for anyone who wants to understand or extend the design). |
| `.claude/skills/` | The skills your agent uses at each stage (episode, voice direction, audiovisual production, review, YouTube packaging). |
| `docs/auditoria-audiovisual/` | Technical audit of the whole system, from idea to final file. |
| `investigacion-fabrica-videos/` | General research on what makes an explainer video effective. See its own [README](investigacion-fabrica-videos/README.md). |

## Getting started

```bash
bash fabrica/herramientas/entornos/instalar_guionista.sh
cp fabrica/guionista/.env.example fabrica/guionista/.env   # only if you'll use a backend with your own key
```

### The kickoff prompt

With your AI agent at the repo root, and your Chromium signed into Gemini/ChatGPT on the port you chose:

```
Topic: "<your question or topic, in one sentence someone would repeat at dinner>"
My browser's CDP port for Gemini/ChatGPT: <9222 or whichever you use>

1. Run `fabrica/herramientas/curiosidad_datos.py "<topic>"` for context.
2. Propose 3 premises with `guionista premisas` (question, reveal, decisive scene,
   a protagonist with a face). Show me only each one's title and thumbnail, without
   the full explanation, so I pick blind.
3. Once I've picked one, open the case file (skill `episodio`): brief and verified
   sources, never invented.
4. Write the script with `guionista relato "$EP"`, run the two automatic repairs if
   needed, run it through `chatgpt_consultar.cjs` on my port, and show it to me to
   approve before moving on to narration or production.
```

From there, your agent chains the remaining skills (`direccion-locucion`, `produccion-audiovisual`, `revision-audiovisual`, `empaque-youtube`) as you ask for them. Full command reference lives in `CLAUDE.md`.

## Why this is public

This was built by one person directing AI agents, without knowing how to write code the classic way — the whole engine came out of months of iterating with Claude Code. If it turns out useful to others, the best thing that could happen is someone proposing a real improvement: a check we missed, a cheaper way to do a stage, a render bug. Pull requests and issues are welcome.

## License

MIT — see [LICENSE](LICENSE). Use, modify and redistribute the engine freely. The material in `investigacion-fabrica-videos/` that analyzes third-party content (TED-Ed, CuriosaMente, etc.) is offered as commentary and analysis, not as a license over those works.
