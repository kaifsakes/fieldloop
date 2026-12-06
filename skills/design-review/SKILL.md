---
name: design-review
description: The fieldloop design loop (L5). Takes a design document, protocol revision, data protocol, research plan or release manifest through a numbered revision, an independent reviewer pass, sign-offs from every affected role and the user's approval. Use before building anything big or changing a contract.
---

# Design review (loop L5)

1. **Author** (the owning role) writes or updates the document from `docs/templates/DESIGN_DOC.md`:
   - a status line: `Revision N, <date>, DRAFT`;
   - numbered requirements (FW-n, APP-n, DB-n, EMU-n; `PR-n` is reserved for pre-registration);
   - "User decisions" (only the user fills these);
   - a review log.
2. **Reviewer.** Spawn `fieldloop:reviewer` on the document, cold: give it the path, not your summary. It writes `docs/reviews/<doc>-rev<N>.md` with Blocking / Should / Nits / Questions for the user.
3. **Author revises.** Each blocking item is fixed or answered in the review log. Bump the revision.
4. **Sign-offs.** Every affected role confirms in the review log: "firmware-engineer confirmed rev N: <notes>". For a contract change, both sides confirm, and the golden vectors are regenerated and byte-matched in the same change (L4).
5. **The user approves.** The lead asks with a 5-line summary: what changes, what it costs, the risks, what it unblocks, and the open questions. On approval, the status line becomes `APPROVED by the user, <date>: revision N` and the lead records `D<n>`.
6. Only now does building start. Spikes before approval are labelled throwaway.
