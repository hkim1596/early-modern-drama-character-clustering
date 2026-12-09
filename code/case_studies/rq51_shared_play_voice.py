"""RQ51. Does play adjustment remove a shared style of characterization?

Fixed before inspection of the new results, 9 December 2026.
For each play with four or more clustered parts and at least one comparison
play by the same named author in the same decade, calculate mean within-play
raw cosine minus mean cross-play cosine. Match candidate peers to the lengths
of the parts they replace within a factor of two. Weight plays equally.
Repeat in adjusted space and after excluding flagged parts, flagged plays and
other-language plays. Show by decade and author; contrast Lyly and Shakespeare
before 1600 with contemporaries, without treating co-authorship as sole authorship.
Bootstrap plays, separately within decade, 2,000 times. A positive raw excess
with a 95% interval excluding zero across the exclusions and a smaller adjusted
excess rates promising. Other measured outcomes rate weak. A shared statistical
signature alone cannot establish deliberate imitation among a play's characters.
"""

from html import escape

import numpy as np
import pandas as pd

import authorship_cases as M
import common as C


def play_means(frame, spaces):
    plays = []
    for tcp,g in frame[frame.yg.notna()].groupby("TCP",sort=True):
        auth = frozenset(C.author_names(g.author.iloc[0]))
        if len(g)>=4 and auth:
            plays.append((tcp,g,auth,int(g.yg.iloc[0])//10*10))
    by_decade = {}
    for tcp,g,auth,decade in plays:
        by_decade.setdefault(decade,[]).append((tcp,g,auth))
    out = []
    for tcp,g,auth,decade in plays:
        peers = [v for key,v,names in by_decade[decade] if key != tcp and names & auth]
        if not peers:
            continue
        h = pd.concat(peers)
        # Each within-play ordered pair (i,j) has its own comparison pool:
        # possible replacements of j with between half and twice its words.
        ng = g.n_words.to_numpy()
        nh = h.n_words.to_numpy()
        near = (nh[None,:] >= ng[:,None]/2) & (nh[None,:] <= ng[:,None]*2)
        matches = near.sum(axis=1)
        pair_mask = np.broadcast_to(matches>0,(len(g),len(g))).copy()
        np.fill_diagonal(pair_mask,False)
        if not pair_mask.any():
            continue
        row = dict(TCP=tcp,title=g.title.iloc[0],authors="; ".join(sorted(auth)),decade=decade,
                   parts=len(g),peer_plays=len(peers),pairs=pair_mask.sum())
        for key in ("raw","adj"):
            v = spaces[key][g.index].astype(float)
            w = spaces[key][h.index].astype(float)
            within = v @ v.T
            # Means of candidate vectors allow the matching pool to vary by j.
            means = (near.astype(float) @ w) / np.maximum(matches,1)[:,None]
            cross = v @ means.T
            row[key+"_within"] = within[pair_mask].mean()
            row[key+"_cross"] = cross[pair_mask].mean()
            row[key+"_excess"] = row[key+"_within"] - row[key+"_cross"]
        out.append(row)
    return pd.DataFrame(out)


def main():
    t,sp,_ = C.load()
    results = []
    for label, eligible in M.samples(t).items():
        results.append(play_means(eligible,sp).assign(sample=label))
    d = pd.concat(results,ignore_index=True)
    stats, pass_all = [], True
    for label,g in d.groupby("sample",sort=False):
        bounds = M.boot_mean(g.raw_excess,g.decade)
        raw, adj = g.raw_excess.mean(), g.adj_excess.mean()
        pass_all &= bounds[0]>0 and raw>adj
        stats.append([label,len(g),M.fmt(raw),M.interval(bounds),M.fmt(adj)])
    mainset = d[d["sample"]=="All eligible"]
    rating = "promising" if pass_all else "weak"
    answer = (f'Across {len(mainset)} plays the other parts of the same play are '
              f'{abs(mainset.raw_excess.mean()):.3f} cosine units '
              f'{"closer than" if mainset.raw_excess.mean()>0 else "farther away than"} comparable parts of '
              f'the same decade by a credited author. The mean difference after adjustment is {mainset.adj_excess.mean():+.3f}.')
    checks = C.table(["Sample","Plays","Raw excess","95% interval","Adjusted excess"],stats,[1,2,3,4])
    decades = mainset.groupby("decade").raw_excess.agg(["mean","size"])
    fig = C.bars_svg([f"{int(k)}s ({r['size']:.0f} plays)" for k,r in decades.iterrows()],
                     decades["mean"].tolist(),fmt="{:+.3f}",left=170,ref=0)
    authors = (mainset.assign(name=mainset.authors.str.split("; ")).explode("name")
               .groupby("name").agg(plays=("TCP","size"),raw=("raw_excess","mean"),adj=("adj_excess","mean"))
               .query("plays>=3").sort_values("raw",ascending=False))
    authors_table = C.table(["Credited author","Plays","Raw excess","Adjusted excess"],
                    [[escape(str(k)),int(r.plays),M.fmt(r.raw),M.fmt(r.adj)] for k,r in authors.iterrows()],
                    [1,2,3])
    early = mainset[mainset.decade<1600]
    groups = [("Lyly",early[early.authors.str.contains(r"\bLyly,",regex=True)]),
              ("Shakespeare",early[early.authors.str.contains("Shakespeare, William",regex=False)]),
              ("Other credited authors",early[~early.authors.str.contains(r"\bLyly,|Shakespeare, William",regex=True)])]
    effect = C.table(["Before 1600","Plays","Raw excess","Adjusted excess"],
                     [[name,len(g),M.fmt(g.raw_excess.mean()),M.fmt(g.adj_excess.mean())] for name,g in groups],[1,2,3])
    assert groups[1][1].raw_excess.mean() <= groups[2][1].raw_excess.mean()
    csv = M.write_data(__file__,d)
    body = ('<h2>When one speaker answers another</h2><p>Lara Bovilsky identifies a practice in '
            'Lyly in which characters share or vary their self-descriptions (“Poor Painted Shadows,” '
            'p. 181); p. 178 describes “speaking styles or narrative parallels that connect multiple '
            '‘individuals.’” In <i>The Two Gentlemen of Verona</i>, one friend announces his journey '
            'and the one staying behind imagines his friend’s future recollection. Their forms of address '
            'make each turn intelligible through the other.</p>'
            + M.excerpt(t,"A11954.2::VALENTINE","C Ease to persuade",17)
            + M.excerpt(t,"A11954.2::PROTEUS","Wilt thou be gone?",21) + C.QUOTE_NOTE
            + '<h2>Compare speakers of similar length across plays</h2><p>For every ordered pair of '
            'different clustered characters in a play of four or more, compare their raw cosine with '
            'the focal character’s average cosine to substitutes for the second speaker. Substitutes '
            'belong to another qualifying play sharing a named author and decade, and have between half '
            'and twice the second speaker’s word count. Average the matched pairs within each play, then '
            'give every play equal weight. The comparison is repeated in the site’s adjusted space.</p>'
            + checks + '<p>The interval resamples whole plays inside decades 2,000 times, seed 51. '
            'Cross-play comparison pools are held fixed, so this interval describes variation among '
            'the measured plays, conditional on the available peers.</p>'
            + f'<div class="fig">{fig}</div><p>Mean raw within-play excess by decade of first performance '
            '(with the recorded year used where needed).</p><h2>Were Lyly and early Shakespeare exceptional?</h2>'
            + effect + f'<p>Lyly’s eligible plays average {groups[0][1].raw_excess.mean():.3f}; '
            f'early Shakespeare’s average {groups[1][1].raw_excess.mean():.3f}, compared with '
            f'{groups[2][1].raw_excess.mean():.3f} in the contemporary comparison. '
            'The predicted joint advantage is absent here. The table below includes authors credited '
            'on at least three eligible plays from any decade; collaborations count under each named '
            'author. Rank order is descriptive. A shared topic, setting, translator or printer can '
            'produce the same excess. Establishing Bovilsky’s specific mechanism requires aligned passages.</p>'
            + authors_table + C.author_gap_note())
    M.publish(__file__,"RQ51","How much does a play make its speakers sound alike?",answer,body,
              ["Raw and adjusted spaces are directly compared in the same plays.",
               "The comparison matches length, a named author and decade; whole plays receive equal weight.",
               "The statistic cannot identify a particular literary technique."],
              rating,"Shared language is measurable; its dramatic purpose requires passage-level comparison.",csv,
              "Open Valentine and Proteus above and compare their full speeches. Then find A11954.2 "
              "in the CSV to check whether the play has a qualifying comparison set.")


if __name__ == "__main__":
    main()
