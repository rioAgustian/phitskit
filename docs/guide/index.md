# User guide

The guide has two parts. **Phantoms** covers the computational human phantoms: loading them,
drawing them and scoring organ doses with PHITS. **Radiation therapy** covers the beams:
proton therapy and boron neutron capture therapy (BNCT).

<div class="grid cards" markdown>

-   **Phantoms**

    ---

    ![Three generations of adult male phantoms](../images/three_generations_AM.png)

    - [Overview](phantoms/index.md)
    - [MRCP phantoms (ICRP 145)](phantoms/mrcp.md)
    - [Voxel phantoms (ICRP 110)](phantoms/voxel.md)
    - [ORNL stylised phantoms](phantoms/ornl.md)
    - [Plotting](phantoms/plotting.md)
    - [Interactive 3D](phantoms/interactive.md)
    - [Organ dose with PHITS](phantoms/organ-dose.md)

-   **Radiation therapy**

    ---

    ![Kansai BNCT beam shaping assembly](../images/kansai_bsa_section.png)

    - [Overview](therapy/index.md)
    - [Proton therapy](therapy/proton/index.md)
        - [Tutorial 1: a Bragg peak](therapy/proton/first-bragg-peak.md)
        - [Beam, phantom and simulation options](therapy/proton/options.md)
        - [Working with results](therapy/proton/results.md)
        - [Tutorial 2: a spread-out Bragg peak](therapy/proton/sobp.md)
        - [Troubleshooting](therapy/proton/troubleshooting.md)
    - [BNCT](therapy/bnct/index.md)
        - [Kansai BNCT Medical Center BSA](therapy/bnct/kansai.md)
        - [Optimised Ardana & Sardjono BSA](therapy/bnct/ardana-sardjono.md)
        - [Interactive 3D BSA](therapy/bnct/interactive.md)
        - [Dump sources and neutron spectra](therapy/bnct/dumps.md)
        - [Dosimetry in phantoms (organs, tumour)](therapy/bnct/dosimetry.md)

</div>

[Conventions](conventions.md) (coordinates, units and organ IDs) apply to both parts.
