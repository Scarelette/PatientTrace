# PatientTrace

> **For reviewers**
> 1. Open the [live demo](https://eval.angel-simulation.org/patient-trace/) (no install needed).
> 2. If live interviews are down, use **Watch a recorded example**: every recorded interview and Formulation Contrast round works without the GPU server.
> 3. Or run it locally in replay mode with the access token from the submission (see [Run it locally](#run-it-locally)): `patienttrace serve`.

PatientTrace traces each reply of a simulated mental-health patient back to the causes in its psychological
network, and pairs look-alike patients so trainees see why the same symptom can have different causes.

**[Live demo](https://eval.angel-simulation.org/patient-trace/)** (no install needed) · **[Screencast](#)** (coming soon) · **[Paper](#)** (under review)

## What it does

**1. Network.** Each patient's causal network. Expand a theme to see its nodes, and click a node for details.

[![Network](docs/media/network.gif)](docs/media/network.mp4)

**2. Interview.** Each reply is traced onto the network, with a reply card explaining what lies underneath.

[![Interview](docs/media/interview.gif)](docs/media/interview.mp4)

**3. Formulation Contrast.** Pick a look-alike patient, ask both the same questions, and see where their causes part ways.

[![Formulation Contrast](docs/media/contrast.gif)](docs/media/contrast.mp4)

In the paper's terms: Interview = tracing (§3.1), contrast picker = contrast recommendation (§3.2),
Formulation Contrast = side-by-side comparison (§3.3). Click a preview for the full video.

## Run it locally

Browse/replay mode needs only Python 3.10+. You don't need a GPU or an API key. It shows all 330 patient
networks, the contrast picker, and the recorded interviews and Formulation Contrast rounds.

```bash
pip install git+https://github.com/Scarelette/PatientTrace.git
HF_TOKEN=<access token from the submission> patienttrace download-data
patienttrace serve
```

Open http://localhost:7860, choose **Use an existing profile**, then pick **Emily**. Next, open
**Watch a recorded example** under Interview, then **Contrast with a look-alike patient** and choose **Evelyn**.

<details>
<summary>Live mode</summary>

Live mode interviews the patient model ([Angel-Actor](https://huggingface.co/ChengLi0228/Angel-Actor),
Qwen3-8B on vLLM) and uses Claude to trace the replies. You need one NVIDIA GPU with 24 GB or more and
an Anthropic API key.

```bash
pip install "patienttrace[gpu] @ git+https://github.com/Scarelette/PatientTrace.git"
export ANTHROPIC_API_KEY=...          # or put it in a .env file (see .env.example)
patienttrace serve --start-worker     # the first start downloads the model (~16 GB)
```

If the GPU is on another machine, run `patienttrace worker --host 0.0.0.0 --port 7900` there, then
`patienttrace serve --worker-url http://<gpu-host>:7900`. To see whether the data, the key and the worker
are found, run `patienttrace check`.

</details>

<details>
<summary>Configuration</summary>

| Variable | Default | Purpose |
|---|---|---|
| `ANTHROPIC_API_KEY` | none | Live tracing and difference summaries |
| `METHOD_MODEL` | `claude-opus-5-5` | Model for tracing and summaries |
| `PATIENTTRACE_DATA` | `~/.cache/patienttrace/data` | Patient data folder (`download-data --dest DIR`) |
| `PATIENTTRACE_HOME` | `~/.cache/patienttrace/state` | Logs and response cache |
| `ANGEL_WORKER_URL` | none | A running worker (same as `--worker-url`) |
| `ROLEPLAY_MODEL_PATH` | `ChengLi0228/Angel-Actor` | Patient model (Hugging Face id or local folder) |
| `VLLM_GPU_MEM` | `0.85` | Share of GPU memory vLLM may use |

</details>

## Notes

- The patients are synthetic. PatientTrace is a research tool for clinical-skills training, not a clinical or diagnostic tool.
- Live mode sends interview text to the Anthropic API.
- The paper calls the recorded pair Max and Natasha "David" and "Anne".

## Related and license

Evaluation judge prompts and rubrics: [`eval/`](eval/README.md).

Patient simulator and training code: [ANGEL-UserSim](https://github.com/Scarelette/ANGEL-UserSim). Models:
[Angel-Actor](https://huggingface.co/ChengLi0228/Angel-Actor), [Angel-Observer](https://huggingface.co/ChengLi0228/Angel-Observer).

Code under the [Apache License 2.0](LICENSE). See the model cards for the models' terms.
