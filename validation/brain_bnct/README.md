# Brain BNCT validation campaign

Reproduces three published brain-tumor BNCT dosimetry studies with phitskit, in the ORNL adult
male phantom (and, optionally, MRCP AM). See the docstring of `campaign.py` for the studies.

```
python campaign.py --list      # what is done, what is pending
python campaign.py             # run what is pending (ORNL runs, a few minutes each)
python campaign.py --mrcp      # also the long MRCP run of V2
python campaign.py --pause     # from a second terminal: stop after the current run
```

The campaign can be stopped at any time and resumed with the same command:

* **Pause cleanly:** `python campaign.py --pause` (or create a file named `PAUSE` here). The
  run in progress finishes, then the campaign stops and says it is safe to close the laptop.
* **Stop now:** Ctrl+C, or interrupt the notebook kernel. PHITS is killed; only the run in
  progress is lost and is redone on resume.
* **Resume:** run the same command again. Finished runs (folders in `runs/` with a
  `phitskit_run.json`) are loaded in seconds, not run again.

Results are rewritten after every run: `results/V1.csv`, `V2.csv`, `V3.csv`, and
`results/progress.csv` (time, case, status, seconds) as the log. From a notebook:
`import campaign; campaign.main(["--only", "V1"])`.

Assumptions to state in the article: V1 places the ORNL head (brain semi-axes 6.6 x 8.6 x
5.75 cm) where the reference used the Snyder head (6 x 9 x 6.5 cm), with the beam from the
vertex; the ORNL skin is one organ for the whole body, so the scalp dose is taken from the
organ dose mesh around the head. V3 approximates the reference GTV by a 2.2 cm sphere and lets
the BSA overlap the body as in the reference set-up (source 1 cm from the skin).
