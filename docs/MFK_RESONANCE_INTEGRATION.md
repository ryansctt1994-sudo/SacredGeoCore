# MFK Resonance × SacredGeoCore — v3.1 integration design

Status: proposed application architecture, not an implemented music player. The conversation prototype demonstrated numerical geometry exploration; it did not execute the Python kernel or ingest audio. MFK Resonance is intended to live in a separate application repository, consuming SacredGeoCore at an explicitly pinned commit and respecting its MIT notice.

## Separation of responsibilities

- Audio DSP: decoded local audio samples, FFT, RMS, waveform, harmonics and phase. Record sampling rate, window, normalization and units; sampled digital amplitude is not calibrated sound pressure.
- Acoustic engine: separate idealized Chladni plate, membrane and interference models. Record geometry, material parameters, boundary conditions, excitation and model limitations. Frequency alone does not determine a physical nodal pattern.
- SacredGeoCore: exact geometry, algebra, canonical receipts and reproduction status. Existing objects include SGC.PENTAGRAM.PHI, SGC.VESICA, SGC.PLATONIC and the exceptional algebra ladder. Flower of Life, Metatron's Cube and Sri Yantra are proposed extensions, not verified kernel objects.
- MFK rendering: artistic mapping of audio features to geometry, retro/alchemical skins, animation, and future video export and Divine Atlas Cymatics Hall integration.

## Evidence boundary

MEASURED: digital sample-derived quantities; MODELED: predictions under explicit assumptions; VERIFIED: mathematical invariants with independently checked receipt integrity and explicitly stated verification scope; SYMBOLIC: artistic or traditional interpretation; EXPERIMENTAL: unvalidated research. Numerical rendering is not exact mathematical proof. A 432 Hz input may control dodecahedron rotation artistically but does not establish a physical dodecahedral resonance. LOOM remains non-evidentiary; no automatic promotion to FORGE, formal proof or R2.

## Proposed integration milestones

1. MFK.AUDIO.CORE: browser playback, waveform, FFT, EQ.
2. MFK.SGC.BRIDGE: pinned artifact export and receipt validation, preserving kernel boundaries.
3. MFK.CYMATICS: idealized models and independent validation against known solutions and calibrated physical experiments.
4. MFK.FIREWALL: explicit evidence labels, provenance and default-deny claim transitions.
5. MFK.SKIN.ENGINE: retro skins and geometry rendering.
6. MFK.VIDEO.STUDIO: recording/export subject to browser capabilities.
7. MFK.ATLAS.BRIDGE: Divine Atlas Cymatics Hall interface.
8. MFK.MOBILE: native support and performance testing.

Suggested application stack: TypeScript, Web Audio API, Canvas/WebGL; separate Python kernel execution. None of these application modules is shipped by Phase I–II. No universal codec support, mobile app, physical calibration, or audio/video export is asserted.
