# Agentic AI labs

Hands-on labs for an *Agentic AI* course. They use OVHcloud AI Endpoints by default (`Olala-v1.0-mini-7A1B`, free, and `gpt-oss-120b`).

- `labs/lab01_…ipynb` to `labs/lab12_…ipynb`: 12 Google Colab notebooks (English). Running example: SunCo, an online sunglasses shop, and its customer-support email agent.
- `labs/agentic-workflows-lab.ipynb`: a 75-minute introduction **in French** for non-developers (Le Bistrot du Coin).
- `labs/agentic-workflows-lab-v2.ipynb`: the same lab with a choice of provider, OVHcloud or Mistral AI (secret `MISTRAL_API_KEY`), and a provider comparison.
- `opencode-lab/`: the same Bistrot lab **in French**, run on your laptop (macOS or Linux) with [opencode](https://opencode.ai). Start with [opencode-lab/LAB.md](opencode-lab/LAB.md).

## Running a Colab lab

1. In Colab, choose **File → Open notebook → GitHub** and paste `patricenivaggioli/agentic-ai-labs`, or upload the notebook.
2. Add your token in **Secrets** (key icon in the left sidebar) as `OVH_AI_ENDPOINTS_ACCESS_TOKEN`. Create it in the OVHcloud Control Panel (Public Cloud → AI Endpoints).
   Alternatives: `OPENAI_API_KEY`, `GEMINI_API_KEY` or `GITHUB_TOKEN`; or, for any OpenAI-compatible server, `LLM_BASE_URL`, `LLM_API_KEY` and `LLM_MODEL` with `PROVIDER = "custom"`.
3. Set `PROVIDER` in the **Setup** cell if you don't use OVH, then run the notebook from the top.

Labs 05 and 12 ask for human approval with `input()`; set `LAB_AUTO_APPROVE=1` to approve automatically. Lab 06 runs model-generated code in a subprocess with a timeout: fine in Colab, but use a real sandbox elsewhere.

## Running the opencode lab

```bash
git clone https://github.com/patricenivaggioli/agentic-ai-labs.git
cd agentic-ai-labs/opencode-lab
bash verifier.sh
opencode
```

See [opencode-lab/LAB.md](opencode-lab/LAB.md) for the full guide, including how to install opencode.

Never commit an API token to this repository.
