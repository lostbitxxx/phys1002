# Scientific revisions (for the research note)

Log of citation and cut-wording changes that were actually applied to the paper draft. Use this in note Section C (or the scientific-revisions block). Declined reviewer suggestions are listed only so the note can show judgment; they are not revisions.

Date of this batch: 29 November 2026.  
File touched: `paper/introduction.tex`.  
Protocol source of truth for the Dittmann numbers: `protocol.md`, swap 1.

---

## Revision applied

### R1. Dittmann J0740 radius swap — name the headline interval

**Prompt / trigger.** Reviewer note that “fully ionized hydrogen analysis” is ambiguous because Dittmann et al. (2024) publish two \(H_{\mathrm{full}}\) 68% windows: the unbounded headline \(12.92^{+2.09}_{-1.13}\) km (11.79–15.01 km) and the \(R_{\mathrm{eq}}<16\) km comparison window (11.74–14.25 km).

**Decision.** Apply the short fix (option 2): state the unbounded joint NICER+XMM headline interval and the test mass from the predeclared protocol. Do not add an \(R_{\mathrm{eq}}\) essay or use Salmi’s \(2.073\,M_\odot\) for this swap.

**Before.**  
The first replaces the J0740+6620 radius cut with the fully ionized hydrogen analysis of Ref. [Dittmann:2024].

**After.**  
The first replaces the J0740+6620 radius cut with the unbounded joint NICER and XMM-Newton fully ionized hydrogen headline of Ref. [Dittmann:2024], \(R_{\mathrm{eq}}=12.92^{+2.09}_{-1.13}\) km at 68% credibility, so the model's nonrotating circumferential radius at \(2.08\,M_\odot\) must lie in 11.79–15.01 km.

**Why it is scientific, not cosmetic.** The swap cut is defined only once the interval is chosen. Naming 11.79–15.01 km and \(2.08\,M_\odot\) makes the introduction match `protocol.md` and removes confusion with the tighter comparison window.

---

## Considered and not applied (same review pass)

These were reviewed against the draft, the protocol, and the solver. They were left unchanged.

### N1. Romani \(2.18\,M_\odot\) mass-floor phrasing

Suggestion: write out \(M_{\mathrm{NS}}=2.35\pm 0.17\,M_\odot\) so readers do not confuse \(2.18\,M_\odot\) with the joint-population \(M_{\max}\) bounds in Romani et al. (2022).

**Left as is.** The sentence already says the floor comes from the adopted trimmed mass of J0952−0607; \(2.18\,M_\odot\) is that \(1\sigma\) lower edge. `protocol.md` already records that the multi-pulsar \(M_{\max}>2.19\,M_\odot\) bound is not this floor. Extra digits would be style parallel to Fonseca, not a cut or citation fix.

### N2. Crust citation and splice rule

Suggestion: draft vs code conflict — attribute Haensel & Potekhin (2004) and the density-and-pressure splice, not Douchin & Haensel (2001) alone.

**Left as is (already correct).** Current `paper/introduction.tex` already cites the SLy fit of Haensel and Potekhin (2004) up to the bottom of the Douchin and Haensel (2001) inner crust, and keeps crust rows only when density and pressure both lie below the core’s first row. That matches `solver/sly4_crust.py` and `solver/eos.py` `attach_crust`. No edit.

---

## How to cite this in the note

Example wording for a scientific-revision paragraph:

> One introduction revision named the Dittmann et al. (2024) unbounded headline 68% radius window (11.79–15.01 km at \(2.08\,M_\odot\)) for the first sensitivity swap, because that paper also prints a tighter \(R_{\mathrm{eq}}<16\) km comparison window. Proposed expansions of the Romani mass-floor sentence and a crust re-citation were checked against the protocol and the solver and declined; the existing wording already matched the adopted cut and the attachment code.
