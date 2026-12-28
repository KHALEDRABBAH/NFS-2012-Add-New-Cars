# Architecture Diagrams

Source-controlled Mermaid diagrams verified against commit `18d533d` of `NFS-2012-Add-New-Cars`.

| Diagram | Purpose |
| :--- | :--- |
| [`system-context.mmd`](system-context.mmd) | Trust, legal, and clean-room boundaries between the legitimate EA copy, community vehicle bundles, and this repository's open-source tooling. |
| [`database-erd.mmd`](database-erd.mmd) | Verified entity-relationship model across `VEHICLELIST.BNDL`, `GAMEPLAY.BNDL`, `TRIGGERS.BNDL`, `UI/LANGUAGE`, and `UI/SCREENS2`. |
| [`engine-pipeline.mmd`](engine-pipeline.mmd) | Build-time bundle pipeline and 6-phase runtime ASI patch flow inside `NFS13.exe` (`v1.5.0.0`). |

All diagrams render natively on GitHub and are accompanied by prose explanations in [`docs/ENGINE_INTERNALS.md`](../docs/ENGINE_INTERNALS.md).
