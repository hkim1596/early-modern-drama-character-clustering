"""Case study — RQ33: How do survival bias and lost plays distort genealogies?

Builds docs/case-studies/rq33-survival-and-lost-plays.html and
docs/case-studies/rq33_further_loss.csv. Reads
docs/case-studies/rq33_catalogue_counts.csv and
docs/case-studies/rq33_catalogue_tables.csv (counts made from Wiggins's
catalogue by rq33_wiggins_parse.py). Read-only with respect to data/.

The worry. The site offers, for every part, the most similar earlier parts of
other plays. A reader may take the nearest earlier part for a source. But most
plays of the period are lost, the corpus holds only part of what survives, and
the order of two plays in time depends on dates that are often estimates. The
register asks what conditions any claim of influence must carry, and names
three things: the share of parts with a year of first performance (82.9%),
the rates of lost plays by decade and company, and the limits of a measure
that reads words only (proposition 25 of the survey).

The source for lost plays. Martin Wiggins, British Drama 1533-1642: A
Catalogue, volumes I to IX (1533 to 1636; volume X, 1637 to 1642, was not
available). Every entry opens with one of three headings: TEXT (a text
survives), EVIDENCE (the play is lost and known from records) or
EVIDENCE/TEXT (part survives). The counts were made by a program from the
text layer of the nine volumes, which is poor in places. Per-entry numbers
are not exact in parts of volumes I, II and VIII, so only counts are
published, never a statement about one entry.

What had been seen before the rules below were written
  The totals of the count by volume, by decade and by three kinds of first
  production (a playing company named, another production named, none read),
  and so the overall surviving shares. A comparison of the catalogue numbers
  of the corpus plays with the count (435 of 446 fall on entries read as
  "text survives"). In the project's table: the forms in which dates are
  written, the agreement of its two date sources (the same year for 68% of
  plays, within 2 years for 90%, within 5 for 95%), and the titles of the
  first 60 plays without a date. Known from general reading: most plays
  named in Henslowe's diary are lost. Not seen: any count by company or by
  genre, any removal of plays, any test below.

Tests fixed before any of them was run
  1. The loss the catalogue records (a description; the totals had been seen).
     Status T = text survives, E = lost, P = part survives, ? = not read.
     Surviving share = (T + P) / (T + E + P); entries not read are left out,
     and the share is given again with all of them counted as lost and as
     surviving. By the nine periods of the volumes (1533-66, 1567-89,
     1590-97, 1598-1602, 1603-08, 1609-16, 1617-23, 1624-31, 1632-36) and by
     decade; by kind of first production (men's company, boys' company,
     court, civic, academic, household, other, none read); by company, for
     companies with at least 10 entries. Reading fixed now: the share is a
     ceiling, since a lost play is counted only if a record of it survives.
  2. From the surviving texts to the corpus. Corpus plays with a catalogue
     number, placed in the nine periods by the number, as a share of the
     entries with a surviving text and of all entries read. Corpus plays
     without a catalogue number are counted and described.
  3. Is loss random in the respects the catalogue records? Inside the nine
     periods, by a pooled odds ratio (Mantel-Haenszel) with a two-sided p
     from 2,000 shuffles of status inside periods:
     a. entries with a named playing company against entries with another
        named production;
     b. among entries with a named playing company: each genre class
        (comedy, tragedy, history, other genre named, no genre read) against
        the rest. The genre of a lost play is often the cataloguer's
        inference from its title, and the page says so;
     c. the Admiral's Men and its later names against the Chamberlain's and
        King's Men (the first has an account book, Henslowe's diary; the
        second has none).
  4. Further loss. The corpus cannot be given back its lost plays, but more
     can be taken away. Whole plays are removed at random and the
     nearest-earlier links of the parts that remain are compared with their
     links in the full corpus. Each play is kept with a probability set by
     the period of its first performance (plays before 1533 take the first
     period, plays after 1636 the last). Scenarios:
       S1  the surviving shares of test 1 by period, all entries;
       S2  the same for entries with a named playing company;
       S3  the surviving share of the Admiral's Men's entries (with its
           later names), applied to every period;
       S4  one half, in every period.
     200 removals for each scenario (seeds 0 to 199), in the play-adjusted
     space and in the unadjusted space. Measures, over the parts kept that
     still have an earlier part of another play:
       a. the nearest earlier part is the same as in the full corpus (share;
          this must be close to the mean keeping probability, by arithmetic);
       b. the place, in the full corpus's list for that part, of the part
          now found nearest: share in the first 3, share in the first 10,
          median;
       c. followers (the number of later parts that have a part among their
          10 nearest earlier parts): rank correlation between the reduced
          and the full corpus, and how many of the 20 most followed parts
          of the full corpus (among those kept) are among the 20 most
          followed of the reduced corpus;
       d. first appearance of each of the 25 site clusters: the year of its
          earliest member and of its fifth earliest, reduced minus full.
     Reading fixed now: the experiment shows what one more loss does to the
     corpus as it stands. To read it as a measure of the loss already
     suffered, one must assume that plays were lost at random with respect
     to how their parts speak; test 3 shows where the catalogue contradicts
     that assumption.
  5. What stands in for a lost predecessor? For every part, the play of its
     nearest earlier part is removed and the new nearest earlier part is
     found (no chance involved). Shares in which the substitute has the same
     site cluster as the part removed, the same author (both known), and a
     year of first performance within 5 years of it; beside each, the share
     for a random earlier part of another play (one draw for each part,
     seed 2026). The named lineages of case study RQ6 are shown as examples.
  6. Dates. The table gives two dates of first performance for most plays
     (the Annals date, which the site uses, and the catalogue's best guess)
     and often limits. The nearest-earlier graph is rebuilt (a) with the
     catalogue's best guess in place of the Annals date; (b) 200 times with
     each play's year drawn evenly between its limits (the catalogue's
     limits where given, else the Annals limits, else the year itself;
     seeds 0 to 199). Measures: the share of parts with the same nearest
     earlier part as on the site, and the share of the site's links whose
     earlier part is no longer earlier.
  7. The register's figure. The share of parts, of clustered parts and of
     plays with a date of first performance, and with any year; what the
     plays without a year are, as far as the table shows.
  8. A check of the count by reading. 50 entries drawn at random from the
     2,560 (seed 2026). For each, the page text is read and the status, the
     year and the kind of production are compared with the count. The page
     gives the number of errors of each kind.

Not tested: what the measure cannot see. One vector for a part holds its
words. Gesture, voice, music and casting are outside it (proposition 25 of
the survey; case study RQ25 lists it among the propositions the corpus
cannot test). The page states this as a condition and tests nothing.

Rating rule (fixed in advance)
  strong     not available. No experiment on surviving plays can show what
             the lost plays contained; the step from further loss to the
             loss already suffered is an argument with a stated assumption.
  promising  if the check of test 8 finds at most 2 of 50 entries with a
             wrong status, and the two spaces give the same reading in test
             4 under S2 (the share in the first 3 and the rank correlation
             of followers each differ by less than 10 points).
  weak       otherwise.

Usage:  python code/case_studies/rq33_survival_and_lost_plays.py
"""
from __future__ import annotations

SLUG = "rq33-survival-and-lost-plays"
COUNTS_SHA256 = "2cc245c979fe72e40f8a8067d6a4f14fbf2a0ed6cbdebc021683ab46bcbf1e2c"


def main():
    raise SystemExit("rules written; the tests are added in the next commit")


if __name__ == "__main__":
    main()
