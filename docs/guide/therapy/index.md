# Radiation therapy: overview

phitskit builds ready-to-run PHITS models of therapy beams. Each one is a single call that
writes the input, runs PHITS and reads the results.

<div class="grid cards" markdown>

-   **[Proton therapy](proton/index.md)**

    ---

    ![Spread-out Bragg peak](../../images/sobp_10_15.png)

    Pencil beams in water, Bragg-peak metrics, the Bortfeld model and spread-out Bragg peak
    (SOBP) design.

    `pk.simulate_water(pk.proton_beam(150))`

-   **[BNCT](bnct/index.md)**

    ---

    ![Optimized Ardana & Sardjono BSA](../../images/ardana_sardjono_bsa_section.png)

    Accelerator-based beam shaping assemblies (BSA), the port neutron spectrum and the five
    IAEA free-beam criteria.

    `pk.simulate_bsa(pk.load_bsa("kansai"))`

</div>
