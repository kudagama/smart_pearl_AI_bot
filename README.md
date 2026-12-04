# Smart Knowledge Hub Agent Assist Demo

Demo only. Uses browser speech recognition (may be cloud-based) and reads the Knowledge Hub REST API. Does not connect to 3CX/PEARL or capture real calls.

## Windows PowerShell

```powershell
cd voice-api-demo-updated
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app:app --reload
```

Open http://127.0.0.1:8000 and say: "My router LOS light is red". Click Find recommended guidance.

The app selects up to three matching source records and formats their fields into readable cards. It does not invent SOPs, questions, or TT routing. If the API is unavailable or has no matching rules, it says so. Keyword-based issue classification and basic record ranking are used, not an LLM. Verify the matching rules against the authoritative source before operational use.

## LOS guidance cards update

For a simulated LOS Red customer report the UI shows only the matching operational rule's explicitly named troubleshooting steps, customer questions, TT routing and any additional source fields. Missing values are marked as unavailable rather than guessed. The matching is keyword-based, not an LLM. The actual production Knowledge Hub JSON schema has not been verified during this change; validate the output with a known real record before any operational use.

## 4G search and package cards

Search for **4G** to see the verified 4G LTE prepaid recharge rules (direct channels and third-party/bank channels), their routing, applicable channels, required transaction information and advice in readable cards.

**4G package rental/pricing is not supplied by the existing Smart Knowledge Hub API dataset.** The UI explicitly indicates this rather than showing unrelated telemetry or inventing an amount. To display real 4G data-package prices, the Knowledge Hub team must publish a 4G packages collection or documented endpoint that includes package names, quotas, validity and prices. Trio prices remain separate and are shown as actual API-sourced price cards when querying Trio packages.

The frontend uses the existing browser microphone and manual search. Only demo/synthetic conversations should be used without approved customer audio capture. Tests: `python -m unittest test_app.py`.

## 4G Prepaid / Postpaid dashboard

Search `4G`, `4 g`, `four g` or `LTE` to open a service overview with **Overview**, **Prepaid**, **Postpaid** and **Recharge support** tabs. Prepaid/Postpaid prices, quotas and validity are rendered only from dedicated 4G/LTE data in the Knowledge Hub; 4G recharge fault advice remains separate. The currently supplied Knowledge Hub export contains recharge fault rules but **does not contain 4G package price tables**. Until a 4G packages collection is published, the interface explicitly says pricing is unavailable.

One supported shape for the Master Knowledge Hub JSON response is:

```json
{
  "collections": {
    "four_g": {
      "prepaid": [
        {"name":"Example plan","priceLkr":null,"quotaGb":null,"validityDays":null}
      ],
      "postpaid": [
        {"name":"Example rental","monthlyRentalLkr":null,"quotaGb":null}
      ]
    }
  }
}
```

These are **schema examples, not actual offerings**. Fill amounts and package details from the official 4G source only. The app also accepts top-level `four_g`, `fourG`, `4gPackages`, and similar collections.

## FTTH Voice Calling Charges demo (04 December 2026)

The `/api/analyze` endpoint prioritizes voice tariff requests before broad LOS/fibre fault keywords.

- `fiber call charges` → FTTH Voice (tariffs from `/api/knowledge-hub/voice`)
- `old fiber call charges` → old FTTH tariff catalog (`/api/knowledge-hub/ftth/old-call-charges`)
- `megaline calling charges` → Megaline tariff catalog
- `fiber LOS light red` → separate LOS fault workflow

The frontend shows grouped calling-charge tables, not the Knowledge Hub raw JSON envelope or database telemetry. Tariffs are historical source references; confirm current billing rates.

**If you still see the old “Voice Demo / Analyze transcript” page, the currently running process or deployment is using old files.** The current repository page says **“Smart Knowledge Hub — Agent Assist”** and has the **“Find recommended guidance”** button. Check `http://127.0.0.1:8000/api/version` for `voice-call-rates-fix-20261204`; if older, pull `main` and restart:

```powershell
git pull origin main
python -m unittest test_app.py
python -m uvicorn app:app --reload
```

If hosted, redeploy the **smart_pearl_AI_bot** project (not only the smart-knowledge-hub Vercel website); restart alone is not enough if the hosting platform has not deployed the latest Git commit. Force-reload the browser afterwards.


## Current architecture — rule-based, no AI model (04 December 2026)

This repository runs the premium Smart PEARL Voice Agent Studio UI with FastAPI.
It does NOT run OpenAI, Gemini, Ollama, embeddings, a custom LLM, or RAG generation.
The `/api/analyze` endpoint classifies the sample question using keyword patterns,
requests matching Knowledge Hub JSON via `KNOWLEDGE_URL`, and renders source-linked
cards, package prices, calling charges or troubleshooting instructions.
The `/api/version` endpoint returns `ai_enabled: false`.

**Local setup (Windows PowerShell):**

```powershell
cd D:\Projects\smart_pearl_AI_bot
git pull origin main
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m unittest discover -p "test_*.py"
python -m uvicorn app:app --reload --port 8001
```

Open http://127.0.0.1:8001 and select a suggested scenario or type a fictional question.

**Important internal-network restriction:** The current default `KNOWLEDGE_URL`
points to the public Vercel Knowledge Hub URL. This demo is **not an isolated
company-intranet deployment**. For internal-only use, the Knowledge Hub and its
data must be hosted on an approved internal endpoint and `KNOWLEDGE_URL` must
point to that approved internal address. Browser-native speech recognition can
also send audio/transcripts to the browser vendor; disable it or replace it with
approved on-premises transcription before processing real calls.
Do not use real customer information in this prototype. No 3CX live calls are
connected. Confirm current tariff applicability before advising customers.

## JARVIS-style voice assistant demo (04 December 2026)

The existing premium Voice Studio now supports one-shot browser microphone input,
optional **auto-search after speaking**, Knowledge Hub result cards, and
optional spoken summaries via browser speech synthesis. Use **Voice replies ON/OFF**
to mute speech or **Stop listening** to finish a microphone turn. These features
are browser-dependent and do not constitute an LLM or autonomous assistant.

**Privacy:** Browser speech recognition or speech synthesis may rely on online
vendor services. Run *only fictional demo questions*. Do not send internal
SLT information, live calls, private Knowledge Hub records or customer details.
The default Knowledge Hub API is public Vercel and is NOT an internal-only deployment.
An SLT-approved on-prem speech pipeline, internal Knowledge Hub endpoint and
security review are required before real agent use. No 3CX call capture exists.

**Test:** Pull the latest main branch, run `python -m uvicorn app:app --reload --port 8001`,
open `http://127.0.0.1:8001`, then try typing `fiber packages` or press the orb
and say a fictional scenario. Voice features may not work on all browsers.

## Conversation Mode prototype (04 December 2026)

The Voice Studio keeps a **temporary, per-page conversation history** (up to
18 bubbles) and carries forward the last successful Knowledge Hub category for
simple follow-up questions. For example: "fibre packages" followed by "what
are their prices?" keeps the Fibre package context. Mentioning an explicit new
topic such as "4G prepaid packages" switches to that topic. Press **New session**
to clear the visible history and topic context. The browser does not persist it.

The existing `POST /api/analyze` accepts an optional `context_category`
field, so old clients that only pass `transcript` still work. Responses remain
rule-based and sourced from Knowledge Hub; the assistant does not generate
open-ended ChatGPT-like dialogue or remember people. Browser voice turns are
one-at-a-time; the assistant does **not** listen continuously during playback,
capture 3CX calls, or run a self-hosted speech recognition engine.

For local demonstration only, use fictional queries. Browser speech recognition
and synthesis may use third-party services, and the default Knowledge Hub endpoint
is public Vercel. This version is NOT an authorized internal-only SLT deployment.

## Personalized officer voice demo

Set an **Officer name (demo)** such as `Saveen`, then click **Set name**. The assistant greets that name and uses it in short, friendly, source-grounded summaries for Trio, Fibre, and other Knowledge Hub queries. The visible assistant bubble may include a Sinhala/Singlish-style line when the Sinhala language selector is used; spoken replies remain English for predictable browser text-to-speech pronunciation. This is a temporary page-only demo profile and **does not authenticate or identify a PEARL officer**. Name input is not sent to Knowledge Hub APIs and is not persisted by this page. There is no live PEARL/3CX login integration yet. For real SLT deployment, obtain an officer's verified display name from an approved backend-authenticated session, not untrusted browser fields.
