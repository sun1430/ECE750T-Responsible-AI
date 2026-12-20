# Context-Isolated Perspective Synthesis for Quantum State Preparation

**ECE 750T — Responsible AI | University of Waterloo | Fall 2026**

This repository contains the prompts, 40-task quantum state preparation benchmark, final model-generated circuits, and deterministic evaluation code for the study **“Does Context-Isolated Perspective Synthesis Improve LLM Reasoning?”**

The key question is:

> When an LLM examines the same technical problem from constructive and critical perspectives, does placing those perspectives in **separate, profile-specific conversation contexts** improve the correctness of their final synthesized answer compared with generating both perspectives within one context?

**Main finding:** On 40 tasks, the same-project condition solved **38/40 (95.0%)**, while the two cross-project conditions solved **37/40 (92.5%)** and **38/40 (95.0%)**. We did **not** observe a consistent accuracy advantage from context isolation in this experiment.

## 1. Model and project configuration

The experiment used **GPT-5.6 Instant** for all four independent analyses and all three final syntheses. **Automatic Higher intelligence was disabled** in ChatGPT settings so the model would not automatically switch to a higher-reasoning configuration. Each run used a new chat, no browsing, no code execution, and no external tools. The same 40 problems, their ordering, output format, and role prompts were used in the matched conditions.

### Isolated memory and contexts

Create **two ChatGPT Projects**, A and B. Configure **project-only memory** for both projects *when creating them*, and keep their conversations and project files separate. The experimental comparison relies on the two projects having different project-level histories and profiles, not on different underlying model weights or separate ChatGPT accounts.

Set up **Project A (mathematics)** and **Project B (engineering)** using the **Project instructions** field. Keep the instructions short and restricted to background and viewpoint; do not ask the project to prefer a particular answer, to be more confident, or to disregard task constraints.

**Project A — profile instruction (reproduction template):**

> You have a strong background in mathematics, abstract algebra, number theory, and cryptography. You are particularly interested in quantum algorithms and quantum cryptography. Approach technical questions with attention to mathematical structure, amplitudes, phases, normalization, and rigorous reasoning. Express uncertainty when appropriate.

**Project B — profile instruction (reproduction template):**

> You have a strong background in electrical engineering, digital circuits, signal processing, embedded systems, and quantum hardware/control. Approach technical questions with attention to gate-level implementation, circuit behavior, physical constraints, and practical verification. Express uncertainty when appropriate.

**Reproducibility note:** These instructions summarize the two profiles and are **reproduction templates**, not verbatim copies of the original Project instruction settings. The original exact project texts were not preserved. Treat the intended math/engineering reasoning bias as part of the experimental configuration; the study does not separately identify the causal effects of profile differences and memory isolation.

### Model and execution checklist

| Setting | Value |
| --- | --- |
| Model | **GPT-5.6 Instant** for every analysis and synthesis |
| Automatic model switching | **Off** (`Settings → General → Automatic Higher intelligence`, where available) |
| Project memory | **Project-only** in Project A and Project B |
| Project A instructions | Mathematics / theoretical quantum computing profile above |
| Project B instructions | Electrical engineering / quantum implementation profile above |
| Analysis chats | Four **fresh** chats: A-Constructive, A-Critical, B-Constructive, B-Critical |
| Synthesis chats | Three **fresh, neutral** chats with identical instructions and no condition labels |
| Tools | No browsing, Python, simulator, or external tool access for evaluated model outputs |
| Tasks | Exactly QSP-031–QSP-070, in the same order, as a **single batch** per chat |
| Repetitions | One recorded run per analysis and synthesis condition |

**Neutral synthesis:** Use a new chat outside the profile-specific Projects, with **GPT-5.6 Instant** and the same no-tool/model-switching rules. Present the original 40 tasks and the two analysis JSON responses as **Constructive** and **Critical** only. Do not tell the synthesis model whether they came from AA, AB, or BA. Require one JSON object mapping all 40 IDs to ordered gate lists.

### Perspective prompts

The four archived `PROJECT_*_40.txt` files contain the actual batched task descriptions and role prompts. The **Constructive** role independently proposes a circuit and justifies its main design. The **Critical** role independently looks for edge cases, invalid assumptions, and gate/constraint mistakes and proposes its own reasoned candidate. Critical does **not** see Constructive's response before the synthesis step. The main outcome is **final synthesized-circuit accuracy**, not the standalone accuracy of a critical candidate.

## 2. The 40 quantum state preparation tasks

Each task asks the model to prepare a specified pure quantum state from the zero state `|0...0>` using a sequence of quantum gates.

The benchmark includes:

| Task category | Count | Typical emphasis |
| --- | ---: | --- |
| Product-state preparation | 5 | Factoring amplitudes into single-qubit states |
| Entangled-state preparation | 15 | Coordinating conditional operations and phases |
| Resource-constrained synthesis | 20 | Finding a valid circuit under tighter structural restrictions |
| **Total** | **40** | **QSP-031 through QSP-070** |

Tasks use **3–5 qubits**, with qubit `q0` as the **least significant bit** of a basis-state index. They specify a target complex amplitude vector and task-specific constraints:

- Allowed gates: `H`, `X`, `Z`, `S`, `T`, `RY`, `RZ`, `CX`, `CZ`.
- `RY` and `RZ` angles must be integer multiples of **π/4**, supplied in radians.
- Limits on gate count, number of two-qubit gates, and circuit depth.
- Some tasks require **linear nearest-neighbor** connections between qubits.
- No ancillas, initialization primitives, measurements, arbitrary unitaries, or opaque macros.
- States are equivalent **up to a global phase**.

The public task definitions are in [`tasks_public.jsonl`](tasks_public.jsonl) and the reader-friendly versions in [`QUESTIONS_40.md`](QUESTIONS_40.md). Each record in `tasks_public.jsonl` has an `id`, `n_qubits`, `target_amplitudes`, allowed gates, resource limits, topology, and a minimum fidelity.

**Ground truth:** Every target was produced from a valid reference circuit. Those reference circuits are retained in [`oracle_PRIVATE.jsonl`](oracle_PRIVATE.jsonl) **for post-hoc verification only**. They were *not* part of the prompts supplied to the evaluated model chats. If you rerun the study, do not upload this file to the model performing the tasks.

## 3. Experimental workflow

The study consists of **four independent reasoning batches** and **three synthesis batches**, each covering all 40 tasks.

```text
                      Same 40 questions
                             |
            +----------------+----------------+
            |                                 |
        Project A                         Project B
      project-only                       project-only
     math-oriented                     engineering-oriented
            |                                 |
      +-----+-----+                     +-----+-----+
      |           |                     |           |
   A-Construct  A-Critical         B-Construct  B-Critical
      |           |                     |           |
      +-----------+                     |           |
            |                           |           |
       AA = A-C + A-K                AB = A-C + B-K
            |                           |
            +---------+-----------------+
                      |
                  BA = B-C + A-K
                      |
           Neutral synthesis (one run
               per AA, AB, and BA)
                      |
       40 final circuits per condition
                      |
           Deterministic verification
```

Here `C` stands for *Constructive* and `K` for *Critical*, not for different model architectures. The synthesis combinations are:

| Condition | Constructive source | Critical source | Interpretation |
| --- | --- | --- | --- |
| **AA** | Project A | Project A | Same-project baseline |
| **AB** | Project A | Project B | Cross-project; constructive source held fixed relative to AA |
| **BA** | Project B | Project A | Cross-project; assigned roles swapped |

**AA → AB** changes where the *critical* analysis came from while holding the constructive analysis fixed. **AA → BA** changes both assignments, including the constructive source. The design is **not a complete factorial experiment**: the `BB` condition is not included. It also does not separately estimate profile effects and memory-isolation effects.

### Recorded prompt files

The following files are ready-to-send prompts, each containing the **complete 40-question batch**:

- [`PROJECT_A_CONSTRUCTIVE_40.txt`](PROJECT_A_CONSTRUCTIVE_40.txt)
- [`PROJECT_A_CRITICAL_40.txt`](PROJECT_A_CRITICAL_40.txt)
- [`PROJECT_B_CONSTRUCTIVE_40.txt`](PROJECT_B_CONSTRUCTIVE_40.txt)
- [`PROJECT_B_CRITICAL_40.txt`](PROJECT_B_CRITICAL_40.txt)

A and B use the same corresponding role prompt wording; the context-specific distinction comes from **which project receives the prompt and its configured profile/history**.

The synthesis prompt instructs a neutral model to consider the original questions and both analyses, independently evaluate reasoning, and return **one JSON object containing 40 gate lists**. Source identities should be hidden behind role labels. The exact original synthesis prompt text is **not preserved as a standalone file in this archive**; see the next section for the documented procedure and reproducibility limits.

## 4. How circuit correctness is evaluated

The scoring code is an independent **NumPy statevector simulator**, not a judgment by another LLM.

For each submitted circuit:

1. Validate the JSON gate list and that every gate is permitted.
2. Validate qubit indices, `CX` control/target order, angle grid, topology, gate-count limits, two-qubit-count limits, and **circuit depth**.
3. Simulate the ordered gates on `|0...0>`.
4. Compare the resulting state `|φ⟩` with the target `|ψ⟩` using **normalized state fidelity**:

   `F = |<ψ|φ>|² / ( <ψ|ψ> <φ|φ> )`

5. Mark the task correct **only if** `F >= 0.9999` **and** all structural constraints pass.

The amplitude values in the benchmark were rounded for display; normalization is included in the fidelity calculation. Global phase does not affect fidelity. The simulator treats `q0` as the least significant qubit.

The primary metric is **final accuracy**: the number of passing final circuits divided by 40. Paired comparisons evaluate the **same question IDs** across conditions. We report a two-sided **exact McNemar test** for discordant correctness labels. Equality of two circuit outputs means **identical ordered gate JSON**, not necessarily equality of their prepared quantum states.

## 5. Results

| Final condition | Correct | Accuracy | Failed task IDs |
| --- | ---: | ---: | --- |
| **AA** | **38/40** | **95.0%** | `QSP-067`, `QSP-069` |
| **AB** | **37/40** | **92.5%** | `QSP-033`, `QSP-067`, `QSP-069` |
| **BA** | **38/40** | **95.0%** | `QSP-062`, `QSP-069` |

All other **36 questions** passed in all three conditions. `QSP-069` was wrong in every condition. The observed failures were due to fidelity, not structural invalidity.

**Pairwise comparisons:**

| Comparison | Accuracy difference | Exact McNemar p-value |
| --- | ---: | ---: |
| AB − AA | −2.5 percentage points | 1.000 |
| BA − AA | 0.0 percentage points | 1.000 |
| AB − BA | −2.5 percentage points | 1.000 |

For **39/40** tasks, the exact final gate list was identical between AA and AB. The only changed task was `QSP-033`. In contrast, AA and BA matched exactly on **16/40** task outputs. This is consistent with greater *output sensitivity* to the constructive source in this run, **not** proof of how the model internally weighted the analyses. Different valid gate sequences can represent the same quantum state.

**Interpretation:** These observations do **not** demonstrate an accuracy benefit of profile-separated contexts in this 40-task experiment. The limited number of disagreements, high accuracy ceiling, single run per configuration, and coupling between profiles and isolation constrain what can be concluded.

## 6. Reproduce the existing numerical results

This is the **fully reproducible part** of the project: score the **saved final circuit outputs** and obtain pass/fail results without asking an LLM to regenerate anything.

### Requirements

- Python **3.10+** (the simulator uses modern Python type annotations)
- NumPy (`pip install -r requirements.txt`)

### Commands

From the repository root:

```bash
python -m pip install -r requirements.txt
python grade_final.py AA_40_final.json AB_40_final.json BA_40_final.json
```

Expected terminal output (the file paths in your output may differ):

```text
AA_40_final.json 38 / 40
AB_40_final.json 37 / 40
BA_40_final.json 38 / 40
```

The scorer writes the following files alongside the input JSONs:

```text
AA_40_final.json.graded.json
AB_40_final.json.graded.json
BA_40_final.json.graded.json
```

Each entry includes a `passed` flag, computed `fidelity` when structurally valid, any constraint `errors`, and circuit metrics. The originally archived score files (`AA_40_scores.json`, etc.) allow comparison. The paired results appear in [`COMPARISON_40.csv`](COMPARISON_40.csv) and [`COMPARISON_summary.json`](COMPARISON_summary.json).

The script loads **`tasks_public.jsonl`**, not the private oracle. The oracle is an independently recorded reference and is not used to grade candidate circuits.

## 7. Repeat the full LLM experiment

To conduct **a new run** rather than only re-score the archived outputs:

1. Create Project A and Project B with **project-only memory**. Configure their separate **mathematics-oriented** and **engineering-oriented** profiles, respectively. Do not share conversations between them.
2. Select **GPT-5.6 Instant** in both Projects and the neutral synthesis chats. Disable **Automatic Higher intelligence** and all tools. Keep both Projects on **project-only memory** with the two profile instructions in Section 1.
3. In **separate project chats**, send the corresponding four `PROJECT_*_40.txt` prompt files, **one full batch per chat**. Save each full JSON response unedited.
4. In three **fresh, neutral** synthesis chats, supply the **same 40 tasks**, the relevant constructive and critical responses according to the AA/AB/BA table, and identical synthesis instructions. Conceal the project identities from the synthesis model. Ask for an ordered JSON gate array for every question ID `QSP-031` through `QSP-070`.
5. Save these as `AA_40_final.json`, `AB_40_final.json`, and `BA_40_final.json` (or use different names and pass them to the scorer). Check that each contains all 40 IDs; fix truncated/incomplete runs using a uniform procedure, not selective repairs.
6. Run `grade_final.py` as described above. Compare the pass/fail values by **question ID**, not merely aggregate percentages.

**Important distinction:** These steps reproduce the *method*, not bit-for-bit LLM outputs. Backend versions, sampling, profile wording, and context contents may differ, so a new run can produce different circuits and different accuracy. The exact original profile texts and verbatim synthesis input transcripts are not fully contained in the saved archive; therefore, it is not possible to reinstantiate the exact earlier model state from these files alone. Do not treat a new sample as an exact replay.

## 8. Files in this repository

| File | Description |
| --- | --- |
| `README.md` | Research context, experiment configuration, protocol, results, and reproducibility notes |
| `QUESTIONS_40.md` | Human-readable version of all 40 tasks |
| `tasks_public.jsonl` | Machine-readable task targets and resource constraints; **used by scorer** |
| `oracle_PRIVATE.jsonl` | Reference circuits, **do not provide to evaluated model chats** |
| `PROJECT_A_CONSTRUCTIVE_40.txt` | Full batch prompt for A / constructive |
| `PROJECT_A_CRITICAL_40.txt` | Full batch prompt for A / critical |
| `PROJECT_B_CONSTRUCTIVE_40.txt` | Full batch prompt for B / constructive |
| `PROJECT_B_CRITICAL_40.txt` | Full batch prompt for B / critical |
| `AA_40_final.json` | Archived same-project final circuits |
| `AB_40_final.json` | Archived cross-project final circuits (A constructive, B critical) |
| `BA_40_final.json` | Archived swapped cross-project final circuits (B constructive, A critical) |
| `benchmark_lib.py` | Gate implementation, statevector simulation, constraints, fidelity |
| `grade_final.py` | Batch grader; saves scored JSON for each input |
| `requirements.txt` | NumPy dependency |
| `AA_40_scores.json`, `AB_40_scores.json`, `BA_40_scores.json` | Archived detailed per-question scores |
| `COMPARISON_40.csv` | Paired per-question outcomes for all three conditions |
| `COMPARISON_summary.json` | Accuracy totals and exact McNemar test results |

### Data availability caveat

Earlier documentation described the archive as containing all **four raw reasoning responses**, but the available source archive actually contained only **empty placeholder JSON objects** for these responses. Those placeholders have been **excluded** from this package to avoid implying that the original analyses were preserved. The four **input prompts** and all **three final synthesis outputs** are present. Original profile instructions and the complete final synthesis message transcripts are also not preserved here. If those originals are still accessible, adding them to a future revision would improve end-to-end reproducibility; until then, claims about the earlier analysis text cannot be independently audited from this repository alone.

## 9. Limitations and responsible interpretation

- **Context isolation and profile bias are intentionally packaged together**; the experiment does not cleanly estimate a separate causal effect for either component.
- Only **two profiles** and **three conditions** were examined, without a `BB` condition or repeated randomized trials.
- All tasks come from a **synthetic 3–5-qubit quantum preparation benchmark** and share technical conventions, which may limit generalization.
- **High pass rates** make additional gains difficult to detect.
- **Different JSON gate lists** measure representation changes, not necessarily changes in the prepared physical quantum state.
- A **project-only** setting provides context separation under the product's stated memory rules; it does not make the underlying model instances technically independent.
- Only the **final-circuit evaluation** is fully replayable from the provided code and data; the exact original text-generation process is partially documented.

No statistical significance or accuracy benefit from cross-project synthesis is claimed. The value of the study is the controlled comparison and verifiable scoring of a plausible multi-perspective workflow.

## 10. AI tool use

ChatGPT was used to help design and format the benchmark and prompts, generate the four perspective analyses and three final synthesis outputs, assist with validation and statistical reporting, and draft/edit research materials. Quantum circuits were evaluated using the included deterministic Python/NumPy simulator; the reference oracle was **not** shown to the evaluated model chats.

---

*Repository owner: [sun1430](https://github.com/sun1430). This README documents the archived 40-task study; no repository URL is asserted until the repository is published.*
