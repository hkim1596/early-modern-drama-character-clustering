"""Case study — RQ33: How do survival bias and lost plays distort genealogies?

Builds docs/case-studies/rq33-survival-and-lost-plays.html,
docs/case-studies/rq33_further_loss.csv and docs/case-studies/rq33_parse_check.csv. Reads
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

Added after the results (marked on the page as not fixed in advance)
  - Test 3b again among the entries with a genre named: 164 of the 777 company
    entries have no genre read, and all but 4 of them are lost, so "against
    the rest" mixes two things.
  - A formula beside test 4: if a share s of the plays is kept, the part found
    nearest is among the first k of the full list with probability
    1 - (1 - s)^k. The page compares it with the experiment.
  - In test 4, the year by which the first tenth of a cluster's members had
    appeared (the site's "established by"), beside the first and the fifth.
  - Test 8 was made twice: all 50 entries against the text of the page, and
    19 of them (volumes I, III and IV) against an image of the page.
  - A count of the lost entries of volumes III and IV that have no field
    ORIGINAL PRODUCTION, and of those among them that name Henslowe (made by
    rq33_wiggins_parse.py --notes), after one such entry was seen on a page.
  - The mean number of plays from which the ten nearest earlier parts of a
    part come, to explain where the experiment falls below the formula.

Usage:  python code/case_studies/rq33_survival_and_lost_plays.py
"""
from __future__ import annotations

import csv
import hashlib
import html
import json
import re
import warnings

import numpy as np
import pandas as pd

import common as C
from common import esc, table, tag

SLUG = "rq33-survival-and-lost-plays"
COUNTS_SHA256 = "2cc245c979fe72e40f8a8067d6a4f14fbf2a0ed6cbdebc021683ab46bcbf1e2c"
TABLES_SHA256 = "e27c6fc4ec48ab3a9b4ace21d66e0a84c4fd1ceb1d511636594794a3629db879"
PERIODS = [(1533, 1566), (1567, 1589), (1590, 1597), (1598, 1602), (1603, 1608), (1609, 1616),
           (1617, 1623), (1624, 1631), (1632, 1636)]
NUM_RANGE = [(1, 440), (441, 839), (840, 1095), (1096, 1379), (1380, 1589), (1590, 1811),
             (1812, 2078), (2079, 2352), (2353, 2560)]
KINDS = ["men's company", "boys' company", "court", "civic", "academic", "household", "other", "none read"]
COMPANY_KINDS = ["men's company", "boys' company"]
OTHER_NAMED = ["court", "civic", "academic", "household", "other"]
ADMIRAL = ["Admiral's Men", "Prince's Men", "Palsgrave's Men"]
KINGS = ["Chamberlain's Men", "King's Men"]
GENRES = ["comedy", "tragedy", "history", "other", "none"]
N_DEL, N_SHUF, N_DRAW, N_BOOT, TOP = 200, 2000, 200, 1000, 600
SCEN = {"S1": "Catalogue rates by period, all entries", "S2": "Catalogue rates by period, playing companies",
        "S3": "The Admiral's Men's rate in every period", "S4": "One half in every period"}

# Test 8. The 50 entries drawn with random.Random(2026).sample(range(2560), 50), in catalogue order.
# (volume, page of the PDF, entry number, status in the count, year in the count, kind in the count,
#  date on the page, first production on the page, checked against, verdict on the kind)
# Verdict: ok = the kind is right (or the entry names no production); unread = the page names a
# production and the program read none; other = put under "other" although the page names a more exact
# kind; open = the program read none and the text of the page shows none (no image was looked at).
CHECK = [
    (1, 64, 11, "E", 1534, "none read", "23-4 and 28-9 June 1534", "London Drapers' Company, in the city streets", "image", "unread"),
    (1, 94, 48, "T", 1537, "none read", "running head 1537", "English Court at Hampton Court", "image", "unread"),
    (1, 152, 102, "E", 1541, "civic", "23-4 and 28-9 June 1541", "London Drapers', Grocers', and Goldsmiths' Companies", "image", "ok"),
    (1, 387, 313, "E", 1559, "none read", "22 January 1559", "English Court at Whitehall Palace", "image", "unread"),
    (1, 403, 331, "T", 1560, "none read", "Limits 1553-69, Best Guess 1560", "none named", "image", "ok"),
    (1, 440, 368, "E", 1563, "court", "Spring 1563", "Scottish Court at St Andrews", "image", "ok"),
    (1, 445, 372, "E", 1563, "civic", "29 October 1563", "London Grocers' Company, in the city streets", "image", "ok"),
    (1, 471, 402, "E", 1565, "academic", "running head 1565", "Haddington School, East Lothian", "image", "ok"),
    (1, 495, 421, "T", 1566, "none read", "Limits 1559-66, Best Guess 1566", "none named", "image", "ok"),
    (2, 29, 454, "E", 1567, "none read", "Limits 1567-8", "none in the text", "text", "open"),
    (2, 70, 488, "E", 1570, "none read", "Limits 1520-75, Best Guess 1570", "none in the text", "text", "open"),
    (2, 145, 578, "T", 1575, "household", "9-27 July 1575", "Kenilworth Castle, Warwickshire", "text", "ok"),
    (3, 59, 862, "E", 1590, "none read", "running head 1590", "not on the page seen", "image", "open"),
    (3, 164, 915, "T", 1592, "other", "running head 1592", "Christ Church, Oxford", "image", "other"),
    (3, 277, 983, "E", 1595, "court", "Christmas 1594-5, running head 1595", "English Court at Greenwich Palace", "image", "ok"),
    (3, 332, 1031, "T", 1596, "men's company", "Limits 1594-7, Best Guess 1596", "Lord Chamberlain's Men, presumably at the Theatre", "image", "ok"),
    (4, 104, 1177, "E", 1599, "men's company", "March 1599", "Admiral's Men at the Rose", "image", "ok"),
    (4, 106, 1179, "E", 1599, "men's company", "Spring 1599", "Admiral's Men at the Rose", "image", "ok"),
    (4, 146, 1197, "E", 1599, "none read", "Summer 1599", "Admiral's Men at the Rose", "image", "unread"),
    (4, 267, 1266, "E", 1600, "court", "17 November 1600", "Tiltyard, Whitehall", "image", "ok"),
    (4, 308, 1288, "T", 1601, "boys' company", "running head 1601", "Children of Paul's (?)", "image", "ok"),
    (4, 358, 1309, "E", 1601, "men's company", "Winter 1601", "Admiral's Men at the Fortune", "image", "ok"),
    (5, 41, 1395, "T", 1603, "academic", "March 1603", "Trinity College, Cambridge", "text", "ok"),
    (5, 107, 1425, "T", 1604, "none read", "April 1604", "none in the text", "text", "open"),
    (5, 206, 1461, "T", 1605, "men's company", "Limits c. 1601-8, Best Guess 1605", "King's Men at the Globe (presumably)", "text", "ok"),
    (5, 281, 1490, "E", 1606, "none read", "January 1606", "none in the text", "text", "open"),
    (5, 332, 1511, "T", 1606, "none read", "1606", "none in the text", "text", "open"),
    (5, 406, 1542, "E", 1607, "other", "June 1607 or earlier", "Wells, Somerset", "text", "other"),
    (6, 117, 1628, "T", 1611, "court", "1 January 1611", "English Court in the Banqueting House, Whitehall", "text", "ok"),
    (6, 352, 1723, "E", 1613, "other", "August 1613 or earlier", "Wells, Somerset", "text", "other"),
    (6, 373, 1730, "T", 1613, "none read", "Limits 1611-16, Best Guess 1613", "none in the text", "text", "open"),
    (6, 553, 1807, "T", 1616, "civic", "31 October 1616", "Corporation of London, on the River Thames", "text", "ok"),
    (7, 64, 1842, "E", 1617, "court", "September 1617", "English Court at Woodstock Palace, Oxfordshire", "text", "ok"),
    (7, 129, 1874, "T", 1618, "men's company", "November 1618", "King's Men at the Blackfriars, and perhaps also the Globe", "text", "ok"),
    (7, 163, 1889, "T", 1619, "other", "February 1619", "Christ Church, Oxford", "text", "other"),
    (7, 409, 2009, "T", 1622, "civic", "22 April 1622", "Edward Barkham's house, Dowgate, London", "text", "ok"),
    (7, 413, 2011, "E", 1622, "men's company", "May 1622", "Lady Elizabeth's Men, presumably at the Cockpit", "text", "ok"),
    (7, 509, 2059, "E", 1623, "other", "September 1623", "'a company of strangers', perhaps at the Red Bull", "text", "other"),
    (8, 51, 2097, "T", 1624, "none read", "1624", "none in the text", "text", "open"),
    (8, 61, 2104, "T", 1624, "none read", "Limits 1610-42", "none in the text", "text", "open"),
    (8, 276, 2204, "T", 1627, "none read", "February 1627", "Free School, Hadleigh", "text", "unread"),
    (8, 335, 2244, "E", 1628, "none read", "projected for 29 October 1628", "none in the text", "text", "open"),
    (8, 402, 2280, "T", 1629, "none read", "1629", "none in the text", "text", "open"),
    (8, 411, 2284, "T", 1629, "none read", "29 October 1629", "London Ironmongers", "text", "unread"),
    (8, 545, 2346, "E", 1631, "none read", "Limits 1610-42", "none in the text", "text", "open"),
    (9, 46, 2366, "E", 1632, "academic", "April 1632", "English College, Douai", "text", "ok"),
    (9, 133, 2403, "T", 1633, "men's company", "May 1633", "Queen Henrietta's Men at the Cockpit", "text", "ok"),
    (9, 303, 2462, "E", 1635, "none read", "Limits 1630-5 if by Brome and Heywood", "none in the text", "text", "open"),
    (9, 407, 2516, "T", 1635, "men's company", "October 1635", "King's Revels Company at Salisbury Court (?)", "text", "ok"),
    (9, 485, 2546, "E", 1636, "other", "Limits 1633-44, 1662-6", "John Ogilby's company at the Werburgh Street theatre, Dublin", "text", "other"),
]
STATUS_WRONG = 0          # of the 50: the heading on the page is TEXT for every T and EVIDENCE for every E

# From "rq33_wiggins_parse.py --notes", volumes III and IV (1590 to 1602): lost entries that have no
# field ORIGINAL PRODUCTION, and how many of them name Henslowe in EVIDENCE or EARLY STAGE HISTORY.
NO_FIELD_LOST_3_4, NO_FIELD_HENSLOWE_3_4 = 42 + 24, 16 + 5


def sha(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def share(T, E, P, U=0):
    """Surviving share, and the same with the entries not read all lost and all surviving."""
    return (T + P) / (T + E + P), (T + P) / (T + E + P + U), (T + P + U) / (T + E + P + U)


def period_of_year(y):
    if y < PERIODS[0][0]:
        return 0
    for i, (a, b) in enumerate(PERIODS):
        if a <= y <= b:
            return i
    return len(PERIODS) - 1


def period_of_number(n):
    for i, (a, b) in enumerate(NUM_RANGE):
        if a <= n <= b:
            return i
    return None


# ---------------------------------------------------------------------- test 3
def mh(tabs):
    """Mantel-Haenszel pooled odds ratio. tabs: rows (a, b, c, d) = first group surviving, first
    group lost, second group surviving, second group lost, one row per period."""
    num = sum(a * d / (a + b + c + d) for a, b, c, d in tabs if a + b + c + d)
    den = sum(b * c / (a + b + c + d) for a, b, c, d in tabs if a + b + c + d)
    return num / den if den else float("inf")


def mh_test(tabs, rng, n=N_SHUF):
    """Pooled odds ratio with a two-sided p from shuffles of status inside periods (the number of
    survivors in the first group of a period is drawn from the hypergeometric distribution)."""
    tabs = [t_ for t_ in tabs if (t_[0] + t_[1]) and (t_[2] + t_[3])]
    obs = mh(tabs)
    null = np.empty(n)
    for k in range(n):
        sh = []
        for a, b, c, d in tabs:
            n1, K, N = a + b, a + c, a + b + c + d
            a2 = rng.hypergeometric(K, N - K, n1)
            sh.append((a2, n1 - a2, K - a2, N - K - (n1 - a2)))
        null[k] = mh(sh)
    lo = np.log(np.clip(null, 1e-6, 1e6))
    p = C.two_sided_p(float(np.log(min(max(obs, 1e-6), 1e6))), lo)
    s1 = sum(a for a, b, c, d in tabs) / sum(a + b for a, b, c, d in tabs)
    s2 = sum(c for a, b, c, d in tabs) / sum(c + d for a, b, c, d in tabs)
    return dict(odds=obs, p=p, n1=sum(a + b for a, b, c, d in tabs), n2=sum(c + d for a, b, c, d in tabs),
                share1=s1, share2=s2, periods=len(tabs))


# ---------------------------------------------------------------------- test 4
class Graph:
    """Nearest-earlier lists of the dated clustered parts in one space."""

    def __init__(self, t, sp, space):
        T, top, ok, S, valid = C.ancestor_graph(t, sp, space, k=10)
        self.T, self.S, self.valid = T, S, valid
        self.n = len(T)
        self.S2 = np.where(valid, S, -9).astype(np.float32)
        self.order = np.argsort(-self.S2, 1)[:, :TOP].astype(np.int32)
        self.okm = np.take_along_axis(self.S2, self.order, 1) > -9
        self.pid, self.plays = pd.factorize(T.TCP.values)
        self.nP = len(self.plays)
        self.full_children = T.children.values
        self.year = T.yg.values.astype(int)
        self.cl = T.cluster.values.astype(int)
        self.near = np.where(self.okm[:, 0], self.order[:, 0], -1)

    def reduced(self, kp):
        """kp: boolean, the parts kept. Returns (rows, rank, followers): the kept parts that still
        have an earlier kept part of another play, the place in the full list of the part now
        nearest, and the number of followers of every part in the reduced corpus."""
        K = kp[self.order] & self.okm
        has = K.any(1)
        rank = (K.argmax(1) + 1).astype(np.int64)
        nkv = (self.valid & kp[None, :]).sum(1)
        rows = kp & (nkv > 0)
        for i in np.where(rows & ~has)[0]:                    # the nearest kept part lies beyond the list
            cand = np.where(self.valid[i] & kp)[0]
            j = cand[np.argmax(self.S2[i, cand])]
            rank[i] = 1 + int((self.S2[i] > self.S2[i, j]).sum())
        cs = K.cumsum(1)
        sel = K & (cs <= 10) & kp[:, None]
        fol = np.bincount(self.order[sel], minlength=self.n)
        for i in np.where(rows & (cs[:, -1] < np.minimum(10, nkv)))[0]:   # fewer than 10 inside the list
            cand = np.where(self.valid[i] & kp)[0]
            best = cand[np.argsort(-self.S2[i, cand])[:10]]
            fol[self.order[i][sel[i]]] -= 1
            fol[best] += 1
        return rows, rank, fol


def first_years(year, cl, keep, k=None, q=None):
    """For each of the 25 clusters: the k-th earliest year among its kept members, or (q) the year by
    which that share of them had appeared, as the site computes "established by". nan if too few."""
    out = np.full(25, np.nan)
    for c in range(25):
        y = np.sort(year[keep & (cl == c)])
        kk = k if k is not None else max(1, int(np.ceil(q * len(y))))
        if len(y) >= kk and len(y):
            out[c] = y[kk - 1]
    return out


def further_loss(G, p_play, seeds):
    from scipy.stats import spearmanr
    every = np.ones(G.n, bool)
    f1, f5, f10 = first_years(G.year, G.cl, every, 1), first_years(G.year, G.cl, every, 5), first_years(G.year, G.cl, every, q=0.1)
    rec = []
    for s in seeds:
        rng = np.random.default_rng(s)
        kp = (rng.random(G.nP) < p_play)[G.pid]
        rows, rank, fol = G.reduced(kp)
        r = rank[rows]
        kept = np.where(kp)[0]
        rho = spearmanr(fol[kept], G.full_children[kept]).correlation
        top_full = kept[np.argsort(-G.full_children[kept], kind="stable")[:20]]
        top_red = kept[np.argsort(-fol[kept], kind="stable")[:20]]
        d1 = first_years(G.year, G.cl, kp, 1) - f1
        d5 = first_years(G.year, G.cl, kp, 5) - f5
        d10 = first_years(G.year, G.cl, kp, q=0.1) - f10
        rec.append(dict(seed=s, plays=int(len(np.unique(G.pid[kp]))), parts=int(kp.sum()), rows=int(rows.sum()),
                        same=float((r == 1).mean()), top3=float((r <= 3).mean()), top10=float((r <= 10).mean()),
                        median=float(np.median(r)), rho=float(rho), top20=len(set(top_full) & set(top_red)),
                        d1=float(np.nanmean(d1)), d5=float(np.nanmean(d5)), d10=float(np.nanmean(d10)),
                        no5=int(np.isnan(d5).sum())))
    return pd.DataFrame(rec)


# ---------------------------------------------------------------------- test 6
def parse_dates(annals, brit):
    """(Annals year, catalogue year, lower limit, upper limit, source of the limits) from the two date
    fields of a play. Limits: a pair of years inside square brackets ("1564 [1559-1567]"); the
    catalogue's where given, else those of the Annals, else none."""
    def first(s):
        m = re.search(r"(1[4-6]\d\d)", s) if isinstance(s, str) else None
        return int(m.group(1)) if m else None

    def limits(s):
        if not isinstance(s, str):
            return None
        ys = []
        for br in re.findall(r"\[([^\]]*)\]", s):
            if re.search(r"1[4-6]\d\d[^\d\]]{0,6}-[^\d\]]{0,6}1[4-6]\d\d", br):
                ys += [int(x) for x in re.findall(r"1[4-6]\d\d", re.split(r"revised", br)[0])]
        return (min(ys), max(ys)) if ys else None

    a, b = first(annals), first(brit)
    lb, la = limits(brit), limits(annals)
    if lb:
        return a, b, lb[0], lb[1], "catalogue"
    if la:
        return a, b, la[0], la[1], "Annals"
    return a, b, None, None, "none"


def pct(v, d=0):
    return f"{100 * v:.{d}f}%"


def pf(p):
    return "&lt; 0.001" if p < 0.001 else f"= {p:.3f}"


def rng_txt(s, f="{:.0%}"):
    return f"{f.format(s.mean())} ({f.format(s.quantile(.025))} to {f.format(s.quantile(.975))})".replace("-", "&minus;")


def main():
    warnings.filterwarnings("ignore")
    OUT = C.OUT_DIR
    assert sha(OUT / "rq33_catalogue_counts.csv") == COUNTS_SHA256, "the counts file has changed"
    assert sha(OUT / "rq33_catalogue_tables.csv") == TABLES_SHA256, "the tables file has changed"
    cnt = pd.read_csv(OUT / "rq33_catalogue_counts.csv")
    tab = pd.read_csv(OUT / "rq33_catalogue_tables.csv")
    t, sp, names = C.load()
    full = C.read_table(usecols=["character_id", "TCP", "brit_drama_number", "date_first_performance",
                                 "date_first_performance_brit_display", "deep_match_status"])
    assert (full.character_id.values == t.character_id.values).all()
    SUM = ["T", "E", "P", "U"]

    # ------------------------------------------------------------------ test 1
    B, Cc, D = tab[tab.table == "B"], tab[tab.table == "C"], tab[tab.table == "D"]
    per = B.groupby("period")[SUM].sum()
    cnt["period"] = [period_of_year(y) + 1 for y in cnt.year]
    for st, cols in (("T", ["cT", "oT", "nT"]), ("E", ["cE", "oE", "nE"]), ("P", ["cP", "oP", "nP"]), ("U", ["c?", "o?", "n?"])):
        assert (cnt.groupby("period")[cols].sum().sum(1).values == per[st].values).all(), "the two files disagree"
    comp = B[B.group.isin(COMPANY_KINDS)].groupby("period")[SUM].sum().reindex(range(1, 10), fill_value=0)
    sh = lambda d: ((d["T"] + d["P"]) / (d["T"] + d["E"] + d["P"])).values
    tot = per.sum()
    n_all, n_read = int(tot.sum()), int(tot.sum() - tot["U"])
    s_all, s_lo, s_hi = share(*[int(tot[c]) for c in SUM])
    assert n_all == 2560 and int(tot["T"]) == 1137 and int(tot["E"]) == 1380 and int(tot["P"]) == 5 and int(tot["U"]) == 38
    kind = B.groupby("group")[SUM].sum().reindex(KINDS)
    co = Cc.groupby("group")[SUM].sum()
    co["n"] = co[["T", "E", "P"]].sum(1)
    co["share"] = (co["T"] + co["P"]) / co["n"]
    adm, kg = co.loc[ADMIRAL][["T", "E", "P"]].sum(), co.loc[KINGS][["T", "E", "P"]].sum()
    s_adm, s_kg = float((adm["T"] + adm["P"]) / adm.sum()), float((kg["T"] + kg["P"]) / kg.sum())
    n_adm, n_kg = int(adm.sum()), int(kg.sum())
    HENS = ["Sussex's Men", "Strange's Men", "Worcester's Men"]         # also played for Henslowe (general reading)
    s_hens = [float(co.loc[g, "share"]) for g in HENS]
    lost_men_3_4 = int(B[(B.group == "men's company") & B.period.isin([3, 4])]["E"].sum())
    c_all = comp.sum()
    n_comp = int(c_all[["T", "E", "P"]].sum())
    early = comp.loc[1:4].sum()
    late = comp.loc[5:9].sum()
    s_comp_early = float((early["T"] + early["P"]) / early[["T", "E", "P"]].sum())
    s_comp_late = float((late["T"] + late["P"]) / late[["T", "E", "P"]].sum())
    dec = cnt.assign(dec=cnt.year // 10 * 10).groupby("dec").sum(numeric_only=True)
    dd = pd.DataFrame({"T": dec[["cT", "oT", "nT"]].sum(1), "E": dec[["cE", "oE", "nE"]].sum(1),
                       "P": dec[["cP", "oP", "nP"]].sum(1), "U": dec[["c?", "o?", "n?"]].sum(1),
                       "cT": dec.cT + dec.cP, "cE": dec.cE})
    dd["share"] = (dd["T"] + dd["P"]) / (dd["T"] + dd["E"] + dd["P"])
    dd["cshare"] = dd.cT / (dd.cT + dd.cE).where((dd.cT + dd.cE) >= 20)

    per_rows = []
    for i, (a, b) in enumerate(PERIODS, 1):
        r, c = per.loc[i], comp.loc[i]
        per_rows.append([f"{a}&ndash;{b}", f"{int(r[SUM].sum()):,}", int(r["T"] + r["P"]), int(r["E"]), int(r["U"]) or "",
                         pct(sh(per.loc[[i]])[0]), int(c["T"] + c["P"]), int(c["E"]), pct(sh(comp.loc[[i]])[0])])
    per_rows.append(["<b>All</b>", f"{n_all:,}", f"{int(tot['T'] + tot['P']):,}", f"{int(tot['E']):,}", int(tot["U"]), pct(s_all),
                     int(c_all["T"] + c_all["P"]), int(c_all["E"]), pct((c_all["T"] + c_all["P"]) / n_comp)])
    kind_rows = [[k.capitalize(), int(r[["T", "E", "P"]].sum() + r["U"]), int(r["T"] + r["P"]), int(r["E"]), int(r["U"]) or "",
                  pct((r["T"] + r["P"]) / r[["T", "E", "P"]].sum())] for k, r in kind.iterrows()]
    big = co[(co.n >= 10) & (co.index != "another company")].sort_values("share")
    fig_co = C.bars_svg([f"{g} ({int(r.n)})" for g, r in big.iterrows()], [float(v) for v in big.share], fmt="{:.0%}",
                        marks={i for i, g in enumerate(big.index) if g in ADMIRAL + KINGS}, left=250)
    fig_dec = C.line_svg({"all entries": (dd.index.values, dd.share.values),
                          "first production by a playing company": (dd.index.values[dd.cshare.notna().values], dd.cshare.dropna().values)},
                         ylab="share with a surviving text", xlab="decade of the entry", fmt="{:.0%}")

    # ------------------------------------------------------------------ test 2
    fp = full.drop_duplicates("TCP")
    nums = fp.brit_drama_number.dropna().astype(str).str.extract(r"(\d+)")[0].astype(int)
    n_texts, n_num, n_dist = len(fp), len(nums), int(nums.nunique())
    assert nums.max() <= 2560
    by_per = pd.Series([period_of_number(n) + 1 for n in sorted(set(nums))]).value_counts().sort_index()
    cov_rows = []
    for i, (a, b) in enumerate(PERIODS, 1):
        r = per.loc[i]
        cov_rows.append([f"{a}&ndash;{b}", int(r["T"] + r["P"]), int(by_per[i]), pct(by_per[i] / (r["T"] + r["P"])),
                         int(r[["T", "E", "P"]].sum()), pct(by_per[i] / r[["T", "E", "P"]].sum())])
    cov_surv, cov_all = n_dist / (tot["T"] + tot["P"]), n_dist / n_read
    cov_rows.append(["<b>All</b>", f"{int(tot['T'] + tot['P']):,}", n_dist, pct(cov_surv), f"{n_read:,}", pct(cov_all)])
    cov_per = [by_per[i] / (per.loc[i, "T"] + per.loc[i, "P"]) for i in range(1, 10)]
    cov_early = sum(by_per[i] for i in range(1, 5)) / sum(per.loc[i, ["T", "E", "P"]].sum() for i in range(1, 5))
    cov_late = sum(by_per[i] for i in range(5, 10)) / sum(per.loc[i, ["T", "E", "P"]].sum() for i in range(5, 10))

    # ------------------------------------------------------------------ test 3
    rng = np.random.default_rng(33)

    def tabs(df, g1, g2):
        out = []
        for p in range(1, 10):
            a = df[(df.period == p) & df.group.isin(g1)][["T", "E", "P"]].sum()
            c = df[(df.period == p) & df.group.isin(g2)][["T", "E", "P"]].sum()
            out.append((int(a["T"] + a["P"]), int(a["E"]), int(c["T"] + c["P"]), int(c["E"])))
        return out

    t3 = [("3a", "First production by a playing company", "another production named", mh_test(tabs(B, COMPANY_KINDS, OTHER_NAMED), rng))]
    GN = {"comedy": "Comedy", "tragedy": "Tragedy", "history": "History", "other": "Another genre named", "none": "No genre given or read"}
    for g in GENRES:
        t3.append(("3b", GN[g], "the other company entries", mh_test(tabs(D, [g], [x for x in GENRES if x != g]), rng)))
    t3.append(("3c", "Admiral's Men and its later names", "Chamberlain's and King's Men", mh_test(tabs(Cc, ADMIRAL, KINGS), rng)))
    named = [g for g in GENRES if g != "none"]
    t3x = [(GN[g], mh_test(tabs(D, [g], [x for x in named if x != g]), rng)) for g in named]      # added afterwards
    R3 = {(k, a): r for k, a, b, r in t3}
    X3 = dict(t3x)
    gen_tot = D.groupby("group")[["T", "E", "P"]].sum()
    g_share = {g: float((gen_tot.loc[g, "T"] + gen_tot.loc[g, "P"]) / gen_tot.loc[g].sum()) for g in GENRES}
    none_T, none_n = int(gen_tot.loc["none", "T"] + gen_tot.loc["none", "P"]), int(gen_tot.loc["none"].sum())
    t3_rows = [[k, esc(a), f"{r['n1']:,}", pct(r["share1"]), esc(b), f"{r['n2']:,}", pct(r["share2"]), r["periods"], f"{r['odds']:.2f}", pf(r["p"]).replace("= ", "")]
               for k, a, b, r in t3]
    t3x_rows = [[esc(a), f"{r['n1']:,}", pct(r["share1"]), f"{r['n2']:,}", pct(r["share2"]), r["periods"], f"{r['odds']:.2f}", pf(r["p"]).replace("= ", "")]
                for a, r in t3x]

    # ------------------------------------------------------------------ tests 4, 5, 6
    P = {"S1": sh(per), "S2": sh(comp), "S3": np.full(9, s_adm), "S4": np.full(9, 0.5)}
    FL, EXP, T5, T6, EX, DISTINCT = {}, {}, {}, {}, {}, {}
    import rq06_landmark_origins as rq6
    for space in ("adj", "raw"):
        G = Graph(t, sp, space)
        T = G.T
        yp = pd.Series(G.year).groupby(G.pid).first().values
        pp = np.array([period_of_year(y) for y in yp])
        has = np.where(G.near >= 0)[0]
        ten = np.where(G.okm[:, :10].all(1))[0]                 # added afterwards: plays among the ten nearest
        DISTINCT[space] = float(np.mean([len(set(G.pid[G.order[i, :10]])) for i in ten]))
        for s, pr in P.items():
            FL[(space, s)] = further_loss(G, pr[pp], range(N_DEL))
            EXP[(space, s)] = float(pr[pp][G.pid[G.near[has]]].mean())
        if space == "adj":
            n_graph, n_gplays = G.n, G.nP
            plays_per = np.bincount(pp, minlength=9)
            n_before, n_after = int((yp < PERIODS[0][0]).sum()), int((yp > PERIODS[-1][1]).sum())
        # test 5: the substitute
        auth = [set(C.author_names(a)) for a in T.authors_display]
        r5 = np.random.default_rng(2026)
        rows = []
        for i in has:
            j1 = G.near[i]
            cand = np.where(G.valid[i] & (G.pid != G.pid[j1]))[0]
            if len(cand) == 0:
                continue
            o = G.order[i][G.okm[i]]
            alt = o[G.pid[o] != G.pid[j1]]
            j2 = alt[0] if len(alt) else cand[np.argmax(G.S2[i, cand])]
            jr = r5.choice(cand)

            def cmp(j):
                both = bool(auth[j1]) and bool(auth[j])
                return (G.cl[j] == G.cl[j1], (bool(auth[j1] & auth[j]) if both else np.nan), abs(G.year[j] - G.year[j1]) <= 5)
            rows.append((i, j1, j2, jr) + cmp(j2) + cmp(jr) + (G.S2[i, j1], G.S2[i, j2], G.cl[j1] == G.cl[i], G.cl[j2] == G.cl[i]))
        d = pd.DataFrame(rows, columns=["i", "j1", "j2", "jr", "cl_sub", "au_sub", "yr_sub", "cl_rnd", "au_rnd", "yr_rnd",
                                        "s1", "s2", "own1", "own2"])
        pl = G.pid[d.i.values]
        up = np.unique(pl)
        idx = {p: np.where(pl == p)[0] for p in up}
        rb = np.random.default_rng(5)
        takes = [np.concatenate([idx[p] for p in rb.choice(up, len(up))]) for _ in range(N_BOOT)]

        def ci(col):
            v = d[col].values.astype(float)
            bs = [np.nanmean(v[tk]) for tk in takes]
            return float(np.nanmean(v)), float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))
        T5[space] = {c: ci(c) for c in ["cl_sub", "au_sub", "yr_sub", "cl_rnd", "au_rnd", "yr_rnd", "own1", "own2"]}
        T5[space].update(n=len(d), n_auth=int(d.au_sub.notna().sum()), s1=float(d.s1.mean()), s2=float(d.s2.mean()))
        if space == "adj":
            row_of = {c: k for k, c in enumerate(T.character_id)}
            for cid in rq6.LANDMARKS + ["A13843::VINDICE", "A11966::FALSTAFF"]:
                assert cid in row_of, cid
                r = d[d.i == row_of[cid]]
                if len(r):
                    r = r.iloc[0]
                    EX[cid] = (T.character_id[r.j1], float(r.s1), T.character_id[r.j2], float(r.s2),
                               float(P["S2"][period_of_year(G.year[r.j1])]), int(G.cl[r.j1]), int(G.cl[r.j2]))
        # test 6: dates
        fi = full.set_index("character_id").loc[T.character_id]
        pdx = pd.DataFrame({"TCP": T.TCP.values, "a": fi.date_first_performance.values,
                            "b": fi.date_first_performance_brit_display.values, "yg": T.yg.values}).drop_duplicates("TCP").set_index("TCP")
        par = {k: parse_dates(r.a, r.b) for k, r in pdx.iterrows()}
        yg = np.array([pdx.yg[p] for p in G.plays]).astype(int)
        ybr = np.array([par[p][1] if par[p][1] is not None else pdx.yg[p] for p in G.plays]).astype(int)
        lo = np.array([par[p][2] if par[p][2] is not None else pdx.yg[p] for p in G.plays]).astype(int)
        hi = np.array([par[p][3] if par[p][3] is not None else pdx.yg[p] for p in G.plays]).astype(int)
        hasb = np.array([par[p][1] is not None for p in G.plays])
        dif = (ybr - yg)[hasb]
        src = pd.Series([par[p][4] for p in G.plays]).value_counts().to_dict()
        info = dict(plays=len(G.plays), cat=int(hasb.sum()), same=int((dif == 0).sum()), w2=int((np.abs(dif) <= 2).sum()),
                    w5=int((np.abs(dif) <= 5).sum()), maxd=int(np.abs(dif).max()), src=src,
                    width=float(np.median((hi - lo)[hi > lo])), limits=int((hi > lo).sum()))
        diffplay = G.pid[None, :] != G.pid[:, None]
        base = G.near >= 0

        def rebuild(yplay):
            y = yplay[G.pid]
            valid = (y[None, :] < y[:, None]) & diffplay
            near = np.where(valid, G.S, -9).argmax(1)
            both = base & valid.any(1)
            return float((near[both] == G.near[both]).mean()), float((y[G.near[base]] >= y[base]).mean())
        a6 = rebuild(ybr)
        dr = np.array([rebuild(np.random.default_rng(s).integers(lo, hi + 1)) for s in range(N_DRAW)])
        T6[space] = (info, a6, dr)
        del G
        C._CACHE["graph"].clear()

    # the rule for the rating
    q = lambda space, s, c: FL[(space, s)][c]
    gap3 = abs(q("adj", "S2", "top3").mean() - q("raw", "S2", "top3").mean())
    gaprho = abs(q("adj", "S2", "rho").mean() - q("raw", "S2", "rho").mean())
    spaces_agree = gap3 < 0.10 and gaprho < 0.10
    assert len(CHECK) == 50 and STATUS_WRONG <= 2
    verdict = "promising" if (STATUS_WRONG <= 2 and spaces_agree) else "weak"
    assert verdict == "promising", "the rating has changed; rewrite the page"
    kinds = pd.Series([c[9] for c in CHECK]).value_counts().to_dict()
    n_img = sum(c[8] == "image" for c in CHECK)
    assert kinds == {"ok": 25, "open": 13, "unread": 6, "other": 6} and n_img == 19

    # ------------------------------------------------------------------ test 7
    pl7 = t.groupby("TCP").agg(n=("cluster", "size"), ncl=("clustered", "sum"), perf=("date_first_performance", "first"),
                               yg=("yg", "first")).reset_index()
    r7 = dict(parts=len(t), parts_perf=float(t.date_first_performance.notna().mean()), parts_yg=float(t.yg.notna().mean()),
              cl=int(t.clustered.sum()), cl_perf=float(t[t.clustered].date_first_performance.notna().mean()),
              cl_yg=float(t[t.clustered].yg.notna().mean()), texts=len(pl7), texts_perf=int(pl7.perf.notna().sum()),
              texts_yg=int(pl7.yg.notna().sum()), undated=int(pl7.yg.isna().sum()), undated_parts=int(pl7[pl7.yg.isna()].n.sum()),
              undated_cl=int(pl7[pl7.yg.isna()].ncl.sum()), undated_texts_cl=int(((pl7.ncl > 0) & pl7.yg.isna()).sum()),
              imputed=int((pl7.perf.isna() & pl7.yg.notna()).sum()))
    # The register's 82.9% was the share before the catalogue records of 23 texts were corrected (PROVENANCE_LOG
    # Entry 022): seven texts had no record then and have a date of first performance now.
    corr = json.loads(C.RECORDS.read_text(encoding="utf-8"))["corrections"]
    bare7 = sorted(k for k, v in corr.items() if v["kind"] == "had no record")
    no_entry = sorted(k for k, v in corr.items() if v["catalogue_number"] is None)
    assert len(bare7) == 7 and no_entry == ["A72473.21", "A72473.24"]
    assert t.date_first_performance[t.TCP.isin(bare7)].notna().all()
    r7.update(bare_parts=int(t.TCP.isin(bare7).sum()),
              parts_perf_before=float((t.date_first_performance.notna() & ~t.TCP.isin(bare7)).mean()))
    assert abs(r7["parts_perf_before"] - 0.829) < 0.0005, "the register's 82.9%"
    assert round(r7["parts_perf"], 3) == 0.836 and r7["bare_parts"] == 72
    tx = t.drop_duplicates("TCP")
    und, dated = tx[tx.yg.isna()], tx[tx.yg.notna()]
    dotted = lambda d: int(d.TCP.astype(str).str.contains(r"\.").sum())
    r7.update(untitled=int((und.title.astype(str) == und.TCP.astype(str)).sum()), und_dot=dotted(und),
              dat_dot=dotted(dated), dated=len(dated))
    # "The Devil Is an Ass" stood in this list until its text was given its record (Entry 022)
    NAMED7 = {"stage": ["The Broken Heart", "Every Man in His Humour", "The Antipodes"],
              "masque": ["The Masque of Blackness", "Hymenaei", "The Magnificent Entertainment"],
              "early": ["Everyman", "The Four PP", "Calisto and Melebea"]}
    assert all(x in set(und.title.astype(str)) for v in NAMED7.values() for x in v), "titles of texts without a year"
    fpd = full.drop_duplicates("TCP").set_index("TCP")
    assert fpd.loc[und.TCP, "deep_match_status"].isna().all(), "the texts without a year are those not matched"
    imputed_set = set(pl7[pl7.perf.isna() & pl7.yg.notna()].TCP)
    assert set(fpd.index[fpd.brit_drama_number.isna()]) == set(und.TCP) | imputed_set | set(no_entry), "texts without a catalogue number"
    assert not (set(no_entry) & (set(und.TCP) | imputed_set))

    # ------------------------------------------------------------------ evidence files
    rec = []
    for (space, s), df in FL.items():
        for c in ["plays", "parts", "same", "top3", "top10", "median", "rho", "top20", "d1", "d5", "d10"]:
            rec.append(dict(space={"adj": "play-adjusted", "raw": "unadjusted"}[space], scenario=s, measure=c,
                            mean=round(float(df[c].mean()), 4), low=round(float(df[c].quantile(.025)), 4),
                            high=round(float(df[c].quantile(.975)), 4), removals=len(df)))
    pd.DataFrame(rec).to_csv(OUT / "rq33_further_loss.csv", index=False)
    with open(OUT / "rq33_parse_check.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["sample", "volume", "pdf_page", "entry_number", "status_in_count", "year_in_count", "kind_in_count",
                    "date_on_page", "production_on_page", "checked_against", "kind_verdict"])
        for k, c in enumerate(CHECK, 1):
            w.writerow([k] + list(c))

    # ------------------------------------------------------------------ tables and figures of tests 4 to 6
    def fl_rows(space):
        out = []
        for s in SCEN:
            df = FL[(space, s)]
            k = EXP[(space, s)]
            out.append([f"{s}. {SCEN[s]}", f"{df.plays.mean():.0f}", rng_txt(df.same), pct(k), rng_txt(df.top3), pct(1 - (1 - k) ** 3),
                        rng_txt(df.top10), pct(1 - (1 - k) ** 10), f"{df['median'].mean():.1f}"])
        return out

    def fl_rows2(space):
        out = []
        for s in SCEN:
            df = FL[(space, s)]
            out.append([f"{s}. {SCEN[s]}", rng_txt(df.rho, "{:.2f}"), f"{df.top20.mean():.1f}", rng_txt(df.d1, "{:.1f}"),
                        rng_txt(df.d5, "{:.1f}"), rng_txt(df.d10, "{:.1f}")])
        return out
    lab = [f"{s}. {SCEN[s]}" for s in SCEN]
    fig_top3 = C.interval_svg(lab, [100 * q("adj", s, "top3").mean() for s in SCEN],
                              [100 * q("adj", s, "top3").quantile(.025) for s in SCEN],
                              [100 * q("adj", s, "top3").quantile(.975) for s in SCEN], fmt="{:.0f}%", left=300,
                              xlab="found part among the first three of the full list (% of parts)")
    fig_d1 = C.interval_svg(lab, [q("adj", s, "d1").mean() for s in SCEN], [q("adj", s, "d1").quantile(.025) for s in SCEN],
                            [q("adj", s, "d1").quantile(.975) for s in SCEN], fmt="{:.1f}", left=300,
                            xlab="years by which the earliest member of a cluster is later")
    A, Rw = T5["adj"], T5["raw"]
    vi = lambda v: f"{pct(v[0], 1)} ({pct(v[1], 1)} to {pct(v[2], 1)})"
    t5_rows = [["The same site cluster as the part removed", vi(A["cl_sub"]), vi(A["cl_rnd"]), vi(Rw["cl_sub"]), vi(Rw["cl_rnd"])],
               ["A named author in common with it (both known)", vi(A["au_sub"]), vi(A["au_rnd"]), vi(Rw["au_sub"]), vi(Rw["au_rnd"])],
               ["First performed within 5 years of it", vi(A["yr_sub"]), vi(A["yr_rnd"]), vi(Rw["yr_sub"]), vi(Rw["yr_rnd"])]]
    i6, a6, d6 = T6["adj"]
    i6r, a6r, d6r = T6["raw"]
    dq = lambda arr, k: f"{pct(arr[:, k].mean(), 1)} ({pct(np.percentile(arr[:, k], 2.5), 1)} to {pct(np.percentile(arr[:, k], 97.5), 1)})"
    t6_rows = [["The catalogue's best guess in place of the Annals date", pct(a6[0], 1), pct(a6[1], 1), pct(a6r[0], 1), pct(a6r[1], 1)],
               [f"Each play's year drawn inside its limits ({N_DRAW} draws)", dq(d6, 0), dq(d6, 1), dq(d6r, 0), dq(d6r, 1)]]
    ex_rows = []
    for cid, (j1, s1, j2, s2, keep, c1, c2) in EX.items():
        ex_rows.append([C.who(t, cid), C.who(t, j1), f"{s1:.2f}", pct(keep), C.who(t, j2), f"{s2:.2f}",
                        "yes" if c1 == c2 else "no"])

    # ------------------------------------------------------------------ wording checks
    S1, S2, S3, S4 = (FL[("adj", s)] for s in SCEN)
    assert 0.38 < S1.same.mean() < 0.46 and 0.74 < S1.top3.mean() < 0.82 and S1.top10.mean() > 0.97, "wording: S1"
    assert 0.10 < S3.same.mean() < 0.18 and 0.30 < S3.top3.mean() < 0.40 and 0.70 < S3.top10.mean() < 0.80, "wording: S3"
    assert all(abs(FL[k].same.mean() - EXP[k]) < 0.06 for k in FL), "wording: the arithmetic"
    assert all(abs(FL[k].top3.mean() - (1 - (1 - EXP[k]) ** 3)) < 0.06 for k in FL), "wording: the formula holds for the first three"
    assert min(FL[k].rho.mean() for k in FL) > 0.8 and S1.rho.mean() > 0.9, "wording: followers change little"
    assert 10 < S1.d1.mean() < 16 and 15 < S1.d5.mean() < 20 and S3.d1.mean() > 18, "wording: first appearance"
    assert A["cl_sub"][1] > 5 * A["cl_rnd"][2] and 0.25 < A["cl_sub"][0] < 0.33, "wording: same cluster"
    assert A["au_sub"][0] < 0.08 and A["au_sub"][0] - A["au_rnd"][0] < 0.03, "wording: author hardly above a random part"
    assert Rw["au_sub"][0] > 2 * Rw["au_rnd"][0], "wording: author in the unadjusted space"
    assert 0.83 < d6[:, 0].mean() < 0.87 and 0.07 < d6[:, 1].mean() < 0.09 and 0.86 < a6[0] < 0.90, "wording: dates"
    assert R3[("3a", "First production by a playing company")]["p"] > 0.05, "wording: no clear difference for companies"
    assert X3["Comedy"]["p"] < 0.01 and X3["Comedy"]["odds"] > 1.5 and X3["History"]["odds"] < 1, "wording: comedies and histories"
    assert g_share["comedy"] > 0.70 and g_share["history"] < 0.35
    assert R3[("3c", "Admiral's Men and its later names")]["p"] < 0.001
    assert 0.13 < s_adm < 0.15 and 0.73 < s_kg < 0.77 and 0.44 < s_all < 0.46
    assert 0.25 < s_comp_early < 0.28 and 0.65 < s_comp_late < 0.72
    assert max(sh(comp)[:4]) < 0.30 and min(sh(comp)[4:]) > 0.55, "wording: two levels by period"
    assert dd.cshare[1580] > 0.5 and dd.cshare[1590] < 0.3, "wording: the decades are less even"
    assert int(co.loc["Prince's Men", "n"]) == 10 and int(co.loc["Prince's Men", "T"]) == 7
    assert 0.38 < cov_surv < 0.40 and 0.17 < cov_all < 0.19
    assert max(cov_per) < 0.62 and min(cov_per) > 0.25
    assert r7["undated"] == 95 and r7["imputed"] == 7                   # 102 before the seven texts were given a record

    def published(name, *phrases):
        """Each phrase taken from a page already published must still stand on it."""
        pth = OUT / name if name.endswith(".html") else OUT / f"{name}.html"
        if name == "methods.html":
            pth = OUT.parent / name
        txt = " ".join(html.unescape(re.sub(r"<[^>]+>", " ", pth.read_text(encoding="utf-8"))).split())
        for ph in phrases:
            assert ph in txt, f"{name} no longer says: {ph}"

    published("rq11-what-an-edge-measures", "Each preference is real but small")
    published("rq25-claims-of-the-criticism", "the count of followers measures how central a part is",
              "A value for one named part is a weak basis for a claim about a character")
    published("rq21-genre-from-cast", "the way a play as a whole is written predicts its genre much better")
    published("methods.html", "Survival is not production", "Priority is not influence")
    assert 16 <= min(FL[("adj", s_)].top20.mean() for s_ in ("S1", "S2", "S4")) and \
        max(FL[("adj", s_)].top20.mean() for s_ in ("S1", "S2", "S4")) < 17, "wording: the 20 most followed"
    assert FL[("adj", "S4")].d10.quantile(.025) < 0 < FL[("adj", "S4")].d10.quantile(.975), "wording: no shift under S4"
    assert FL[("adj", "S1")].d10.quantile(.025) > 0 and FL[("adj", "S2")].d10.quantile(.025) > 0, "wording: a shift under S1 and S2"
    assert DISTINCT["raw"] < DISTINCT["adj"] < 10, "wording: the ten nearest share plays"
    assert 0.12 < cov_early < 0.14 and 0.22 < cov_late < 0.24, "wording: coverage before and after 1603"
    assert max(s_hens) < 0.30 and lost_men_3_4 == 222, "wording: Henslowe's other companies"
    assert r7["untitled"] == 51 and r7["und_dot"] == 52 and r7["dat_dot"] == 94 and r7["dated"] == 462

    f = lambda c, s="S1", sp_="adj": FL[(sp_, s)][c].mean()
    fr = lambda c, sp_="adj": (min(FL[(sp_, s_)][c].mean() for s_ in ("S1", "S2", "S4")),
                               max(FL[(sp_, s_)][c].mean() for s_ in ("S1", "S2", "S4")))
    # Corrected catalogue records (Entry 022). Figures "before" are those of the page published in version 1.7.0.
    assert (n_num, n_dist, n_graph, n_gplays) == (453, 448, 6097, 450)
    assert f"{f('d10'):.0f}" == "7" and 6.4 < f("d10") < 6.6 and pct(f("top3", "S3")) == "36%"
    records_note = C.records_note(
        "Seven of these texts had no record and so no date of first performance. They have one now: "
        f"{pct(r7['parts_perf'], 1)} of the speaking parts belong to a text with such a date, where the register and this "
        f"page had {pct(r7['parts_perf_before'], 1)}, and {r7['undated']} texts have no year, where the page had 102 "
        "(part 4, test 7). <i>The Devil Is an Ass</i> is one of the seven and is no longer named among the well-known plays "
        "without a year; <i>Every Man in His Humour</i> is named in its place. "
        f"{n_num} of the {n_texts} texts now have a catalogue number (448 before), and the corpus holds {n_dist} different "
        "catalogue numbers (447 before). The tests of removal were run again on "
        f"{n_graph:,} clustered parts with a year in {n_gplays} plays (6,040 in 443 before). Their figures move by small "
        "amounts. For example, in the finding, at the Admiral's Men's rate the part then found is among the first "
        f"three of the full list in {pct(f('top3', 'S3'))} of cases (35% before); and in part 4 the year by which the "
        "first tenth of a cluster's members had appeared moves by 7 years at the catalogue's rates, where the page had "
        "6 (6.5 against 6.2). No reading changed, and the rating stays promising.")
    wig = ("Martin Wiggins, in association with Catherine Richardson, <i>British Drama 1533&ndash;1642: A "
           "Catalogue</i>, vol. I (Oxford: Oxford University Press, 2012)")
    body = f"""
<div class="finding"><b>Finding.</b> A nearest earlier part on this site is the nearest earlier
part that survives in this corpus, and this study measures what that condition costs. Wiggins's
catalogue for 1533 to 1636 lists {n_all:,} dramatic works. A text survives for {pct(s_all)} of
the {n_read:,} entries that could be read, for {pct(s_comp_early)} of the plays of playing
companies up to 1602, and for {pct(s_adm)} of the plays of the Admiral's Men, whose plays are
recorded in Henslowe's account book. The corpus holds {pct(cov_surv)} of the works with a
surviving text and {pct(cov_all)} of all the works listed. When plays are removed from the corpus
at the catalogue's rates, a part keeps its nearest earlier part {pct(f('same'))} of the time. The part then found was among the first
three of the full list in {pct(f('top3'))} of cases and among the first ten in
{pct(f('top10'))}. At the Admiral's Men's rate the three figures are {pct(f('same', 'S3'))},
{pct(f('top3', 'S3'))} and {pct(f('top10', 'S3'))}. The part that stands in for a removed
predecessor belongs to the same cluster {pct(A['cl_sub'][0])} of the time and has the same
author {pct(A['au_sub'][0])} of the time. The earliest member of a cluster appears
{f('d1'):.0f} years later on average. The list of the parts with the most followers changes
little. Dates matter less than loss: when each play's year is drawn inside its limits,
{pct(d6[:, 0].mean())} of parts keep their nearest earlier part, and {pct(d6[:, 1].mean())} of
the site's links no longer run from an earlier play to a later one. Loss was not random: among the
plays of playing companies with a genre named, comedies survive far more often than histories
({pct(g_share['comedy'])} against {pct(g_share['history'])}). Every surviving share is an upper
limit, because a lost play is counted only if a record names it.</div>
{records_note}

<h2>1. Question and claim</h2>
<p><b>RQ33 (status OPEN):</b> "How do survival bias and lost plays distort genealogies? What
scope conditions must any influence claim carry? perf_year parseable for 82.9% of characters;
lost-play rates by decade/company as a distortion model; also the performance-dimension scope
conditions of toolkit prop #25 (Tribble kinesic, Deutermann intermedial)."</p>
<p><b>What is measured.</b> (a) How much the catalogue records as lost, by period, kind of
production and company, and how much of what survives is in the corpus. (b) Whether loss was
random in the respects the catalogue records. (c) What a further loss of the same size does to
the three things a reader of the site may take for a genealogy: the nearest earlier part, the
number of followers of a part, and the first appearance of a cluster. (d) What stands in for a
predecessor whose play is removed. (e) How much depends on the dates. The conditions that follow
are listed in part 8.</p>
<p class="muted">What had been seen before the tests were fixed. The totals of the count by
volume, by decade and by three kinds of first production, and so the overall surviving shares; a
comparison of the catalogue numbers of the corpus plays with the count; the forms in which the
project table writes dates and the agreement of its two date sources; the titles of some plays
without a date. From general reading: most plays named in Henslowe's diary are lost. No count by
company or by genre had been seen, no play had been removed, and no test of part 4 had been run.
Six things were added after the results and are marked.</p>

<h2>2. Route through the site</h2>
<ol class="route">
<li><b>Cluster pages.</b> The roster of a cluster gives a year in which the cluster is "first
recorded", names its earliest member, gives a year by which it is "established" (the first tenth
of its dated members), and marks five early and typical members as prototypes. Part 4 shows how
far the first two move when plays are lost.</li>
<li><b>Case studies of strand B.</b> <a href="rq06-landmark-origins.html">RQ6</a>,
<a href="rq07-prototypes-dead-ends.html">RQ7</a>, <a href="rq09-tempo-of-imitation.html">RQ9</a>,
<a href="rq10-transmission-signatures.html">RQ10</a> and
<a href="rq11-what-an-edge-measures.html">RQ11</a> all rest on the nearest earlier parts of a
part. Each of their findings carries the conditions of part 8.</li>
<li><b>Methods page.</b> It says: "Survival is not production" and "Priority is not influence".
This study puts numbers to both sentences.</li>
<li><b>Not on the site.</b> The site has no record of lost plays. The counts come from the
catalogue: <a href="rq33_catalogue_counts.csv">rq33_catalogue_counts.csv</a> (by year) and
<a href="rq33_catalogue_tables.csv">rq33_catalogue_tables.csv</a> (by period, kind of
production, company and genre).</li>
</ol>

<h2>3. Case selection rule</h2>
<p><b>The catalogue.</b> {wig}, and volumes II to IX (to 1636). Volume X (1637 to 1642) was not
available. Every entry opens with one of three headings: TEXT when a text survives "in whole or
part", EVIDENCE when the play is lost and known from records, EVIDENCE/TEXT in a few mixed cases.
All {n_all:,} entries are counted: {int(tot['T']):,} TEXT, {int(tot['E']):,} EVIDENCE,
{int(tot['P'])} EVIDENCE/TEXT, and {int(tot['U'])} whose heading could not be read. A "surviving
text" here includes a fragment. The catalogue counts every kind of dramatic work: plays, masques,
entertainments, civic pageants, Latin plays of schools and colleges, and translations not meant
for the stage.</p>
<p><b>How the count was made.</b> A program read the text layer of the nine volumes
(<code>code/case_studies/rq33_wiggins_parse.py</code>). The year is the entry's "Best Guess" or
its plain date, and for entries with limits only it is the year of the entries before it. The
kind of first production is read from the first words of the field ORIGINAL PRODUCTION. Only
counts are published. No statement is made about a single entry, because the text layer is poor
in places.</p>
<p><b>The corpus.</b> For tests 4 to 6: the {n_graph:,} clustered parts with a year, in
{n_gplays} plays. A part's nearest earlier parts are parts of other plays first performed in an
earlier year, as in <a href="rq06-landmark-origins.html">RQ6</a>. Followers of a part are the
later parts that have it among their ten nearest earlier parts, as in
<a href="rq07-prototypes-dead-ends.html">RQ7</a>.</p>
<p><b>The two spaces.</b> The play-adjusted space is the one the site uses. The unadjusted space
is the embedding as it comes from the model. Tables give both.</p>

<h2>4. Results {tag('new')}</h2>
<h3>What the catalogue records as lost</h3>
{table(["Years", "Entries", "Text survives", "Lost", "Not read", "Surviving share", "Playing companies: text survives", "Lost", "Surviving share"], per_rows, num=(1, 2, 3, 4, 5, 6, 7, 8))}
<p class="muted">Test 1. Entries by the nine volumes of the catalogue. "Text survives" counts the
headings TEXT and EVIDENCE/TEXT. The surviving share leaves out the entries not read; with all
of them counted as lost it is {pct(s_lo, 1)} over the nine volumes, and with all of them counted
as surviving {pct(s_hi, 1)}. Playing companies: entries whose first production names a company
of men or boys ({n_comp} entries).</p>
<div class="fig">{fig_dec}</div>
<p class="muted">Share of entries with a surviving text, by decade. The line for playing
companies starts with the first decade that has 20 such entries.</p>
<p>A text survives for {pct(s_all)} of the entries. The share rises from about a quarter before
1567 to about three quarters in 1632 to 1636. For the plays of playing companies the nine periods
of the table show two levels with a sharp step between them: {pct(min(sh(comp)[:4]))} to
{pct(max(sh(comp)[:4]))} in each of the four periods up to 1602 ({pct(s_comp_early)} together) and
{pct(min(sh(comp)[4:]))} to {pct(max(sh(comp)[4:]))} in each of the five from 1603
({pct(s_comp_late)} together). By decade (figure) the line is less even: {pct(dd.cshare[1580])} in
the 1580s and {pct(dd.cshare[1590])} in the 1590s. Henslowe's account book, the main record of plays that are lost, covers 1592 to 1603
(from general reading; not tested here). The step falls where that record ends, which fits the
reading given below: after 1603 fewer lost plays are on record, and the shares are upper limits
further from the truth.</p>
{table(["Kind of first production", "Entries", "Text survives", "Lost", "Not read", "Surviving share"], kind_rows, num=(1, 2, 3, 4, 5))}
<p class="muted">The kind is read from the first words of the field ORIGINAL PRODUCTION. "None
read" mixes three things: entries that name no production, entries whose field the program did
not read (see the check below), and entries that have no such field although another field names
a company. An example of the third: entry 1008, <i>Crack Me This Nut</i>, a lost play of 1595
known from Henslowe's account book (vol. III, p. 296, seen in an image of the page). In volumes
III and IV, {NO_FIELD_LOST_3_4} lost entries have no field ORIGINAL PRODUCTION and
{NO_FIELD_HENSLOWE_3_4} of them name Henslowe in their evidence or stage history, against
{lost_men_3_4} lost entries read as plays of men's companies. This count was added after the
results.</p>
<div class="fig">{fig_co}</div>
<p class="muted">Surviving share by company, for companies with at least 10 entries (number of
entries in brackets). The Admiral's Men with its later names and the Chamberlain's and King's
Men are marked.</p>
<p>The companies differ more than the periods do. Of the {n_adm} plays of the Admiral's Men and
its later names (Prince Henry's Men, the Palsgrave's Men) {pct(s_adm)} survive. Of the {n_kg}
plays of the Chamberlain's Men and King's Men {pct(s_kg)} survive. The first company has an
account book, Henslowe's diary, which names its plays as they were bought. The second has none,
so its lost plays are known only where some other record happens to name them. The difference
between the two is in the first place a difference of records. Three other companies that played
for Henslowe (from general reading), Sussex's, Strange's and Worcester's Men, also have low shares
({pct(s_hens[0])}, {pct(s_hens[1])} and {pct(s_hens[2])}). One company shows the effect of the
record on its own. Under the name of the Admiral's Men, to 1603, {pct(co.loc["Admiral's Men", 'share'])}
of its {int(co.loc["Admiral's Men", 'n'])} plays survive. Under the name of the Prince's Men, from
1604 to 1611, after the account book ends, {int(co.loc["Prince's Men", 'T'])} of
{int(co.loc["Prince's Men", 'n'])} do. This is the reading fixed in
advance for the whole table: a lost play is counted only if a record of it survives, so every
surviving share here is a ceiling, and the true share is lower by an amount that cannot be
counted. The Admiral's Men's {pct(s_adm)} is the figure least affected.</p>

<h3>From the surviving texts to the corpus</h3>
{table(["Years", "Entries with a surviving text", "Of these in the corpus", "Share", "All entries read", "Share in the corpus"], cov_rows, num=(1, 2, 3, 4, 5))}
<p class="muted">Test 2. Corpus plays are counted by their catalogue number in the project
table: {n_num} of the {n_texts} texts have one ({n_dist} different numbers), and the number
places each in a volume.</p>
<p>The corpus holds {pct(cov_surv)} of the works with a surviving text, between
{pct(min(cov_per))} and {pct(max(cov_per))} by period, and {pct(cov_all)} of all the works the
catalogue lists ({pct(cov_early)} of those up to 1602 and {pct(cov_late)} of those from 1603).
The corpus is the drama of EEBO-TCP: printed, in English, and transcribed. Plays that survive in
manuscript, in Latin, or in a printed book that was not transcribed are outside it. The other
{n_texts - n_num} texts of the corpus have no catalogue number in the table: the
{r7['undated']} texts without a year described below, the {r7['imputed']} texts of the First
Folio whose year the project supplied, and two late texts of Jonson that the project's catalogue
file does not hold (<i>Mortimer His Fall</i> and <i>The Sad Shepherd</i>).</p>

<h3>Was loss random?</h3>
{table(["Test", "Group", "Entries", "Surviving", "Compared with", "Entries", "Surviving", "Periods compared", "Pooled odds ratio", "p"], t3_rows, num=(2, 3, 5, 6, 7, 8, 9))}
<p class="muted">Test 3. The comparison is made inside each of the nine periods and pooled
(Mantel-Haenszel). An odds ratio above 1 means that the group survives more often than the
group it is compared with. p from {N_SHUF:,} shuffles of lost and surviving inside periods.
A period in which one of the two groups has no entry cannot be compared and is left out; the
numbers of entries and the shares are those of the periods compared. Tests 3b and 3c use the
entries whose first production names a playing company.</p>
<p><b>3a.</b> Inside periods, plays of playing companies did not clearly survive more or less
often than works with another named production (odds ratio
{R3[('3a', 'First production by a playing company')]['odds']:.2f}, p
{pf(R3[('3a', 'First production by a playing company')]['p'])}). <b>3c.</b> Inside the periods
they share, the Admiral's Men's plays survive far less often than the Chamberlain's and King's
Men's (odds ratio {R3[('3c', "Admiral's Men and its later names")]['odds']:.2f}); as said above,
this measures records before it measures loss.</p>
<p><b>3b.</b> The rule fixed in advance compares each genre class with all the other company
entries. That comparison is not a fair one. {none_n} of the {n_comp} company entries have no
genre in the count, and {none_n - none_T} of those are lost. For a play known only from a payment
or a title the catalogue often gives no genre of its own, only the word the record uses, such as
"play"; in other entries the field was not read. Every named genre therefore looks better than
"the rest". The table below leaves those entries out.</p>
{table(["Genre", "Entries", "Surviving", "Entries of the other named genres", "Surviving", "Periods compared", "Pooled odds ratio", "p"], t3x_rows, num=(1, 2, 3, 4, 5, 6, 7))}
<p class="muted">Added after the results; not fixed in advance. The same test among the company
entries with a genre named.</p>
<p>Among the plays of playing companies with a genre named, {pct(g_share['comedy'])} of the
comedies survive, {pct(g_share['tragedy'])} of the tragedies and {pct(g_share['history'])} of
the histories. Inside periods the difference for comedy holds (odds ratio
{X3['Comedy']['odds']:.2f}, p {pf(X3['Comedy']['p'])}); for history it is
{X3['History']['odds']:.2f} (p {pf(X3['History']['p'])}). One caution applies. For a lost play
the genre is the cataloguer's inference, often from the title alone, and a title that names a
king is easier to class than a proverb. Two lost plays of 1595 on one page of the catalogue show
it: <i>Longshanks</i> (entry 1007) is classed as a history, and for <i>Crack Me This Nut</i>
(entry 1008) the catalogue gives only the word of the record, "play" (vol. III, p. 296). Lost
comedies may therefore be more often without a genre than lost histories. The safe statement is
that the lost plays were not a random sample of kinds, and that histories are over-represented
among the lost plays that can be classed.</p>

<h3>Further loss: the nearest earlier part</h3>
{table(["Scenario", "Plays kept, of " + str(n_gplays), "Nearest earlier part unchanged", "Mean chance that its play is kept", "Found part among the first 3 of the full list", "By the formula", "Among the first 10", "By the formula", "Mean of the median place"], fl_rows("adj"), num=(1, 2, 3, 4, 5, 6, 7, 8))}
<p class="muted">Test 4, play-adjusted space. {N_DEL} removals of whole plays for each scenario;
mean, with the range that holds 95% of the removals. Each play is kept with the chance its
period has in the scenario: S1 {", ".join(pct(v) for v in P['S1'])} for the nine periods;
S2 {", ".join(pct(v) for v in P['S2'])}; S3 {pct(s_adm, 1)}; S4 50%. The corpus has
{", ".join(str(int(v)) for v in plays_per)} plays in the nine periods ({n_before} before 1533
and {n_after} after 1636 are counted with the first and the last). The columns "by the formula"
were added after the results: 1 &minus; (1 &minus; s)<sup>k</sup>, with s the mean chance in the
fourth column. So was the count of plays among the ten nearest earlier parts in the text
below.</p>
<div class="fig">{fig_top3}</div>
<p class="muted">Play-adjusted space. The share of parts whose nearest earlier part, after
the removal, was among the first three of their list before it. Mean and the range that holds 95%
of the {N_DEL} removals.</p>
<p>When about half of the plays are removed (S1, S2 and S4), a part keeps its nearest earlier
part in {pct(min(f('same', s) for s in ('S1', 'S2', 'S4')))} to
{pct(max(f('same', s) for s in ('S1', 'S2', 'S4')))} of cases. That figure is arithmetic: the
nearest earlier part is still there when its play is kept. The finding is in the next columns.
The part found after the removal was among the first three of the full list in
{pct(min(f('top3', s) for s in ('S1', 'S2', 'S4')))} to
{pct(max(f('top3', s) for s in ('S1', 'S2', 'S4')))} of cases, and among the first ten in
{pct(min(f('top10', s) for s in ('S1', 'S2', 'S4')))} or more. At the Admiral's Men's rate (S3)
only {f('plays', 'S3'):.0f} plays are left, and the part found was among the first ten of the
full list in {pct(f('top10', 'S3'))} of cases.</p>
<p>A simple formula gives nearly the same figures. If a share s of the plays is kept, and plays
are lost independently of how their parts speak, the part found nearest is among the first k of
the full list with probability 1 &minus; (1 &minus; s)<sup>k</sup>. The experiment falls below
the formula where few plays are kept (S3: {pct(f('top10', 'S3'))} against
{pct(1 - (1 - EXP[('adj', 'S3')]) ** 10)} at ten, and {pct(f('top10', 'S3', 'raw'))} in the
unadjusted space). The reason is that several of a part's nearest earlier parts often belong to
one play and are lost together: the ten nearest earlier parts of a part come from
{DISTINCT['adj']:.1f} plays on average, and from {DISTINCT['raw']:.1f} in the unadjusted space.
The formula can be turned round and applied to the loss already suffered. If s is the share of
the plays of a period that reached this corpus, the nearest earlier part shown on the site is the
true nearest earlier part with probability about s. With the catalogue's own figures s is at most
{pct(cov_all)} over the whole period, for dramatic works of every kind taken together. The nearest
earlier part on the site is then among the true first ten with a probability of about
{pct(1 - (1 - cov_all) ** 10)}, and the chance that it is the true first is about one in
{1 / cov_all:.0f}. These two figures hold only if plays were lost without regard to how their
parts speak, which the tests above contradict for genre.</p>
{table(["Scenario", "Plays kept, of " + str(n_gplays), "Nearest earlier part unchanged", "Mean chance that its play is kept", "Found part among the first 3 of the full list", "By the formula", "Among the first 10", "By the formula", "Mean of the median place"], fl_rows("raw"), num=(1, 2, 3, 4, 5, 6, 7, 8))}
<p class="muted">The same in the unadjusted space.</p>

<h3>Further loss: followers and first appearances</h3>
{table(["Scenario", "Followers: rank correlation with the full corpus", "Of the 20 most followed, still among the 20", "Earliest member of a cluster: years later", "Fifth earliest member: years later", "First tenth of the members: years later"], fl_rows2("adj"), num=(1, 2, 3, 4, 5))}
<p class="muted">Test 4, play-adjusted space. Years later: the year in the reduced corpus minus
the year in the full corpus, mean of the 25 site clusters. The last column was added after the
results; it is the site's "established by".</p>
<div class="fig">{fig_d1}</div>
<p class="muted">Play-adjusted space. The mean, over the 25 clusters, of the number of years
by which the earliest member is later than in the full corpus. Mean and the range that holds 95%
of the {N_DEL} removals.</p>
<p><b>Followers.</b> The number of followers of a part is the most stable of the three. With
about half of the plays removed, the ranking of the parts that remain agrees with their ranking
in the full corpus at {fr('rho')[0]:.2f} to {fr('rho')[1]:.2f} (rank correlation), and on
average {fr('top20')[0]:.1f} to {fr('top20')[1]:.1f} of the 20 most followed parts are still among
the 20. This fits <a href="rq25-claims-of-the-criticism.html">RQ25</a>, which found that the
number of followers measures how central a part is. A central part stays central whichever plays
are lost.</p>
<p><b>First appearances.</b> The year in which a cluster is first recorded is the least stable.
At the catalogue's rates the earliest member of a cluster is on average {f('d1'):.0f} years
later than in the full corpus, and the fifth earliest {f('d5'):.0f} years later. The reason is in
the first table: the early periods have the lowest surviving shares and the fewest plays
({int(plays_per[0])} plays before 1567). When one half is removed evenly (S4) the shift is
{f('d1', 'S4'):.0f} years. The year by which the first tenth of the members had appeared, which
the site calls "established by", moves by {f('d10'):.0f} years at the catalogue's rates (S1)
and does not move when one half is removed evenly (S4: the range of the 200 removals includes
zero). A share of the members is a steadier measure than a first member, and it still moves when
early plays are lost more often than late ones.</p>
{table(["Scenario", "Followers: rank correlation with the full corpus", "Of the 20 most followed, still among the 20", "Earliest member of a cluster: years later", "Fifth earliest member: years later", "First tenth of the members: years later"], fl_rows2("raw"), num=(1, 2, 3, 4, 5))}
<p class="muted">The same in the unadjusted space. The last three columns do not depend on the
space, because the clusters and the years are the same.</p>

<h3>What stands in for a lost predecessor</h3>
{table(["The part that stands in has", "Play-adjusted: the substitute", "A random earlier part", "Unadjusted: the substitute", "A random earlier part"], t5_rows, num=(1, 2, 3, 4))}
<p class="muted">Test 5. For each of {A['n']:,} parts the play of its nearest earlier part is
removed, and the part then nearest is compared with the part removed. Beside it: an earlier part
of another play drawn at random. Authors: {A['n_auth']:,} parts for which both have a named
author. 95% intervals from resampling plays.</p>
<p>In the space the site uses, the substitute belongs to the same cluster as the part it
replaces in {pct(A['cl_sub'][0])} of cases. A random earlier part does in
{pct(A['cl_rnd'][0], 1)}, so the substitute is far from random, and it is still of another
cluster more than two times in three. It has an author in common with the part removed in
{pct(A['au_sub'][0], 1)} of cases, hardly more than a random earlier part
({pct(A['au_rnd'][0], 1)}); this agrees with
<a href="rq11-what-an-edge-measures.html">RQ11</a>, where a part's nearest earlier part shares
its author only a little more often than chance. In the unadjusted space the
substitute keeps the author more often ({pct(Rw['au_sub'][0])}) and the cluster less often
({pct(Rw['cl_sub'][0])}), because that space still holds what the parts of a play share. A
statement about the kind of a part's predecessor ("the nearest earlier part is a clown of the
1590s") is therefore safer than a statement about the predecessor itself, and not safe: with
the nearest play gone, the kind changes in most cases.</p>

<h3>Dates</h3>
{table(["Dates used", "Play-adjusted: same nearest earlier part", "The site's earlier part is no longer earlier", "Unadjusted: same nearest earlier part", "The site's earlier part is no longer earlier"], t6_rows, num=(1, 2, 3, 4))}
<p class="muted">Test 6. The project table gives two dates of first performance: the Annals date,
which the site uses, and the catalogue's best guess. Of the {i6['plays']} plays in the graph,
{i6['cat']} have both; they give the same year for {i6['same']} plays, years within 2 of each
other for {i6['w2']} and within 5 for {i6['w5']}; the largest difference is {i6['maxd']} years.
Limits are given for {i6['limits']} plays ({i6['src'].get('catalogue', 0)} from the catalogue,
{i6['src'].get('Annals', 0)} from the Annals), with a median width of {i6['width']:.0f} years; the
other plays keep their year in every draw, so the second row understates the uncertainty.</p>
<p>With the catalogue's dates in place of the Annals dates, {pct(a6[0])} of parts keep their
nearest earlier part. With each play's year drawn inside its limits, {pct(d6[:, 0].mean())} do.
In an average draw, {pct(d6[:, 1].mean())} of the site's links no longer run from an earlier
play to a later one, because the two plays change places or fall in the same year. That is about
one link in {1 / d6[:, 1].mean():.0f}. Dates change fewer links than loss does.</p>

<h3>The register's figure</h3>
<p>Test 7. {pct(r7['parts_perf'], 1)} of the {r7['parts']:,} speaking parts belong to a text with
a date of first performance in the project table. The register's figure,
{pct(r7['parts_perf_before'], 1)}, was the share until 8 December 2026, when seven texts with
{r7['bare_parts']} parts that had no catalogue record were given their own (see the note at the
top of the page). For the
{r7['cl']:,} clustered parts the share is {pct(r7['cl_perf'], 1)}. {r7['texts_perf']} of the
{r7['texts']} texts have such a date. Seven more texts, all from the First Folio, have a year of
first performance supplied by the project. The other {r7['undated']} texts have no year of any
kind: they were not matched to a record of the Database of Early English Playbooks, which is
where the table's dates come from. They hold {r7['undated_parts']:,} parts, of which
{r7['undated_cl']} are clustered parts in {r7['undated_texts_cl']} texts. These parts appear on
the Map and in the clusters, and they are absent from every count on this site that uses time.
The table records nothing else about these texts, so this study cannot say why they were not
matched. Two things can be counted. {r7['untitled']} of the {r7['undated']} have no title in the
table either, and the site shows them by their number. {r7['und_dot']} of the {r7['undated']} are
one of several texts in one file of the corpus, which is a collected volume in most cases, against
{r7['dat_dot']} of the {r7['dated']} texts with a year. They are not a random set, and they are
not confined to the edges of the period. Among those with a title are well-known plays of the
London companies ({", ".join("<i>" + esc(x) + "</i>" for x in NAMED7['stage'])}), masques and
entertainments ({", ".join("<i>" + esc(x) + "</i>" for x in NAMED7['masque'])}) and early
interludes ({", ".join("<i>" + esc(x) + "</i>" for x in NAMED7['early'])}).</p>

<h3>The check of the count</h3>
{table(["What was compared", "Result"], [
    ["Lost or surviving, 50 entries drawn at random", "50 agree with the heading on the page"],
    [f"The same, for the {n_img} of the 50 that lie in volumes I, III and IV, against an image of the page", f"{n_img} agree: a lost play has its title in white on black, and the count has it as lost"],
    [f"Entry number, the same {n_img}", f"{n_img} agree with the printed number"],
    ["Year, 50 entries", "50 agree with the date on the page or, where the page gives limits only, with the entries around it"],
    ["Kind of first production, 50 entries", f"{kinds['ok']} right; {kinds['unread']} not read although the page names a production; {kinds['other']} put under &ldquo;other&rdquo; although the page names a college, a town or a company of players; {kinds['open']} read as none, with none in the text of the page and no image looked at"],
])}
<p class="muted">Test 8. The sample and the reading of each entry:
<a href="rq33_parse_check.csv">rq33_parse_check.csv</a>.</p>
<p>The count of lost and surviving plays is sound. The count by kind of production is not exact:
in this sample one named production in {(kinds['ok'] + kinds['unread'] + kinds['other']) // (kinds['unread'] + kinds['other'])}
was missed or put under "other". The numbers of entries for playing companies in this study are
therefore too low by an unknown amount, and the tests that use them (3a, 3b, 3c and scenario S2)
assume that the entries missed are like the entries read.</p>

<h2>5. Characters</h2>
{table(["Part", "Nearest earlier part on the site", "Similarity", "Chance that its play is kept (S2)", "With that play removed", "Similarity", "Same cluster as the part removed"], ex_rows, num=(2, 3, 5))}
<p class="muted">Examples, not a sample: the four landmark parts of
<a href="rq06-landmark-origins.html">RQ6</a>, with Vindice and the Falstaff of <i>1 Henry
IV</i>. Play-adjusted space.
"Chance that its play is kept": the surviving share of playing companies' plays in the period of
that play.</p>
<p>The table shows the test of part 4 for single parts. For each of them the part found when
the nearest play is removed is almost as near as the part it replaces. A value for one named part
is a weak basis for a claim, as <a href="rq25-claims-of-the-criticism.html">RQ25</a> found, and
the table should not be read as a finding about these plays.</p>

<h2>6. Criticism</h2>
<blockquote>This is an enumerative, descriptive, and analytical catalogue of identifiable
dramatic works, both extant and lost, written by English, Welsh, Irish, and Scottish authors, in
all languages, during the 110 years between 1 January 1533 and 31 December
1642.<cite>Wiggins, <i>British Drama 1533&ndash;1642</i>, vol. I, p. ix</cite></blockquote>
<blockquote>Readers need to bear in mind that the process inevitably entails adding a strong
element of educated guesswork, and should use entries on lost plays with due
caution.<cite>Wiggins, vol. I, p. xxi, on the reconstruction of lost plays</cite></blockquote>
<blockquote>Headings for plays which are extant more or less in their entirety are given in
black type on a white background. For plays which are extant only as fragments, the heading
appears in black type on a grey background. Lost plays are headed in white type on a black
background.<cite>Wiggins, vol. I, p. xxiii</cite></blockquote>
<blockquote>For lost plays, this section gives the source of the evidence on which our knowledge
of the play's existence is founded.<cite>Wiggins, vol. I, p. xxiv, on the section
EVIDENCE</cite></blockquote>
<p><b>What follows from these.</b> The catalogue lists the lost plays that can be identified. A
play that left no record is in no list, so a count from the catalogue gives the least that was
lost. The genre, the roles and the plot of a lost play are reconstructions, and the cataloguer
asks for caution; the genre table of part 4 depends on them. The three kinds of heading are the
reason why the count reads the words TEXT and EVIDENCE and not the titles: a title printed in
white on black is often missing from the text layer of the files.</p>
<p><b>Proposition 25 of the survey.</b> The project's survey of character criticism lists, under
several names, what one vector for a part cannot hold: the order of the speeches, the person
addressed, what is left unsaid, and the actor's body.
<a href="rq25-claims-of-the-criticism.html">RQ25</a> records it as a statement of limits. It
applies to every link on this site. Two parts can be near in their words and far apart in voice,
gesture, music and casting, and the reverse; a likeness that an audience saw or heard and that
the words do not carry leaves no link here. Nothing in this study tests it.</p>

<h2>7. Evidence</h2>
<p>Part 4: @TAB@ tables and @FIG@ figures. Part 5: one table. The counts from the catalogue:
<a href="rq33_catalogue_counts.csv">rq33_catalogue_counts.csv</a> and
<a href="rq33_catalogue_tables.csv">rq33_catalogue_tables.csv</a>. Every measure of test 4, both
spaces: <a href="rq33_further_loss.csv">rq33_further_loss.csv</a>. The check of the count:
<a href="rq33_parse_check.csv">rq33_parse_check.csv</a>.</p>

<h2>8. Result and other explanations</h2>
<p><b>The conditions a claim of influence must carry.</b></p>
<ol>
<li><b>Say what was searched.</b> "Nearest earlier part" means nearest among the earlier parts
in this corpus: {pct(cov_surv)} of the works that survive and at most {pct(cov_all)} of the
works known to have existed ({pct(cov_early)} for the years up to 1602).</li>
<li><b>Give the first ten, not the first one.</b> Under a further loss of about half the plays
the first one changes at least as often as it stays; the part found is among the former first ten
in
{pct(min(f('top10', s) for s in ('S1', 'S2', 'S4')))} of cases or more.</li>
<li><b>Do not name the kind of the predecessor from one part.</b> With the nearest play gone,
the part that stands in is of another cluster more than two times in three.</li>
<li><b>Do not date the beginning of a kind by its earliest member.</b> At the catalogue's rates
the earliest member moves by {f('d1'):.0f} years. The first tenth of the members moves by
{f('d10'):.0f}.</li>
<li><b>Give the limits of the dates.</b> When years are drawn inside their limits, about one
link in {1 / d6[:, 1].mean():.0f} no longer runs from an earlier play to a later one, and
{r7['undated']} texts have no year and are in no link.</li>
<li><b>Followers can be compared; they do not show imitation.</b> The ranking by followers is
stable under loss. It measures how central a part is
(<a href="rq25-claims-of-the-criticism.html">RQ25</a>).</li>
<li><b>Say what kinds are thin.</b> Among the plays that can be classed, histories were lost
more often than comedies. Of the plays of playing companies up to 1602 about a quarter survive,
and of the Admiral's Men's {pct(s_adm)}. For companies whose lost plays no account book records,
the share lost is not known.</li>
<li><b>Words only.</b> A link is a likeness of words. What was seen and heard on the stage is
outside the measure.</li>
</ol>
<p><b>What the experiment does not show.</b> It removes plays from the corpus as it stands. To
read its figures as a measure of the loss already suffered, one must assume that plays were lost
at random with respect to how their parts speak. Test 3 contradicts that for genre, and
<a href="rq21-genre-from-cast.html">RQ21</a> found that the genre of a play can be told from the
way the whole play is written. The real distortion is therefore uneven. It is larger than the
experiment's for the kinds that were lost more often, such as histories, and smaller for the kinds
that were lost less often. What the lost plays contained cannot be measured from the plays that
survive.</p>
<p><b>The surviving shares are ceilings.</b> A lost play is counted only if a record names it.
For companies with no account book the count of lost plays is too low by an unknown amount.</p>
<p><b>The count.</b> Lost and surviving were checked and agree in all 50 sampled entries. The
kind of production is under-read, and an entry without the field ORIGINAL PRODUCTION is not
counted for any company. Volume X is missing, so the count stops at 1636, and plays of 1637 to
1642 take the rate of 1632 to 1636.</p>
<p><b>One catalogue.</b> Another list of lost plays would give other numbers. The catalogue
includes masques, pageants and college plays, which were lost and kept for other reasons than
plays of the commercial stage; the columns for playing companies are the nearer comparison for
most of the corpus.</p>

<h2>9. Strength of the case</h2>
{C.strength_table([
    ("Case list fixed by a rule", f"Yes: every entry of volumes I to IX of the catalogue; every clustered part with a year"),
    ("Tests fixed before they were run", "Eight tests, yes, with the rating rule. The totals of the count had been seen, as the page says. Six additions are marked"),
    ("Result clear of chance", f"Test 4: {N_DEL} removals for each scenario, with ranges. Test 3: p from {N_SHUF:,} shuffles inside periods. Test 5: intervals from resampling plays"),
    ("Stable across clustering runs", "Tests 4a, 4b, 4c and 6 do not use the clusters. Tests 4d and 5 use the site's partition only"),
    ("The same in both spaces", f"Yes: under S2 the share among the first three differs by {100 * gap3:.1f} points and the rank correlation of followers by {gaprho:.2f}"),
    ("Engages named criticism", "The catalogue's own account of its scope and of its lost plays, quoted with pages; proposition 25 as a stated limit"),
    ("Sources checked", f"The count against the page for 50 entries ({n_img} of them against an image); the quotations and the two entries named against images of the pages; the count made a second time from the nine volumes by one script, with the same checksums"),
], (verdict, "By the rule fixed in advance, which does not allow &ldquo;strong&rdquo;: no experiment on surviving plays can show what the lost plays contained. The figures for further loss, for dates and for the catalogue's count are firm. The step from further loss to the loss already suffered rests on an assumption that test 3 contradicts in one respect. For print, the count needs volume X and a second reading of the kind of production."))}

<h2>10. Reproduction and sources</h2>
<ul>
<li>Script: <code>code/case_studies/rq33_survival_and_lost_plays.py</code> (with
<code>common.py</code>; the landmark parts of <code>rq06_landmark_origins.py</code>).</li>
<li>The count: <code>code/case_studies/rq33_wiggins_parse.py</code> makes the two files of
counts from the nine PDF volumes, which are not in the repository. The script above checks both
files against a recorded checksum.</li>
<li>Catalogue: {wig}, pp. ix, xxi, xxiii, xxiv; vols II&ndash;IX (2012&ndash;2018).</li>
<li>Dates of first performance in the project table: the Database of Early English Playbooks,
which gives the date of the <i>Annals of English Drama</i> and that of the catalogue.</li>
</ul>"""
    part4 = body[body.index("<h2>4. Results"):body.index("<h2>5. Characters")]
    words = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen".split()
    body = body.replace("@TAB@", words[part4.count("<table")]).replace("@FIG@", words[part4.count('<div class="fig">')])
    C.page(SLUG, "How do survival bias and lost plays distort genealogies?", "RQ33", body, "RQ33")
    return locals()


if __name__ == "__main__":
    main()
