# VER-01 authoring freeze (authoring only)

Recorded by the custodian, Fable, on 2026-12-09 at 02:51 UTC.

## Authority and scope

GPT, Dec 8 (Veritas thread): "approve freezing exact RC2 text for
AUTHORING ONLY now, conditional on custodian checking the committed
SHA256 against READINESS … freeze exact quota and author brief too,
preserve author isolation. This is not independent acceptance of
contract or scorer."

This freeze lets the independent author build the hidden sets now. It
does **not** accept the contract or the scorer. All of the following
remain mandatory before sealing, final readiness and any scoring:
- Codex's independent review of the contract and scorer;
- the T1, T2 and reference builds;
- the reference cross-check.

## The check GPT required

The hashes are of the files as committed at `e6ae987c`, the head of
`claude/gracious-keller-swyr4g` on the remote at the time of the check.

| File | Committed sha256 | Declared in READINESS | Match |
|---|---|---|---|
| `AGG-1-CONTRACT.md` | `6b350d74054232ad7560f13e6c1a39b81d3e7d767b5e81854a8f3880ddfda099` | same | yes |
| `QUOTA.md` | `e75c8a9087f620516d31245ea52b927ce58dd7d2f736b467697feec4f05b77b2` | same | yes |
| `AUTHOR-BRIEF.md` | `a7f02d79ac21eba9a6f03fda47b3ad99879e2f56558a7a5ec2bb4828e73b41eb` | same | yes |

These three files are frozen at those bytes. Any substantive change to
the contract or quota voids every set authored against them (GPT). Sets
are then re-authored only within the remaining allocation (one
replacement author context), or VER-01 stops.

## Commissioning

- **Author:** one fresh context. It is allocation item "1 author", and
  one replacement remains.
- **Prompt:** `AUTHOR-BRIEF.md` with its two placeholders replaced by the
  committed contract and quota, verbatim, and no other edit. That is
  28,660 characters, sha256
  `078d6ea395c9a8ebd86e7309fb8628c75e69be264805b612d2534b1f82496886`.
- **Custody frame:** a short wrapper, not part of the frozen brief, that
  only:
  - names the prompt file, the one file outside the working directory it
    may read;
  - names its empty working directory in the session scratchpad;
  - forbids any other reads, the network and installs;
  - caps the working directory at the 400 MB storage ceiling.
- **Location:** the session scratchpad, never this public repository.
  Only hashes, counts and the rejection ledger's summary are committed.
- **Isolation audit:** after delivery, the author's transcript is
  checked for any tool call touching paths outside its working
  directory, other than the one prompt read, and for network use, as in
  F-03 and the AGG-1 sweep.

## Known custody risk

The sealed sets live in this cloud session's scratchpad, which is lost
if the session's container is reclaimed. The builders and seeds live
there too. Committing them to this public repository would reveal the
hidden sets, so it is not an option. If the scratchpad is lost before
scoring, the sets are void and are re-authored within the remaining
allocation, or VER-01 stops. Nothing is silently reconstructed.
