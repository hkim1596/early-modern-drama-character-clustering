"""Build the slides for the talk
"The Distribution and Genealogy of Character Types in Early Modern English Drama, Traced with Deep Learning".

Writes docs/talks/character-types/index.html. The images in assets/ come from
capture_site.js (screenshots of this site) and library_excerpts.py (passages cut from printed pages).
Usage: python3 code/talk_character_types/build.py
"""
import os, html

OUT = os.path.join(os.path.dirname(__file__), '..', '..', 'docs', 'talks', 'character-types', 'index.html')
KO = '딥러닝으로 추적한 초기 근대 영국 희곡 인물 유형의 분포와 계보'
EN = 'The Distribution and Genealogy of Character Types in Early Modern English Drama, Traced with Deep Learning'

slides = []


def S(title, body, cite='', cls=''):
    slides.append((title, body, cite, cls))


def img(name, alt, cls=''):
    return f'<img class="{cls}" src="assets/{name}" alt="{html.escape(alt)}">'


def fig(name, alt, note='', cls=''):
    n = f'<p class="note">{note}</p>' if note else ''
    return f'<div class="one {cls}">{img(name, alt)}{n}</div>'


def page(name, alt):
    """A passage cut from a printed page."""
    return f'<div class="page">{img(name, alt)}</div>'


def q(text, who):
    return f'<blockquote><p>{text}</p><footer>{who}</footer></blockquote>'


def note(t):
    return f'<p class="note">{t}</p>'


def two(a, b, cls=''):
    return f'<div class="two {cls}"><div>{a}</div><div>{b}</div></div>'


# ---------------------------------------------------------------- Part 1
S('', f'''<div class="titlepage">
<h1 lang="ko">{KO}</h1>
<p class="en-title">{EN}</p>
<p class="by">Heejin Kim<br>Department of English Language and Literature<br>Digital Humanities Engineering Center<br>Kyungpook National University</p>
</div>''', cls='title')

S('6,466 speaking characters in 494 plays, 1520 to 1641',
  '''<div class="figures"><div><b>494</b><span>plays</span></div><div><b>6,466</b><span>speaking characters</span></div><div><b>1520–1641</b><span>years covered</span></div></div>'''
  + note('One reader can compare a few dozen characters closely. The surviving repertoire has thousands.'))

S('Two things are traced: distribution and genealogy',
  two(img('map-all.png', 'The Map: every character as a dot, coloured by group') + note('<b>Distribution.</b> Where each type of voice occurs.'),
      img('fig-lineage.png', 'Time line of proposed lines of descent, 1580 to 1620') + note('<b>Genealogy.</b> Which earlier characters a character most resembles.')),
  'Both images are from the site.')

# ---------------------------------------------------------------- Part 2
S('Earlier computational study of drama counted words',
  two(page('lib-burrows-p1.jpg', 'First page of Burrows, Questions of Authorship'),
      note('The method is often called “bag of words”. Every word of a text is counted, and the order of the words is discarded.')
      + note('It was built to answer one question above all: who wrote this text?'), 'wide-left'),
  'John Burrows, “Questions of Authorship: Attribution and Beyond”, <i>Computers and the Humanities</i> 37 (2003), p. 5.')

S('A speech becomes a table of counts',
  two(q('Three thousand ducats, well. For three months, well. Antonio shall become bound, well. Three thousand ducats for three months, and Antonio bound.',
        'Shylock, <i>The Merchant of Venice</i> 1.3'),
      '''<table class="counts"><caption>Shylock’s whole part: the most frequent words</caption>
<tr><td>the</td><td>125</td><td>you</td><td>71</td></tr>
<tr><td>I</td><td>120</td><td>my</td><td>69</td></tr>
<tr><td>and</td><td>101</td><td>of</td><td>66</td></tr>
<tr><td>a</td><td>85</td><td>me</td><td>51</td></tr>
<tr><td>to</td><td>80</td><td>in</td><td>46</td></tr></table>''')
  + note('The table is all that the method keeps.'),
  'Counts from the text of Shylock’s part on the site (EEBO-TCP transcription, modernized spelling).')

S('Counting discards word order',
  '''<div class="pairlines"><p>I am not that I play.</p><p>I play not that I am.</p></div>
<table class="counts flat"><tr><td>I</td><td>2</td><td>am</td><td>1</td><td>not</td><td>1</td><td>that</td><td>1</td><td>play</td><td>1</td></tr></table>'''
  + note('The first line is Viola’s, in <i>Twelfth Night</i>. The second rearranges the same six words. The two lines say different things and produce the same counts.'))

S('Counting treats a word as the same word wherever it stands',
  two(q('I’ll have my <b>bond</b>.', 'Shylock, <i>The Merchant of Venice</i> 3.3'),
      q('I love your majesty<br>According to my <b>bond</b>, no more nor less.', 'Cordelia, <i>King Lear</i> 1.1'))
  + note('One bond is a legal contract. The other is a daughter’s duty. A count records “bond” once in each.'))

S('Word counts are good evidence of authorship',
  two(page('lib-arefin-p1.jpg', 'Title and abstract of Arefin et al. 2014'),
      note('256 plays and poems, grouped by how often each used the common words.')
      + note('The groups follow authors: “authors’ characteristic styles are very powerful factors in explaining the variation of word use”.')
      + note('The unit is the whole play. The question is who wrote it.'), 'wide-left'),
  'Arefin, Vimieiro, Riveros, Craig and Moscato, “An Information Theoretic Clustering Approach for Unveiling Authorship Affinities in Shakespearean Era Plays and Poems”, <i>PLoS ONE</i> 9 (2014).')

S('A language model reads each word with the words around it',
  two('<p class="ctx">I’ll <u>have</u> <u>my</u> <b>bond</b>.</p>',
      '<p class="ctx">I <u>love</u> your <u>majesty</u><br><u>According</u> to <u>my</u> <b>bond</b></p>')
  + note('The model has been trained on a very large amount of text. From it the model has learned which words are used together and in what order.')
  + note('It therefore gives “bond” a different reading in each line, according to the underlined words near it.'))

S('The model gives every speech a position',
  two('''<div class="three">
<p><span class="k">1</span> “I tell you what sir as I was going a field to serve my father’s great horse” <i>Mouse, Mucedorus</i></p>
<p><span class="k">2</span> “I think Crab my dog be the sourest natured dog that lives” <i>Lance, The Two Gentlemen of Verona</i></p>
<p><span class="k">3</span> “I hold the Fates bound fast in iron chains, / And with my hand turn Fortune’s wheel about” <i>Tamburlaine, 1 Tamburlaine</i></p></div>''',
      '''<svg class="points" viewBox="0 0 420 300" role="img" aria-label="Three points: 1 and 2 close together, 3 apart">
<rect x="1" y="1" width="418" height="298" fill="none" stroke="#111" stroke-width="1"/>
<circle cx="95" cy="205" r="7"/><text x="110" y="211">1</text>
<circle cx="130" cy="232" r="7"/><text x="145" y="238">2</text>
<circle cx="330" cy="70" r="7"/><text x="345" y="76">3</text></svg>''')
  + note('Speeches written in a similar way receive nearby positions. Each character’s whole part is read, not a sample of it. The drawing is a sketch; the positions on the site are computed.'))

S('Clustering finds where the positions gather',
  fig('map-all.png', 'The Map with all 25 groups', 'The 25 groups come from the speeches. No one defined them beforehand. A group has a centre and an edge, and characters at the edge share features with neighbouring groups.', 'side'),
  'Site: Map.')

S('The two methods find different neighbours for the same character',
  '''<table class="compare"><tr><th></th><th>Word counts</th><th>Language model</th></tr>
<tr><td>What is compared</td><td>how often the 200 commonest words occur</td><td>the whole part, read in order</td></tr>
<tr><td>A neighbour found only by this method more often has</td><td>the same author</td><td>the same gender, rank and genre</td></tr></table>'''
  + note('Of a character’s ten nearest neighbours, the two methods share fewer than one (0.2 to 0.4). Word counts are the better guide to who wrote a part. The language model is the better guide to what kind of part it is.'),
  'Site: Case studies, “Word frequencies and embeddings find different neighbours” (well supported).')

# ---------------------------------------------------------------- Part 3
S('Critics have sorted stage characters into types',
  page('lib-doran-216.jpg', 'Doran, Endeavors of Art, p. 216') + note('Doran names each type by examples in the plural. The list is built from memory of the plays.'),
  'Madeleine Doran, <i>Endeavors of Art: A Study of Form in Elizabethan Drama</i> (1954), p. 216.')

S('The period had its own list of types',
  page('lib-doran-220.jpg', 'Doran, Endeavors of Art, p. 220, quoting Thomas Wilson') + note('Doran is quoting Thomas Wilson’s rhetoric. Types were taught in the schoolroom as rules of decorum.'),
  'Doran, <i>Endeavors of Art</i>, p. 220.')

S('Critics have traced lines of descent between characters',
  '''<svg class="timeline" viewBox="0 0 1160 400" role="img" aria-label="Lines of descent proposed by critics, 1585 to 1615">
<g class="axis"><line x1="60" y1="360" x2="1120" y2="360"/>
<text x="60" y="388">1585</text><text x="236" y="388">1590</text><text x="413" y="388">1595</text><text x="590" y="388">1600</text><text x="766" y="388">1605</text><text x="943" y="388">1610</text><text x="1120" y="388">1615</text></g>
<g class="row"><text class="lab" x="60" y="34">Stage Jew (Logan 2007)</text><line x1="201" y1="62" x2="449" y2="62"/><circle cx="201" cy="62" r="6"/><circle cx="449" cy="62" r="6"/><text x="201" y="90">Barabas</text><text x="449" y="90">Shylock</text></g>
<g class="row"><text class="lab" x="60" y="122">Revenger (Bowers 1940)</text><line x1="131" y1="150" x2="802" y2="150"/><circle cx="131" cy="150" r="6"/><circle cx="625" cy="150" r="6"/><circle cx="802" cy="150" r="6"/><text x="131" y="178">Hieronimo</text><text x="625" y="178">Hamlet</text><text x="802" y="178">Vindice</text></g>
<g class="row"><text class="lab" x="60" y="210">Tamburlaine’s followers (Berek 1982)</text><line x1="131" y1="238" x2="378" y2="238"/><circle cx="131" cy="238" r="6"/><circle cx="166" cy="238" r="6"/><circle cx="378" cy="238" r="6"/><text x="125" y="266" style="text-anchor:end">Tamburlaine</text><text x="172" y="266" style="text-anchor:start">Sulla, Marius</text><text x="378" y="266">Locrine, Humber</text></g>
<g class="row"><text class="lab" x="60" y="298">Malcontent (Stoll 1906, Bradbrook 1935)</text><line x1="625" y1="326" x2="1085" y2="326"/><circle cx="625" cy="326" r="6"/><circle cx="731" cy="326" r="6"/><circle cx="802" cy="326" r="6"/><circle cx="1085" cy="326" r="6"/><text x="625" y="350">Hamlet</text><text x="721" y="350">Malevole</text><text x="812" y="350">Vindice</text><text x="1085" y="350">Bosola</text></g>
</svg>''' + note('Each line was drawn by a critic from the plays that critic knew. The characters are placed at their year of first performance.'),
  'Lines as listed on the site: Case studies, “Gerontus is Shylock’s closest match among 1,571 earlier characters”.')

S('Most plays of the period are lost',
  page('lib-lost-2.jpg', 'McInnis and Steggle, Lost Plays in Shakespeare’s England, p. 2') + note('Any distribution or genealogy is drawn from the plays that survive. A lost play may stand between two surviving ones.'),
  'David McInnis and Matthew Steggle, eds., <i>Lost Plays in Shakespeare’s England</i> (2014), p. 2.')

# ---------------------------------------------------------------- Part 4
S('The site', fig('site-home.png', 'Home page of the site'),
  'hkim1596.github.io/early-modern-drama-character-clustering')

S('The texts are from EEBO-TCP; the records are from Wiggins and Richardson’s catalogue and DEEP',
  two(page('lib-wr-mouse.jpg', 'Catalogue entry for Mouse in Mucedorus'),
      note('Each character is represented by everything the character says.')
      + note('Parts under 150 words are left out.')
      + note('Names are hidden and spelling is modernized before the model reads the speech.')),
  'Martin Wiggins and Catherine Richardson, <i>British Drama 1533–1642: A Catalogue</i>, vol. 3 (2013), p. 83, <i>Mucedorus</i> (no. 884).')

S('The Map shows every character as a dot', fig('map-all.png', 'The Map', 'Colour marks the group. The menus above the plot limit it to a decade, genre, author, play, play type, theatre or company.', 'side'), 'Site: Map.')
S('The Map limited to the 1590s', fig('map-1590s.png', 'The Map with the 1590s highlighted', 'Characters of other decades are dimmed. Clicking a group name in the legend hides or shows that group.', 'side'), 'Site: Map, decade menu.')
S('Pointing at a dot names the character', fig('map-hover-mouse.png', 'Hover box for Mouse', 'The box gives play, author, date, genre, role and group. Here: Mouse, in <i>Mucedorus</i>.', 'side'), 'Site: Map.')
S('The character page gives the records and the full speech', fig('site-mouse.png', 'Character page for Mouse', '<i>Mucedorus</i>, first performed 1590. 2,576 words. Group: Clowns, beggars and street sellers.', 'side'), 'Site: character page for Mouse.')
S('The group page lists its members by date', fig('site-cluster-clowns.png', 'Group page: Clowns, beggars and street sellers', '317 characters from 206 plays. The page also shows the group’s distinctive words and its earliest strong examples.', 'side'), 'Site: Clusters, Clowns, beggars and street sellers.')
S('53 findings, each with a label for the strength of its evidence', fig('site-case-studies.png', 'Case studies page', 'Labels: well supported, tentative, limited support, more data needed, interpretation. Findings that fail are listed with the rest.', 'side'), 'Site: Case studies.')

# ---------------------------------------------------------------- Part 5
S('The 25 groups differ in size and in date', fig('site-clusters.png', 'Clusters page', 'Each entry gives the number of characters and plays, the range of years and the median year.', 'side'), 'Site: Clusters.')

S('Two clowns from different plays share a group 40.7% of the time',
  fig('fig-clowns.png', 'Bar chart: extra chance that two parts with the same label share a group', 'Chance would give 4.3%. Servants also gather, more weakly.'),
  'Site: Case studies, “Clowns in different plays often sound alike” (well supported).')

S('Six named types are found from speech; the braggart, malcontent and parasite are not',
  '''<div class="lists"><div><h3>Found</h3><p>Vice<br>clown<br>fool or jester<br>messenger<br>pedant or schoolmaster<br>conjurer, magician or witch</p></div>
<div><h3>Not found</h3><p>braggart<br>malcontent<br>parasite</p></div></div>'''
  + note('6 of the 14 types that could be tested, using the role names in the catalogue. The characters the catalogue calls braggarts do not speak alike.'),
  'Site: Case studies, “Clowns, fools and messengers each share patterns of speech” (well supported).')

S('A Vice, a clown and a braggart',
  q('Marry here was a benediction of the Devil’s good grace, body of me I was so afraid I was like to bestench the place.', 'Nichol Newfangle, the Vice, <i>Like Will to Like</i>')
  + q('I tell you what sir as I was going a field to serve my father’s great horse', 'Mouse, the clown, <i>Mucedorus</i>')
  + q('I fight not with my tongue, this is my Oratrix.', 'Basilisco, a braggart, <i>Soliman and Perseda</i>')
  + note('Vice and clown share a manner of speaking. The braggart is defined by what he does in the plot.'),
  'Texts as on the site (EEBO-TCP transcriptions, modernized spelling).', 'quotes')

S('Weimann: the clown joined the Vice and the court fool',
  page('lib-weimann-187.jpg', 'Weimann, p. 187') + note('On the site the Vices of the interludes sit mainly in the group Tosspots and tavern railers, not in Devils, vices and grotesques.'),
  'Robert Weimann, <i>Shakespeare and the Popular Tradition in the Theater</i> (1978), p. 187.')

S('Allegorical voices, Vices, ghosts and mourners are commoner before 1590',
  fig('fig-period-share.png', 'Share by decade for two early and two late groups', 'Constant ladies, conjurers, tragicomic sufferers and gods are commoner from 1610.'),
  'Site: Case studies, “Allegorical voices cluster early and tragicomic sufferers cluster late” (tentative).')

S('No group begins or ends within the period',
  fig('fig-period-diversity.png', 'Diversity of groups by decade', 'Every group has at least six members in every decade from the 1580s to the 1630s. The spread of characters over the groups is much the same in each decade.'),
  'Site: the same case study.')

S('Servants speak lower on a scale of rank than their own masters in 89% of 284 pairs',
  fig('fig-servants.png', 'Servants and their own masters on the scale of rank', 'The scale runs: servants, commoners, gentry, nobles, royal persons. It holds in comedies and tragedies, early and late.'),
  'Site: Case studies, “Genre separates speakers more clearly than service rank” (well supported).')

S('In Shakespeare’s comedies the heroines take the lead through disguise',
  page('lib-salingar-172.jpg', 'Salingar, p. 172') + note('The test: do heroines in male disguise speak between women’s parts and men’s parts?'),
  'Leo Salingar, <i>Shakespeare and the Traditions of Comedy</i> (1974), p. 172.')

S('The catalogue identifies 32 such heroines in 29 plays',
  two(page('lib-wr-portia.jpg', 'Catalogue entry for Portia'), page('lib-wr-julia.jpg', 'Catalogue entry for Julia'))
  + note('The 32 include Portia, Julia, Rosalind, Viola, Bellario and Lyly’s Galatea.'),
  'Wiggins and Richardson, <i>British Drama</i>, vol. 3, p. 342 (<i>The Merchant of Venice</i>) and p. 253 (<i>The Two Gentlemen of Verona</i>).')

S('They speak like other women’s parts',
  fig('fig-heroines.png', 'Positions of the heroines on the scale from men’s parts to women’s parts', 'On a scale where 0 is the average man’s part and 1 the average woman’s part, the heroines average 1.30 and comparable women’s parts 1.10. They are spread over 13 groups.'),
  'Site: Case studies, “Most heroines in male disguise sound close to other women’s parts” (tentative).')

S('The audience knows who Cesario is',
  page('lib-doran-328.jpg', 'Doran, p. 328') + q('I am not that I play.', 'Viola, <i>Twelfth Night</i> 1.5')
  + note('The disguise is in the clothes and the plot. The speech stays a woman’s part.'),
  'Doran, <i>Endeavors of Art</i>, p. 328.')

S('Moll Cutpurse is the one who sits among the men',
  q('I please my self, and care not else who loves me.', 'Moll, <i>The Roaring Girl</i> (1611)')
  + note('Moll wears men’s clothes openly and not as a disguise.'),
  'Site: the same case study.', 'quotes')

# ---------------------------------------------------------------- Part 6
S('Critics name Marlowe’s Barabas as Shylock’s model',
  page('lib-bevington-218.jpg', 'Bevington, p. 218') + page('lib-wr-shylock.jpg', 'Catalogue entry for Shylock'),
  'David Bevington, <i>From Mankind to Marlowe</i> (1962), p. 218. Wiggins and Richardson, vol. 3, p. 342.')

S('All 1,571 earlier characters are ranked against Shylock',
  '<div class="stack">' + img('fig-shylock-rank-a.png', 'Rank chart for Shylock, play-adjusted') + img('fig-shylock-rank-b.png', 'Rank chart for Shylock, unadjusted') + '</div>'
  + note('Each grey bar counts earlier characters at one level of likeness. The further right, the closer the speech is to Shylock’s. The coloured lines mark the named characters. The study makes the comparison in two ways.'),
  'Site: Case studies, “Gerontus is Shylock’s closest match among 1,571 earlier characters” (well supported).')

S('Gerontus ranks first; Barabas ranks second and 17th',
  fig('tab-shylock-nearest.png', 'Shylock’s five nearest earlier and later characters', 'Gerontus, in <i>The Three Ladies of London</i> (1581), is first in both comparisons.'),
  'Site: the same case study.')

S('Gerontus is the moneylender of Robert Wilson’s <i>The Three Ladies of London</i>',
  '<div class="prose"><p>The play was first performed in 1581.</p><p>Gerontus lends money to the merchant Mercadore.</p><p>He forgives the debt rather than see Mercadore renounce his faith.</p></div>',
  'Site: the same case study.')

S('Gerontus and Shylock speak of a debt and of Christian dealing',
  two(q('But many of you Christians make no conscience to falsify your faith and break your day. I should have been paid at three months end, and now it is two year you have been away.', 'Gerontus, <i>The Three Ladies of London</i>'),
      q('He hath disgraced me, and hindered me half a million, laughed at my losses, mocked at my gains, scorned my nation, thwarted my bargains, cooled my friends, heated mine enemies, and what’s his reason? I am a Jew.', 'Shylock, <i>The Merchant of Venice</i> 3.1'))
  + note('The two are in different groups on the site and are still the closest pair.'),
  'Texts as on the site (EEBO-TCP transcriptions, modernized spelling).')

S('Lunney had linked Gerontus to Marlowe’s Jew in 2002',
  q('It was familiar to the audience from earlier plays, including the <i>Three Ladies</i>. The most notable instance there is that of the charitable Jew Gerontus', 'Ruth Lunney, on Barabas’s satire of the Christians')
  + note('The match shows likeness of speech. It does not show that Shakespeare read Wilson.'),
  'Ruth Lunney, <i>Marlowe and the Popular Tradition</i> (2002), p. 113.', 'quotes')

S('Hieronimo is the ancestor critics name for Hamlet',
  q('Philologus (the despairing Calvinist hero of <i>The Conflict of Conscience</i>) is supplanted by Faustus, Cambises (the appalling tyrant) by Macbeth, and Hieronymo (the avenger) by Hamlet.', 'Ruth Lunney')
  + note('Bowers (1940) set out the line of revenge plays that begins with Kyd’s <i>The Spanish Tragedy</i>.'),
  'Lunney, <i>Marlowe and the Popular Tradition</i>, p. 126.', 'quotes')

S('Hieronimo ranks 22nd of 2,111 earlier characters',
  '<div class="stack">' + img('fig-hamlet-rank-a.png', 'Rank chart for Hamlet, play-adjusted') + img('fig-hamlet-rank-b.png', 'Rank chart for Hamlet, unadjusted') + '</div>'
  + note('22nd (top 1.1%) in one comparison and 115th (top 5.5%) in the other. High, and not first.'),
  'Site: the same case study.')

S('Both speak of grief that outruns words',
  two(q('O eyes, no eyes but fountains fraught with tears,<br>O life, no life, but lively form of death:<br>O world, no world but mass of public wrongs.', 'Hieronimo, <i>The Spanish Tragedy</i> 3.2'),
      q('O what a rogue and peasant slave am I?<br>Is it not monstrous that this player here,<br>But in a fiction, in a dream of passion,<br>Could force his soul so to his whole conceit', 'Hamlet, <i>Hamlet</i> 2.2'))
  + note('Lunney’s word is “supplanted”: a replacement, with change. A high rank short of first fits that account.'),
  'Texts as on the site (EEBO-TCP transcriptions, modernized spelling; <i>Hamlet</i> from the First Folio).')

S('An earlier <i>Hamlet</i> play is lost',
  two(page('lib-freebury-5.jpg', 'Freebury-Jones, p. 5'), page('lib-knutson-33.jpg', 'Knutson, p. 33'))
  + note('The closest ancestor may be a play that cannot be compared.'),
  'Darren Freebury-Jones, “Kyd and Shakespeare: Authorship versus Influence”, p. 5. Roslyn L. Knutson, in <i>Lost Plays in Shakespeare’s England</i> (2014), p. 33.')

S('The site places Hamlet among the tavern railers, with the old Vices',
  fig('tab-hamlet-nearest.png', 'Hamlet’s five nearest earlier and later characters', 'Hamlet’s group is Tosspots and tavern railers. His nearest earlier characters include Planet of <i>Jack Drum’s Entertainment</i>, Will Summers, the fool of Nashe’s <i>Summer’s Last Will and Testament</i>, and the Clown of <i>Orlando Furioso</i>.'),
  'Site: the same case study, and the character page for Hamlet.')

S('Weimann described the same kinship in 1978',
  two(page('lib-weimann-130.jpg', 'Weimann, p. 130'), page('lib-weimann-150.jpg', 'Weimann, p. 150'))
  + note('A reading reached by study of stage tradition and a result reached by computation agree, and both stop short of calling Hamlet a Vice.'),
  'Weimann, <i>Shakespeare and the Popular Tradition in the Theater</i>, pp. 130 and 150.')

S('Hamlet is the closest earlier match for later malcontents',
  fig('fig-lineage.png', 'Lineage time line', 'Hamlet is Malevole’s closest earlier character in one comparison, and in the top 1% for Vindice in both. His later neighbours include Bosola, Flamineo, Iago and Lear.', 'side'),
  'Site: the same case study.')

S('Falstaff’s character has been argued over since 1777',
  two(page('lib-morgann-title.jpg', 'Title page of Morgann’s Essay, 1777'), page('lib-morgann-4.jpg', 'Morgann, p. 4')
      + note('“Cowardice <i>is not</i> the <i>Impression</i>, which the <i>whole</i> character of <i>Falstaff</i> is …”'), 'narrow-left'),
  'Maurice Morgann, <i>An Essay on the Dramatic Character of Sir John Falstaff</i> (1777), title page and p. 4.')

S('The catalogue describes a knight; the site groups him with clowns',
  two(page('lib-wr-falstaff.jpg', 'Catalogue entry for Falstaff') + note('Site group: Clowns, beggars and street sellers. It is the group Mouse belongs to.'),
      img('site-falstaff.png', 'Character page for Falstaff', 'shot')),
  'Wiggins and Richardson, vol. 3, p. 362, <i>1 Henry IV</i> (no. 1059). Site: character page for Falstaff.')

S('By speech his nearest earlier characters are clowns; by role they are old men and knights',
  '''<div class="lists"><div><h3>Nearest by speech</h3><p>Simplicity<br>Lance<br>Adam</p></div>
<div><h3>Nearest by role description</h3><p>old men<br>knights</p></div></div>'''
  + q('honour pricks me on yea, but how if honour prick me off when I come on? how then can honour set to a leg? no', 'Falstaff, <i>1 Henry IV</i> 5.1')
  + note('For 82% of characters, the ten nearest by speech and the ten nearest by role description have no one in common. A genealogy has to say whether it follows voice or role.'),
  'Site: Case studies, “Falstaff sounds like earlier clowns and is described like earlier knights” (tentative).')

S('Weimann traced Falstaff to the stage clown Tarlton',
  page('lib-weimann-191.jpg', 'Weimann, p. 191') + note('Theatre history and the comparison of speech point the same way.'),
  'Weimann, <i>Shakespeare and the Popular Tradition in the Theater</i>, p. 191.')

# ---------------------------------------------------------------- Part 7
S('The same method applies to any drama with speech prefixes',
  '<div class="prose"><p>Spanish Golden Age drama, French classical drama, Korean drama: in each, the printed text assigns every speech to a speaker.</p><p>The two questions carry over. How are types of voice distributed? Who came before whom?</p></div>')
S('In the novel, dialogue can be gathered by character',
  '<div class="prose"><p>Speech must first be assigned to speakers. This is the main preparatory work.</p><p>Once it is done, the characters of a century of novels can be placed and grouped in the same way.</p></div>')
S('Records of speech outside literature: trials, sermons, debates',
  '<div class="prose"><p>A historian can ask whether people of the same rank, region or trade speak alike.</p><p>The same ranking by date shows how a manner of speaking spreads.</p></div>')
S('What a new project needs',
  '<ol class="needs"><li>Transcribed texts.</li><li>Each passage assigned to a speaker or author.</li><li>Dates and other records to compare with.</li><li>A site or table that links every result back to the text.</li></ol>')

# ---------------------------------------------------------------- Part 8
S('Distribution: the clowns. Genealogy: Gerontus and Shylock',
  two(img('map-clowns.png', 'The Map showing only Clowns, beggars and street sellers'),
      q('But many of you Christians make no conscience to falsify your faith and break your day.', 'Gerontus, 1581')
      + q('He hath disgraced me, and hindered me half a million … and what’s his reason? I am a Jew.', 'Shylock, 1596'))
  + note('A comparison of 6,466 parts led to one group and to two speeches. The speeches still have to be read.'))

S('Limits of the evidence',
  '<div class="prose"><p>The comparison measures likeness of speech.</p><p>It covers surviving plays, one edition of each, and parts of 150 words or more.</p><p>It cannot show who read or saw what.</p></div>')

S('Address and sources',
  '''<div class="sources"><p class="addr">hkim1596.github.io/early-modern-drama-character-clustering<br>github.com/hkim1596/early-modern-drama-character-clustering</p>
<p>Arefin, Vimieiro, Riveros, Craig and Moscato, <i>PLoS ONE</i> 9 (2014). Bevington, <i>From Mankind to Marlowe</i> (1962). Burrows, <i>Computers and the Humanities</i> 37 (2003). Doran, <i>Endeavors of Art</i> (1954). Freebury-Jones, “Kyd and Shakespeare: Authorship versus Influence”. Lunney, <i>Marlowe and the Popular Tradition</i> (2002). McInnis and Steggle, eds., <i>Lost Plays in Shakespeare’s England</i> (2014). Morgann, <i>An Essay on the Dramatic Character of Sir John Falstaff</i> (1777). Salingar, <i>Shakespeare and the Traditions of Comedy</i> (1974). Weimann, <i>Shakespeare and the Popular Tradition in the Theater</i> (1978). Wiggins and Richardson, <i>British Drama 1533–1642: A Catalogue</i>, vol. 3 (2013).</p>
<p>Play texts: EEBO-TCP. Records: Wiggins and Richardson; DEEP.</p><p>Heejin Kim, Kyungpook National University</p></div>''')

# ---------------------------------------------------------------- page
parts = []
n = len(slides)
for i, (title, body, cite, cls) in enumerate(slides, 1):
    head = f'<h2>{title}</h2>' if title else ''
    parts.append(f'''<section class="slide {cls}" id="s{i}" aria-label="Slide {i} of {n}">
{head}
<div class="body">{body}</div>
<footer class="foot"><span class="cite">{cite}</span><span class="num">{i}</span></footer>
</section>''')

doc = f'''<!doctype html>
<html lang="en"><head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{EN}</title>
<meta name="description" content="Slides: {EN}. Heejin Kim, Kyungpook National University.">
<link rel="stylesheet" href="deck.css">
</head><body>
<!-- Generated by code/talk_character_types/build.py. Edit there, not here. -->
<nav class="bar" aria-label="Slide controls">
<a href="../../index.html">Site home</a>
<button type="button" id="prev" aria-label="Previous slide">Previous</button>
<span id="pos" aria-live="polite"></span>
<button type="button" id="next" aria-label="Next slide">Next</button>
<button type="button" id="all">All slides</button>
<button type="button" id="print">Print</button>
</nav>
<main id="deck">
{chr(10).join(parts)}
</main>
<script src="deck.js"></script>
</body></html>
'''
with open(OUT, 'w', encoding='utf-8') as f:
    f.write(doc)
print('slides:', n)
