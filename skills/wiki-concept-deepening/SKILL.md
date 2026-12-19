---
name: wiki-concept-deepening
description: Merge many small concept pages about the same topic, written from different sources, into one standalone deepened page. Use after concept extraction, when duplicates and contradictions pile up across sources and a reader should not have to open ten files to learn one idea.
---

# Wiki concept deepening

## Purpose

Turn a pile of near-duplicate concept pages into one page that stands on its
own: the shared idea, where sources agree, where they disagree, and which
number belongs to whom.

## Workflow

1. **Cluster by topic, not by source.** Group concept pages that treat the
   same idea across different sources. Automated similarity clustering is a
   good first pass; expect many singletons and review borderline clusters by
   hand before merging.
2. **Read the cluster, not the raw sources.** The concept pages already carry
   evidence and limits. Deepening merges pages; it does not re-extract the
   original books, videos, or posts.
3. **Write one standalone page.** A reader who opens only this page should
   get the mechanism, the steps or components, the conditions where it
   holds, and the known limits — without chasing links. Keep links few and
   readable, to genuinely related pages only.
4. **Attribute every number.** Each figure keeps its owner and its condition:
   who measured it, in what setting, over what period. Never average two
   sources' numbers into a third number nobody reported.
5. **Show contradictions on both sides.** When sources disagree, present
   both positions with their conditions instead of deleting one or silently
   picking a winner. A disagreement with named conditions is information; a
   hidden one is a trap.
6. **Record coverage honestly.** Track which concept pages entered which
   cluster. Pages outside any cluster are not deepened — say so in counts
   instead of claiming everything was merged.

## Evidence

This workflow has run at scale: 127,028 clusters covering 177,164 concept
pages, with the first automated clustering pass producing 126,532 clusters
in under four minutes.

## Limits

- Automated clustering over-splits: in the run above, most clusters were
  singletons, so cluster count is not topic count.
- Merging cannot fix a wrong concept page; it can only expose the conflict.
- Contradictions still need human judgment about which conditions differ.

## Verification

- Every page in the cluster is either merged or listed as excluded, with a
  reason.
- Every number on the page names its source and condition.
- No contradiction present in the inputs disappeared without both sides
  being shown.
- The page reads standalone: no sentence requires opening another file.
