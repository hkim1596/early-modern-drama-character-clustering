"""Case study — RQ30: What is a defensible typology when cluster structure is weak?

Builds docs/case-studies/rq30-typology-weak-structure.html,
docs/case-studies/rq30_cores.csv and docs/case-studies/rq30_null_worlds.csv.
Read-only with respect to data/.

What had been seen before the rules below were written
  RQ1 (published): silhouette 0.02; five refits agree with the site's
  partition at 0.27 to 0.32 (adjusted Rand index); a member keeps on average
  32% of its cluster-mates; four clusters hold together and four do not.
  While the running time of a refit was measured for this study, one refit
  (seed 1) was compared with the site's partition (0.32) and with a refit on
  100 principal components (0.29). Nothing had been computed about cores, about
  a space without types, about outside labels or about the whole-document
  vectors.

The method under test (the project's notes of July 2026 call it "consensus
cores": many seeds, a table of how often two parts share a cluster, stable
cores)
  Refits      k-means, k = 25, n_init = 10, seeds 1 to 50, on the 6,466
              clustered parts in the play-adjusted space (the site's space).
  Together    for two parts: the share of the 50 refits in which they are in
              the same cluster.
  Core        two parts are tied if they are together in at least 90% of the
              refits. A core is a group of parts connected by such ties, with
              at least 10 members. A part in no core is a border part.
  The rule does not use the site's own partition (seed 42), so it can be
  applied to any space.

Tests fixed before any of them was run
  1. Against a space without types. Two kinds of made-up space keep the
     overall shape of the real one and have no types in them:
       normal    each principal component of the real space is replaced by
                 normal noise of the same spread;
       shuffled  the values of each principal component are shuffled among
                 the parts, each component by itself (this keeps the exact
                 distribution of every component and breaks every link
                 between components).
     Each made-up space is put on the unit sphere like the real one.
     (a) Agreement between refits (mean adjusted Rand index over the pairs of
         5 refits) in 10 normal and 10 shuffled spaces, beside the same
         figure for the first 5 refits of the real space.
     (b) Cores by the rule above (50 refits) in 2 normal and 2 shuffled
         spaces: number of cores, share of parts in a core.
     The method has something to find if the real space is above every
     made-up space on (a) and on the share of parts in a core.
  2. What the cores are. Number and size; share of the parts in a core; for
     each core the site cluster most of its members belong to and how many
     belong to it; how many site clusters have no core.
  3. Outside labels. Two labels that the space was not built from: the gender
     of the part and its rank (servant, royal, noble, gentry, commoner), both
     read from the part's line in the Wiggins catalogue (rules of RQ27 and
     RQ28). For each label: how well the site cluster of a part tells its
     label, measured as the share of the label's uncertainty that the cluster
     removes (mutual information divided by the entropy of the label), among
     core parts and among border parts, at equal numbers (the larger group is
     cut down at random to the size of the smaller, 200 draws), with an
     interval from resampling plays. Cores "carry the types" if the figure is
     higher among core parts for both labels and the interval of the
     difference excludes zero.
  4. Cores and typicality. The site already ranks the members of a cluster by
     typicality. (a) How well typicality tells a core part from a border part
     (share of pairs in the right order; 0.5 is chance), inside clusters.
     (b) Test 3 repeated with "the most typical members" in place of core
     parts: in each cluster as many members as the cluster has core parts,
     taken from the top of the typicality list. If (a) is above 0.9 and (b)
     gives the same figures as test 3, the cores add nothing to typicality.
  5. Another number of clusters. 20 refits at k = 15 and 20 at k = 40. Of the
     pairs of parts that are in one core at k = 25, the share that are
     together in at least 90% of the refits at k = 15 and at k = 40; the same
     share for pairs of border parts that share a site cluster.
  6. Another representation. The whole-document vectors of the same parts
     (one vector for the whole part, not the mean of its chunks;
     data/embeddings_wholedoc.npy), adjusted for play and length in the same
     way, 50 refits. Of the pairs of parts in one core of the site's space,
     the share that are together in at least 90%, and in at least 50%, of the
     refits there; the same for pairs of border parts that share a site
     cluster, and for all pairs of parts.

Rating rule (fixed in advance)
  strong     test 1 holds, cores carry more of both outside labels (test 3),
             and more than half of the core pairs stay together in at least
             50% of the refits of the other representation (test 6);
  promising  test 1 holds and one of the other two fails or is mixed;
  weak       test 1 fails.
  The question also asks whether the method can be argued for other corpora.
  One corpus cannot show that; the page says so whatever the rating.

Usage:  python code/case_studies/rq30_typology_weak_structure.py
"""
from __future__ import annotations

SLUG = "rq30-typology-weak-structure"


def main():
    raise SystemExit("rules written; the tests are added in the next commit")


if __name__ == "__main__":
    main()
