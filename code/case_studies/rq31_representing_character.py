"""Case study — RQ31: How should dramatic character be represented computationally?

Builds docs/case-studies/rq31-representing-character.html and
docs/case-studies/rq31_representations.csv. Read-only with respect to data/.

The register asks: "One space, or multi-facet embeddings whose disagreements
are signal?" Its planned second facet (a character card written by a language
model) and third facet (network features) do not exist in the project data.
Three representations of the same speech do exist or can be computed without
a new embedding run, and RQ8 has compared speech with the catalogue's
description of each part. This study tests the question on those three.

What had been seen before the rules below were written
  The note in code/config.py that in the first whole-document run the length
  of a part could be read from five principal components (R squared 0.90).
  RQ4: in the site's space the ten nearest neighbours of a part share its
  gender 67% of the time (chance 57%) and its rank 32% (chance 21%). RQ8:
  speech and catalogue description hardly agree (rank correlation 0.04 in the
  play-adjusted space, 0.21 unadjusted). RQ11: nearest earlier parts share
  author, company and genre only a little above chance in the play-adjusted
  space. RQ28: the play-adjusted space takes out what the parts of a play
  share. Nothing had been computed with the whole-document vectors or with
  word frequencies, and no test below had been run in any form.

Representations (the 6,466 clustered parts)
  chunked   the site's vectors: the part is cut into pieces of 1,024 tokens,
            each piece is embedded, and the vectors are averaged
            (data/embeddings.npy)
  whole     one vector for the whole part, same model and instruction
            (data/embeddings_wholedoc.npy, the control run of July 2026)
  words     how often the part uses each of the 200 most frequent word forms
            of the corpus (modern spelling, lower case; a form is left out if
            more than half of its occurrences away from the start of a
            sentence are capitalised, which marks a name), as a share of the
            part's words, each word put on a common scale (mean 0, spread 1)
  Each is used as it stands ("unadjusted", rows of unit length) and
  "play-adjusted" by the steps of stage 04 (each part minus the mean of the
  other parts of its play; the length direction removed three times; unit
  length). For chunked this is the site's space.
  Similarity is the cosine. Neighbours are always parts of other plays.

Outside facts (none of them was used to build a representation)
  gender    female or male, from the part's catalogue line (rule of RQ27)
  rank      servant, royal, noble, gentry, commoner (rule of RQ28)
  author    for plays with exactly one named author
  genre     genre class of RQ21 (comedy, tragedy, history, tragicomedy, ...)
  decade    decade of first performance
  "Agreement" for a fact and a representation: for each part with the fact
  known, the share of its 10 nearest parts (of other plays, fact known) that
  have the same value; the mean over parts. Chance is the same figure when the
  10 are drawn at random from the parts of other plays. Intervals come from
  resampling plays (1,000 draws).

Tests fixed before any of them was run
  1. Do the representations agree? For each pair of representations: the mean
     number of parts that the two lists of 10 nearest have in common, and the
     rank correlation of the two similarities over 200,000 pairs of parts
     drawn at random (fixed seed). Unadjusted with unadjusted, play-adjusted
     with play-adjusted.
  2. What does each one know? Agreement for the five facts in the six spaces,
     beside chance.
  3. Length. How much of the length of a part (log of its words) can be read
     from the first five principal components of each space (the audit of
     stage 04).
  4. Are the disagreements signal? Take chunked and words. A "chunked-only"
     neighbour of a part is one of its 10 nearest in chunked that is not among
     its 100 nearest in words; a "words-only" neighbour is the reverse. For
     each fact: the share of chunked-only neighbours with the same value as
     the part, the share of words-only neighbours with the same value, and
     the difference, with an interval from resampling plays. The
     disagreements are signal if the interval excludes zero for at least two
     facts and the differences do not all point the same way (each
     representation is better on at least one fact). If they all point one
     way, one representation is simply better and the other adds nothing.
     Run for the unadjusted pair and for the play-adjusted pair. The same
     table is given for chunked against whole.
  5. Does a combination know more? The two similarities (chunked, words) are
     each put on a common scale and added. Agreement for the five facts with
     the combined similarity, beside each one alone. The combination helps on
     a fact if it is above both and the interval of its lead over the better
     one excludes zero.

Rating rule (fixed in advance)
  strong     test 4 holds for the unadjusted and for the play-adjusted pair,
             and the combination helps on at least two facts in both;
  promising  test 4 holds for at least one pair;
  weak       test 4 holds for neither.
  Whatever the rating, the page says that the register's own second and third
  facets were not tested.

Usage:  python code/case_studies/rq31_representing_character.py
"""
from __future__ import annotations

SLUG = "rq31-representing-character"


def main():
    raise SystemExit("rules written; the tests are added in the next commit")


if __name__ == "__main__":
    main()
