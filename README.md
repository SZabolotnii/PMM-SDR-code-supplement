# PMM-SDR — Code Supplement

Reproducibility package for the paper

> **PMM Amplitude Estimation for SDR Baseband under Non-Gaussian Radio-Frequency Noise**
> S. Zabolotnii, V. Koval, A. Chepynoha — *Visnyk NTUU KPI, Seriia Radiotekhnika, Radioaparatobuduvannia* (RADAP).

This bundle reproduces the **PATP / heavy-tail / platykurtic** experiments (Tables 3–4,
the real-RF table, and Figs 3–5 of §6.1) that demonstrate the PMM/PATP family as a
**two-sided, harmless-at-Gaussian** estimator family, in contrast to the one-sided
robust Huber baseline.

It is self-contained: the estimator code is vendored under `pmm_patp/` (extracted from
the [`sdr-kunchenko`](https://github.com/SZabolotnii/sdr-kunchenko) research repository).
**No R is required** for the headline results; R + EstemPMM only adds the PMM2/PMM3 columns.

---

## 1. Install

```bash
python -m venv .venv && source .venv/bin/activate    # Python ≥ 3.10
pip install -r requirements.txt
```

Optional — PMM2/PMM3 comparison columns (needs R ≥ 4.x):

```r
install.packages("EstemPMM")          # CRAN, ≥ 0.3.2
```
```bash
pip install rpy2>=3.5
```
If `rpy2`/EstemPMM are absent, the runner prints `oracle_available: false` and simply
omits the PMM2/PMM3 columns; **OLS, Huber, PMM_FRAC, PATP\*, and AUTO_EXT still run**.

## 2. The PATP estimator in one line

The S=2 PATP score is `ψ(ε) = sign(ε)·|ε|^{p₂(α)}` with the exponent map
`p₂(α) = 1/2 + (1/2)α + α²` (so `p₂(0)=1/2` fractal, `p₂(½)=1` linear≡OLS, `p₂(1)=2` power).
It is realized by `pmm_patp.fractional.pmm_frac_amplitude(y, s, alpha=patp_power(2, α))`.
See `pmm_patp/basis.py` (`patp_power`) and `pmm_patp/fractional.py`.

## 3. Reproduce the paper artifacts

| Paper artifact | Command | Output |
|---|---|---|
| **Table 3** (heavy-tail RE) | `python run_patp.py --config configs/config_patp_mc.yaml --jobs -1` | `results_patp_mc/exp1b_patp_mc_summary.csv` (+ `_patp_sweep.csv`) |
| **Table 4** (platykurtic RE) | `python run_patp.py --config configs/config_patp_platy.yaml --jobs -1` | `results_patp_platy/exp1b_patp_platy_summary.csv` |
| **Real-RF table** (Mavic, Parrot) | `python run_patp.py --config configs/config_patp_real.yaml --jobs -1` | `results_patp_real/...` — *needs Tampere data, see §4* |
| **Fig 3** RE(α) curves | `python plot_patp.py --config configs/config_patp_mc.yaml` | `figures_patp_mc/fig_patp_re_vs_alpha.pdf` |
| **Fig 4** α\* vs γ̂₄ | `python plot_patp.py --config configs/config_patp_mc.yaml` | `figures_patp_mc/fig_patp_alpha_star_vs_kurtosis.pdf` |
| **Fig 5** regime map (Huber vs PMM/PATP) | `python plot_patp_regime.py` | `figures_patp_mc/fig_patp_regime_map.pdf` |

Pass/fail criteria (re_patp_heavy ≥ 1.5, re_patp_gaussian ≥ 0.95, auto_ext_safety ≤ 1.05, …):

```bash
python verify_patp.py --results-dir results_patp_mc
python verify_patp.py --results-dir results_patp_platy
```

The synthetic runs need **no external data** and finish in a few minutes on a laptop
(`--jobs -1` uses all cores; α-stable generation via `scipy.stats.levy_stable` dominates).
Seeds are fixed (`seed: 42`); the MC SNR grid is a replication label (synthetic noise
power is set by the generator).

## 4. Data for the real-RF table (optional)

The real-RF rows use **Tampere DJI OcuSync** over-the-air I/Q recordings (int16 interleaved):

- Source: Zenodo record **4264467** (DroneRF / Tampere OcuSync captures).
- Place the `.bin` files under `data/tampere_extract/` (paths in `configs/config_patp_real.yaml`),
  or edit `iq_path` / set `$KU_IQ_PATH`.
- The runner scans the file, keeps leptokurtic blocks (`γ̂₄ > 3`, `|γ̂₃| < 0.5`) as the
  empirical heavy-tail perturbation, and runs the same estimators.

The `RadioML2018` platykurtic real-noise result quoted in the paper (PMM3, RE = 1.74) comes
from the parent `sdr-kunchenko` repository (`exp1a-final` tag); it is not re-run here.

## 5. Verify against our numbers

`expected_results/` holds the summary CSVs, α-sweep CSVs, verification reports, and run
manifests (git SHA, platform, config) we obtained. Diff your regenerated
`results_*/..._summary.csv` against the matching file there. Headline values:

- α-stable αₛ=1.2/1.5/1.8 → PATP\* RE ≈ 5083 / 63 / 3.3 (α\*=0); Gaussian → 1.00.
- uniform / Beta(2,2) → PMM3 RE ≈ 3.15 / 1.53; Huber ≈ 0.97 / 0.85 (**below OLS**).
- real Mavic / Parrot (γ̂₄>3) → PATP\* RE ≈ 1.03 / 2.81.

## 6. Layout

```
pmm_patp/          vendored estimators (basis, fractional, dispatch_ext, inference,
                   pooled, cumulants, heavy_tail; optional oracle→EstemPMM)
run_patp.py        Monte-Carlo driver (α-sweep + Huber + AUTO_EXT)
verify_patp.py     pass/fail criteria checker
plot_patp.py       Figs 3–4 ;  plot_patp_regime.py  Fig 5
configs/           config_patp_{mc,platy,real}.yaml
expected_results/  reference summaries / reports / manifests
```

## 7. Citation

If you use this code, please cite the paper above and the PATP theory note
(arXiv:2605.14610). Licensed under MIT (see `LICENSE`).
