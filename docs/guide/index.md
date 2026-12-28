# User guide

The guide has two parts. **Phantoms** covers the computational human phantoms: loading them,
drawing them and scoring organ doses with PHITS. **Radiation therapy** covers the beams of
boron neutron capture therapy (BNCT).

<div class="grid cards" markdown>

-   **Phantoms**

    ---

    ![Three generations of adult male phantoms](../images/three_generations_AM.png)

    - [Overview](phantoms/index.md)
    - [MRCP phantoms (ICRP 145)](phantoms/mrcp.md)
    - [Voxel phantoms (ICRP 110)](phantoms/voxel.md)
    - [ORNL stylized phantoms](phantoms/ornl.md)
    - [Plotting](phantoms/plotting.md)
    - [Interactive 3D](phantoms/interactive.md)
    - [Organ dose with PHITS](phantoms/organ-dose.md)

-   **Radiation therapy**

    ---

    ![Kansai BNCT beam shaping assembly](../images/kansai_bsa_section.png)

    - [Overview](therapy/index.md)
    - [BNCT](therapy/bnct/index.md)
        - [Kansai BNCT Medical Center BSA](therapy/bnct/kansai.md)
        - [R-0223 BSA](therapy/bnct/r-0223.md)
        - [Interactive 3D BSA](therapy/bnct/interactive.md)
        - [Dump sources and neutron spectra](therapy/bnct/dumps.md)
        - [Dosimetry in phantoms (organs, tumor)](therapy/bnct/dosimetry.md)

</div>

[Recipes and troubleshooting](recipes.md) has short examples of common tasks and the fixes of common
errors. [Conventions](conventions.md) (coordinates, units and organ IDs) apply to both parts.
