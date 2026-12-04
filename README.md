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


## Smart PEARL Agent Assist — RAG + LLM mode (December 2026)

The FastAPI app now has two **separate** answer modes in the Voice Studio UI:

- **AI • RAG** uses POST \`/api/ask\` and fetches *public, product-focused* Knowledge Hub APIs for Fibre Broadband, FTTH Voice, Trio, 4G LTE, historical FTTH calling charges, and Megaline calling charges.
- **Classic demo** uses the existing POST \`/api/analyze\` keyword/rule handler for operational demo scenarios, including LOS.

RAG uses allowlisted fields only: database telemetry, tickets, personal details, SOP routing and unpublished SharePoint material are not included. It applies keyword ranking and optionally calls OpenAI Embeddings for semantic re-ranking, then prompts a chat model to answer **only from retrieved source excerpts** with numbered citations. Pricing/status remains reference-only until verified by the tariff owner.

### Run on your own PC

Clone or update \`https://github.com/kudagama/smart_pearl_AI_bot\` (do not run the old \`voice-api-demo\` folder):

\`\`\`powershell
cd D:\Projects\smart_pearl_AI_bot
git pull origin main
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m unittest discover -p "test_*.py"
python -m uvicorn app:app --reload --port 8001
\`\`\`

Open \`http://127.0.0.1:8001\`. Without an API key, RAG will **retrieve and cite evidence only** and clearly label itself \`RETRIEVAL_ONLY\`; it does not pretend a model ran.

### Enable AI generation and semantic retrieval

Create a local \`.env\` file (gitignored) for your own reference, but note that plain \`uvicorn\` does **not** automatically load that file. Use PowerShell session environment variables instead, or start with a supported environment-file loader. Set your **own** OpenAI API key as an environment variable, **never in git or the browser**:

\`\`\`powershell
$env:OPENAI_API_KEY = Read-Host "Enter OpenAI API key"
$env:OPENAI_CHAT_MODEL = "gpt-4.1-mini"
$env:OPENAI_EMBEDDING_MODEL = "text-embedding-3-small"
$env:RAG_EMBEDDINGS = "1"
python -m uvicorn app:app --reload --port 8001
\`\`\`

The API key must have access to the selected models and a funded API account. ChatGPT subscription access is separate from API billing. The \`/api/version\` endpoint exposes only \`ai_enabled\`, never the key. With the key and successful model requests, \`/api/ask\` returns \`mode: "RAG_LLM"\`, \`model\`, an answer and source URLs. A failed model request is labeled \`LLM_UNAVAILABLE\`, not silently reported as successful AI. Set \`RAG_EMBEDDINGS=0\` to skip embedding calls and reduce cost.

**Security & demo limitations:** The app must not receive real customer audio, telephone numbers, account records or protected internal documents without the appropriate authorization and privacy controls. Browser speech recognition can send transcripts to the browser vendor. Public Knowledge Hub data is fetched fresh per question (no persistent vector DB/index yet). This is an initial, source-grounded RAG prototype, not a production agent, model fine-tuning, continuous live-call assistant, or direct SharePoint integration.

### API example

\`\`\`powershell
Invoke-RestMethod -Uri http://127.0.0.1:8001/api/ask -Method Post -ContentType "application/json" -Body '{"question":"fiber packages"}'
\`\`\`
