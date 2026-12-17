---
hide:
  - navigation
  - toc
---

# Roadmap candidates

## A. Terminal pipeline

<div class="pk-term">
<div class="pk-term-bar"><span></span><span></span><span></span><code>phitskit pipeline</code></div>
<div class="pk-term-body">
<div class="pk-term-row"><span class="pk-term-n">[01]</span><span class="pk-term-ph">PREPARE</span><span class="pk-term-t">load</span><span class="pk-term-d">MRCP, voxel, ORNL or a BSA</span><span class="pk-term-ok">OK</span></div>
<div class="pk-term-row"><span class="pk-term-n">[02]</span><span class="pk-term-ph">PREPARE</span><span class="pk-term-t">visualise</span><span class="pk-term-d">cuts, 3D, interactive</span><span class="pk-term-ok">OK</span></div>
<div class="pk-term-row"><span class="pk-term-n">[03]</span><span class="pk-term-ph">PREPARE</span><span class="pk-term-t">check</span><span class="pk-term-d">overlaps, gaps, volumes</span><span class="pk-term-ok">OK</span></div>
<div class="pk-term-row"><span class="pk-term-n">[04]</span><span class="pk-term-ph">SIMULATE</span><span class="pk-term-t">write input</span><span class="pk-term-d">sources, tallies, weight windows</span><span class="pk-term-ok">OK</span></div>
<div class="pk-term-row"><span class="pk-term-n">[05]</span><span class="pk-term-ph">SIMULATE</span><span class="pk-term-t">run phits</span><span class="pk-term-d">cached runs</span><span class="pk-term-ok">OK</span></div>
<div class="pk-term-row"><span class="pk-term-n">[06]</span><span class="pk-term-ph">ANALYSE</span><span class="pk-term-t">read tallies</span><span class="pk-term-d">any ANGEL output</span><span class="pk-term-ok">OK</span></div>
<div class="pk-term-row"><span class="pk-term-n">[07]</span><span class="pk-term-ph">ANALYSE</span><span class="pk-term-t">map results</span><span class="pk-term-d">organ doses, Bragg peaks, spectra</span><span class="pk-term-ok">OK</span></div>
<div class="pk-term-row pk-term-end"><span class="pk-term-n">&gt;&gt;</span><span class="pk-term-ph">OUTPUT</span><span class="pk-term-t">dose</span><span class="pk-term-d">organ dose, spectra, maps</span><span class="pk-term-ok">DONE</span></div>
</div>
</div>


## B. Chevron pipeline

<div class="pk-chev">
<div class="pk-chev-step pk-chev-prepare"><span class="pk-chev-n">01</span><strong>Load</strong><small>MRCP, voxel, ORNL or a BSA</small></div>
<div class="pk-chev-step pk-chev-prepare"><span class="pk-chev-n">02</span><strong>Visualise</strong><small>cuts, 3D, interactive</small></div>
<div class="pk-chev-step pk-chev-prepare"><span class="pk-chev-n">03</span><strong>Check</strong><small>overlaps, gaps, volumes</small></div>
<div class="pk-chev-step pk-chev-simulate"><span class="pk-chev-n">04</span><strong>Write input</strong><small>sources, tallies, weight windows</small></div>
<div class="pk-chev-step pk-chev-simulate"><span class="pk-chev-n">05</span><strong>Run PHITS</strong><small>cached runs</small></div>
<div class="pk-chev-step pk-chev-analyse"><span class="pk-chev-n">06</span><strong>Read tallies</strong><small>any ANGEL output</small></div>
<div class="pk-chev-step pk-chev-analyse"><span class="pk-chev-n">07</span><strong>Map results</strong><small>organ doses, Bragg peaks, spectra</small></div>
</div>
<div class="pk-chev-phases"><span style="flex:3">Prepare</span><span style="flex:2">Simulate</span><span style="flex:2">Analyse</span></div>


## C. Blueprint schematic

<div class="pk-bp">
<div class="pk-bp-phases"><span style="grid-column:1/4">PREPARE</span><span style="grid-column:4/6">SIMULATE</span><span style="grid-column:6/8">ANALYSE</span></div>
<div class="pk-bp-nodes">
<div class="pk-bp-node"><span class="pk-bp-n">S01</span><strong>Load</strong><code>load_mrcp()</code><small>MRCP, voxel, ORNL or a BSA</small></div>
<div class="pk-bp-node"><span class="pk-bp-n">S02</span><strong>Visualise</strong><code>plot_3d()</code><small>cuts, 3D, interactive</small></div>
<div class="pk-bp-node"><span class="pk-bp-n">S03</span><strong>Check</strong><code>organ_table()</code><small>overlaps, gaps, volumes</small></div>
<div class="pk-bp-node"><span class="pk-bp-n">S04</span><strong>Write input</strong><code>write_mrcp_input()</code><small>sources, tallies, weight windows</small></div>
<div class="pk-bp-node"><span class="pk-bp-n">S05</span><strong>Run PHITS</strong><code>run_phits()</code><small>cached runs</small></div>
<div class="pk-bp-node"><span class="pk-bp-n">S06</span><strong>Read tallies</strong><code>read_tally()</code><small>any ANGEL output</small></div>
<div class="pk-bp-node"><span class="pk-bp-n">S07</span><strong>Map results</strong><code>read_bnct_doses()</code><small>organ doses, Bragg peaks, spectra</small></div>
</div>
</div>

