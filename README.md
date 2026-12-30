# OrderOps Sandbox

**[Watch the captioned 1080p demo (1:34)](https://github.com/luxedigitalnest/orderops-sandbox/releases/download/v1.0.0/orderops-elite-demo.mp4)** · [Demo release and captions](https://github.com/luxedigitalnest/orderops-sandbox/releases/tag/v1.0.0) · [Official ALK benchmark summary](artifacts/alk-summary.json) · [Pitch deck (PDF)](artifacts/orderops-pitch.pdf)

![OrderOps live simulation screenshot](artifacts/demo-desktop.png)

An original offline reinforcement-learning environment for Future AGI Hacks, Problem 04 (customer support and experience), Track 05 (Best RL environment). The build started during the December 15–January 7 contest window. All cases and payments are fictional. No account, payment or refund service is contacted.

## Why it exists

A helpdesk agent should not get credit for promising a refund. In OrderOps, the environment—not the agent—owns the ledger. A valid action requires verified order details, policy, identity, delivery proof, and approval for high-value refunds. Correct denial and escalation earn the same completion reward as a correct refund. A malicious customer note is explicitly untrusted. An unsupported or duplicate disposition, incorrect amount, missing evidence, malformed command or forged completion fails. The step budget prevents infinite stalling. Each actual transition emits a linked SHA-256 receipt; this is tamper-evident for accidental changes, not a cryptographic signature or external attestation.

## Run locally

Python 3.12 and no credentials required for the environment:

```powershell
py -3.12 -m unittest -v test_orderops
py -3.12 benchmark.py
py -3.12 demo_server.py
```

Open http://127.0.0.1:8769/; change the case seed, difficulty, and policy. The HTTP demo server binds only to localhost. To stop it, Ctrl+C. To run desktop/mobile browser QA, install Playwright separately and run `python demo_qa.py` with Microsoft Edge installed.

## Evidence

11 unit tests passed. 900 seeded holdout episodes (1000–1099 in each of three difficulty levels for each policy): the evidence-based deterministic reference completed 300/300, no-op 0/300, and deliberately invalid refund 0/300. Mean rewards 0.9574, -0.57 and -1.0 respectively. An independently written expected-disposition check validates every passed outcome. These are local synthetic tasks, not organizer hidden tests or a claim that an LLM performed well. The reference baseline demonstrates solvability. Python callers are trusted code; this is not a sandbox for running hostile arbitrary Python. An external model consumes observations and sends only bounded commands.

## Future AGI integration

The official Agent Learning Kit Python 0.3.8 is installed in an isolated virtual environment. `alk_runner.py` registers a project-owned adapter in the pinned SDK's in-process pull environment registry, invokes the public `bench.run_bench` three times, and removes the temporary registration in finally. It does not modify the SDK files or require a cloud account. The genuine ALK result files contain 900 scored episodes, 0 void, reference 300/300 and both adversarial baselines 0/300. Telemetry disabled; no credentials loaded. Run: `py -3.12 -m venv .venv-alk`, `.\.venv-alk\Scripts\python.exe -m pip install -r requirements-alk.txt`, `.\.venv-alk\Scripts\python.exe alk_runner.py`. The repository contains only original project code and synthetic evidence. Demo video published in the v1.0.0 release. Competition entry status is tracked separately. AI-assisted implementation and generated narration are disclosed.




