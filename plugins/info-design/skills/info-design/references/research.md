# The research behind "show it, don't say it"

Read this when you need to justify a design choice, or when a rule seems to conflict with a request. Each finding states what was found, how strong it is, and what it means for the page. Findings marked *checked* were confirmed against the paper or the authors' own summary. The others come from abstracts or reviews.

## Pictures versus words

**Words plus pictures beat words alone, by a lot.** In 13 experiments, people who learned from words and graphics did much better on transfer tests than those who had words alone: median d = 1.35. Effects above 0.4 count as educationally important. *Checked.* (Mayer, "Research-Based Principles for Designing Multimedia Instruction", 2021/2023.)
→ The default is a picture for every claim, with words added to it. Never words with an optional picture.

**Put words on the picture, not beside or below it.** This is spatial contiguity: 9 of 9 tests, d = 0.82. It is strongest for readers new to the topic and for complex material. *Checked.* (Mayer.)
→ Use direct labels and annotations at the point. Avoid captions that explain a chart from below, and legends the eye must shuttle to.

**Cut extraneous material** (coherence: 18 of 19 tests, d = 0.86). **Highlight the essential material** (signaling: 26 of 28 tests, d = 0.70). *Checked.* (Mayer.)
→ Grey out everything but the point, and delete decoration.

**Pictures are remembered better than words** (the picture superiority effect). It is robust, but it shrinks when the pictures look alike, or when readers are told to picture the words. (Reviews: Paivio's dual coding; Oates & Reder.)
→ Make pictures distinct from one another. Don't draw six identical cards.

**There is no fixed "visual learner" type.** Matching teaching to a stated learning style does not improve learning (Pashler, McDaniel, Rohrer & Bjork, 2008). Pictures help almost everyone.
→ Design visuals-first for everyone, and keep the exact numbers one step away for people who want them.

## What makes a chart understood and remembered

**The title carries the message.** Eye tracking shows people spend the most time on text, above all the title. Titles that state the takeaway in plain words led to better descriptions of the chart's message. Pictograms didn't distract, and they helped recall when used well. Saying the message twice (in the title and in the picture) helped. (Borkin et al., "Beyond Memorability", IEEE TVCG 2015. 393 visualizations, 33 eye-tracked viewers.) *Checked against the abstract and the MIT summary.*
→ The title is the takeaway sentence. Pair numbers with their pictures.

**People remember the title's message even over the data.** When a title slanted the message, recall followed the title more often than the chart. Most viewers still rated the chart as impartial. (Kong, Liu & Karahalios, CHI 2018 and CHI 2019.)
→ Titles are powerful, so keep them true to the data. Never let the headline say more than the picture shows.

**Focus beats declutter.** Decluttering alone made charts look more professional, but people were "just as likely to miss the point". Adding focus (one highlight color plus an explanatory headline) made viewers about 2.5 times more likely to write down the main conclusion, and to redraw the trend better. A few readers distrusted focused charts as pushing an agenda. Use at most two colors, ideally one. (Ajani, Lee, Xiong, Nussbaumer Knaflic, Kemper & Franconeri, IEEE TVCG 2021. Small study, 24 people.) *Checked against the Kellogg write-up.*
→ Highlight one thing in the accent color and grey the rest. A headline states what the highlight means.

**Readers prefer annotated charts to bare ones, but not redundant text.** Given versions from bare to heavily annotated, readers most often preferred the most annotated one. The study's guideline: "Rather than aiming for maximally minimalist design, annotate charts with relevant text." Readers disliked text that only repeated what the chart showed, and wanted text that added context. These are preferences, not measured comprehension. (Stokes, Setlur, Cogley, Satyanarayan & Hearst, IEEE VIS 2022; Stokes & Hearst, "Why More Text is (Often) Better".) *Checked.*
→ Annotations explain *why* and *so what* at the point they refer to. Don't restate values the picture already shows.

## Pictographs and icons

**ISOTYPE-style repeated icons don't cost speed, and they help memory.** Real icons gave a mild improvement in long-term memory for the data. Splitting a bar into a stack of items helped short-term recall, with no benefit past about 4 or 5 segments. Superfluous background images cut short-term retention by 40% and slowed finding information sharply. Viewers preferred ISOTYPE charts. (Haroz, Kosara & Franconeri, CHI 2015. 5 experiments, 132+ participants.) *Checked against the authors' project summary.*
→ Repeat icons of the counted thing and group them in fives. Never put pictures behind data.

**Recognizable objects make visualizations memorable.** The strongest predictor of at-a-glance memorability was pictograms or photos of human-recognizable objects. (Borkin et al., "What Makes a Visualization Memorable?", InfoVis 2013.)

**Embellishment helps long-term recall only when it relates to the data.** Embellished charts were read as accurately as plain ones and recalled better 2 to 3 weeks later. Small study: 20 people. (Bateman et al., CHI 2010.) Follow-ups found that data-relevant imagery helped recall of the topic, and unrelated imagery hurt it.
→ An icon must *be* the data or name it. Never use one as ornament.

## Specific pictures

**Icon arrays for risk.** Icon arrays (for example, 100 figures with the affected ones filled in) improved accuracy for low- and high-numeracy readers alike, and largely removed "denominator neglect" (ignoring the "out of how many"). (Galesic, Garcia-Retamero & Gigerenzer, Health Psychology 2009; Garcia-Retamero & Galesic, AJPH 2009.) Grouped arrays (affected figures together) read more easily than scattered ones. Scattered arrays make risk feel larger. (JDM 2022.)
→ Show "N in M" as figures, grouped. Compare two risks with two arrays of the same size.

**Concrete scales.** Unfamiliar units and extreme magnitudes become graspable when re-expressed in familiar objects. This is a design framework, not an effect size. (Chevalier, Vuillemot & Gali, InfoVis 2013. Northwestern's re-expression work, CHI 2018.)
→ "4,000 MWh ≈ 400 homes for a year." Place the familiar thing next to the number.

**Area perception.** People underestimate area differences between circles. Some evidence says the eye reads disc size closer to radius than to area. (Flannery; Raidvee et al. 2020.)
→ Scale by true area to stay honest, and always print the values and the "N×" ratio on the picture, so nobody has to judge area alone.

**Accuracy of encodings.** Position along a common scale is read most accurately, then length, then angle and slope, then area, then color intensity. (Cleveland & McGill 1984. Replicated by Heer & Bostock 2010, though individuals vary: Davis et al. 2022.)
→ Use bars and lines for precise comparisons, and waffles, icons, and area for gist and memory, with numbers printed alongside.

**Glanceable formats.** For quick comparisons at small sizes, bar and donut charts were read in about 0.2 s. Radial bars took about 1.5 s. (Blascheck et al., InfoVis 2018. Replicated with older adults in 2024.)
→ Avoid radial bars and gauges for glance reading.

**Narrative structure.** Annotated charts, partitioned posters, and comic-strip sequences are established genres. Highlighting, ordering, and messaging are the tactics that guide a reader. (Segel & Heer, InfoVis 2010.) Data comics improved understanding and recall over infographics and illustrated text, and readers found them more engaging. (Wang et al., CHI 2019.)
→ Number the sections in reading order, and let each one make one claim.

**Visual metaphors shape reasoning.** When the question's wording matched the picture's metaphor (containment matching a treemap, levels matching a tree), people answered faster and more accurately. (Ziemkiewicz & Kosara, InfoVis 2008.)
→ Pick the picture whose shape matches the sentence. "Part of" calls for a whole being filled, "steps" for a path, and "bigger than" for sizes side by side.

## Information without numbers

**Decision tables are understood best.** Compared with decision trees, propositional rules and oblique rules, decision tables gave significantly better accuracy, speed and confidence when people answered questions about a rule set, and users preferred them. (Huysmans, Dejaeger, Mues, Vanthienen & Baesens, Decision Support Systems 51(1), 2011.)
→ Show a rule list people work with as a decision table: one column per condition.

**Euler diagrams beat Venn diagrams for set relations.** Venn diagrams must draw every possible overlap and use shading for empty ones; Euler diagrams draw only the overlaps that exist, using containment and position. Studies of syllogistic reasoning and set comprehension generally found Euler diagrams easier. (Kent visual-reasoning group; Sato & Mineshima and others, J. Logic, Language & Information.)
→ Show coverage as nested and overlapping regions, with only the overlaps that exist.

**Common region groups strongest.** Elements inside a shared boundary are seen as a group, even against proximity and similarity. (Palmer, Cognitive Psychology 1992.) Hue separates categories; position and length show order and amount. (Bertin, Semiology of Graphics, 1967.)
→ Group rules by drawing them inside their area; color for the outcome kind, position for where they apply.

## Sources

- Mayer, R. E. Research-based principles for designing multimedia instruction (Div. 2, APA, 2023) — unh.edu teaching hub PDF
- Borkin et al., Beyond Memorability, IEEE TVCG 2015 — vcg.seas.harvard.edu; MIT News, 2015-11-05
- Borkin et al., What Makes a Visualization Memorable?, InfoVis 2013
- Kong, Liu & Karahalios, Frames and Slants in Titles of Visualizations, CHI 2018; Trust and Recall... Misalignment, CHI 2019
- Ajani et al., Declutter and Focus, IEEE TVCG 2021 — Kellogg Insight summary
- Stokes et al., Striking a Balance, IEEE VIS 2022 — vis.mit.edu/pubs/vis-text-balance; Stokes & Hearst, Why More Text is (Often) Better, VIS 2022 workshop (arXiv 2209.10789)
- Haroz, Kosara & Franconeri, ISOTYPE Visualization, CHI 2015 — steveharoz.com/research/isotype
- Bateman et al., Useful Junk?, CHI 2010
- Galesic, Garcia-Retamero & Gigerenzer, Using icon arrays to communicate medical risks, Health Psychology 2009
- Chevalier, Vuillemot & Gali, Using Concrete Scales, InfoVis 2013
- Huysmans et al., An empirical evaluation of the comprehensibility of decision table, tree and rule based predictive models, Decision Support Systems 2011 — eprints.soton.ac.uk/169001
- Euler vs. Venn comprehension — cs.kent.ac.uk/pubs/2012/3252; J. Logic, Language & Information 2021 (doi 10.1007/s10849-021-09331-0)
- Wang et al., Comparing Effectiveness and Engagement of Data Comics and Infographics, CHI 2019
- Palmer, Common region: a new principle of perceptual grouping, Cognitive Psychology 1992
- Bertin, Semiology of Graphics, 1967
- Cleveland & McGill, Graphical Perception, JASA 1984
- Blascheck et al., Glanceable Visualization, InfoVis 2018
- Segel & Heer, Narrative Visualization, InfoVis 2010
- Wang et al., Comparing Effectiveness and Engagement of Data Comics and Infographics, CHI 2019
- Ziemkiewicz & Kosara, The Shaping of Information by Visual Metaphors, InfoVis 2008
- Pashler et al., Learning Styles: Concepts and Evidence, Psych. Science in the Public Interest 2008
