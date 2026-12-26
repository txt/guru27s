# The models in plugins.py, driver by driver

`core.py` knows one shape of model. Drivers nudge a goal up or down,
either by multiplying it (lin) or by bending the power on the model's
size (exp):

    goal  = a * size^(b + .01 * sum(exp nudges)) * product(1 + lin nudges)
    nudge = slope * (rating - pivot)

Every slope, and a and b, is a range, not a number; each run draws them
afresh. So a driver's note below says which way it pushes, and how hard
it might, never how hard it does.

This file has, for each model in `plugins.py`, a short note on each of
its drivers. To check any line: `./tui.py -model M`, pin the driver,
and watch the goals move.

## coc

Three published models over one set of drivers: COCOMO-II for effort
and COQUALMO for defects (Boehm et al., "Software Cost Estimation with
COCOMO II", 2000), and Madachy's risk heuristics. Ratings are 1 (very
low), 2 (low), 3 (nominal), 4 (high), 5 (very high), 6 (extra high);
not every driver has all six.

### Scale factors: they bend the power on kloc

    name   what it is                 lowest rating       highest rating
    -----  -------------------------  ------------------  -----------------
    prec   precedentedness: have we   1: never            6: many times
           built this kind of thing
           before?
    flex   development flexibility:   1: rigorous, no     6: only general
           how fixed are the          leeway              goals
           requirements and process?
    resl   architecture and risk      1: few interfaces,  6: all settled
           resolution: how much is    few risks settled
           settled before coding?
    team   team cohesion, across all  1: very difficult   6: seamless
           stakeholders               interactions
    pmat   process maturity           1: CMM level 1      6: CMM level 5

- Effort: slope -1.5 to -1, pivot 6. At 6 a factor adds nothing; each
  step below adds 1 to 1.5 hundredths to the power. Small numbers, big
  effect: five factors at nominal add about .19, which on 100 kloc
  more than doubles the effort.
- Defects: more of any (but flex) means fewer defects put in. flex has
  no say here.

### Effort multipliers where more means more effort

    name   what it is                 lowest rating       highest rating
    -----  -------------------------  ------------------  -----------------
    rely   required reliability       1: a failure is a   5: a failure
                                      slight nuisance     risks lives
    docu   documentation, against     1: many needs not   5: far more than
           what the life cycle needs  covered             needed
    data   size of the test           2: small            5: huge
           database, per line of
           code
    pvol   platform volatility: how   2: a major change   5: a major change
           often the platform under   a year              every 2 weeks
           us changes
    time   execution time             3: half or less     6: 95%
           constraint: share of the
           CPU we must fit in
    stor   main storage constraint:   3: half or less     6: 95%
           share of the memory we
           must fit in
    cplx   product complexity         1: simple reads     6: hard real
                                      and writes          time, tight
                                                          performance
    ruse   required reusability: how  2: not at all       6: across product
           widely must this be                            lines
           reused?

- Effort: slope .073 to .21, pivot 3. So a step up costs 7% to 21% more.
- Defects: data, pvol, time, stor, cplx and ruse put more defects in.
  rely and docu go the other way: they cost effort but cut defects,
  which is the trade behind the "reduce quality" change.

### Effort multipliers where more means less effort

    name   what it is                 lowest rating       highest rating
    -----  -------------------------  ------------------  -----------------
    acap   analyst capability         1: bottom 15%       5: top 10%
    pcap   programmer capability      1: bottom 15%       5: top 10%
    pcon   personnel continuity:      1: half leave each  5: 3% leave
           staff turnover             year
    apex   experience with this kind  1: 2 months         5: 6 years
           of application
    plex   experience with this       1: 2 months         5: 6 years
           platform
    ltex   experience with the        1: 2 months         5: 6 years
           language and tools
    tool   use of software tools      1: edit, code,      5: integrated
                                      debug               with the whole
                                                          life cycle
    sced   schedule: time allowed,    1: 75% (a rush)     5: 160% (relaxed)
           against the nominal
           estimate
    site   multi-site development:    1: phone and mail   6: one place, or
           how well sites can talk                        rich live links

- Effort: slope -.187 to -.078, pivot 3. So a step up saves 8% to 19%.
- Defects: more of any means fewer put in (pcap: in design and code
  only).
- acap and pcap are the strongest pair here, which is why "improve
  personnel" does so well in every report.

### Defect removers

    name   what it is                 lowest rating       highest rating
    -----  -------------------------  ------------------  -----------------
    aa     automated analysis         1: compiler syntax  6: formal
                                      checks              verification,
                                                          model checking
    etat   execution-based testing    1: none             6: test oracles,
           and tools                                      assertions,
                                                          model-based tests
    pr     peer reviews               1: none             6: formal roles,
                                                          checklists, root
                                                          cause analysis

- Effort: none. That is a gap: the model lets you test more for free.
- Defects: each takes out a share of what was put in. The share is
  slope * (rating - 1); slope up to .14 (requirements), .156 (design),
  .176 (code). At 1 a remover takes out nothing.

### Size

    name   what it is                  range
    -----  --------------------------  ------------------------------------
    kloc   thousands of new lines of   2 to 2000
           code
    scale  the percent of that kloc    10 to 100; 100 unless a change says
           we build                    so

- Defects per phase start at 10 (requirements), 20 (design) and 30
  (code) per kloc, before any nudge.
- scale is not in COCOMO. It is there so that "build half of it" is a
  rating like any other.

### Risk: ratings that are bad together

    when this           meets any of these
    ------------------  -------------------------------------------------
    sced low (a rush)   high rely, cplx, time, pvol; low tool, acap,
                        apex, pcap, plex, ltex, pmat
    rely high           low acap, pcap, pmat
    cplx high           low acap, pcap, tool
    time high           low acap, pcap, tool
    stor high           low acap, pcap
    ruse high           low apex, ltex
    pvol high           low plex
    tool low            low acap, pcap, pmat
    pmat low            low acap
    pmat high           low pcap
    ltex low            low pcap
    team low            low apex, sced, site

A pair scores nothing until its two ratings are far enough apart; then
each further step doubles the score. Risk needs no tunings: it reads
the ratings only. A rushed schedule is in 12 of the 34 pairs.

### Where this coc departs from the book

- The book gives a table of multipliers per driver. Here each table is
  a straight line through nominal, with a slope range wide enough to
  hold it.
- sced here keeps saving effort as the schedule relaxes. In the book,
  relaxing past nominal saves nothing.
- a and b are tied (b falls from 1.1 to .85 as a rises from 2.3 to
  9.18). At nominal and 100 kloc that gives about 1,150 person-months;
  the book's a = 2.94, b = .91 gives 465.
- The defect slope ranges are from a 2019 version of this code, and
  differ from equations 7 and 8 of the 2009 paper.

## agile

Invented for this lesson; calibrated on no data. The drivers are
things agile teams argue about; the directions come from the sources
named below; the slope ranges are guesses. Use it to compare changes,
not to quote numbers. Ratings are 1 (very low) to 5 (very high); 3 is
nominal, and changes nothing.

### Drivers that bend the power up: they hurt more as the job grows

    name   what it is; 1 to 5          why it acts so
    -----  --------------------------  ------------------------------------
    debt   technical debt left in. 1:  debt is paid with interest on every
           paid off as found. 5:       later change (Cunningham, 1992).
           shortcuts everywhere        Also adds defects
    crowd  people on the team. 1: a    who must talk to whom grows as
           handful. 5: dozens          n(n-1)/2 (Brooks, 1975)
    batch  how much ships at once. 1:  big batches delay feedback, and
           each change alone. 5: big   merges get harder with size
           releases                    (Reinertsen, 2009). Also adds
                                       defects

Slope .5 to 2, pivot 3: each step above nominal adds up to 2
hundredths to the power.

### Drivers that bend the power down

    name   what it is; 1 to 5          why it acts so
    -----  --------------------------  ------------------------------------
    refac  refactoring as you go. 1:   keeps the cost of the next change
           never. 5: with every story  flat. Also cuts defects
    ci     continuous integration. 1:  clashes are found while they are
           merge at the end. 5: every  small. Also cuts defects
           commit built and tested
    arch   how modular the design is.  people can work without waiting on
           1: one tangle. 5: parts     each other (Parnas, 1972)
           change and ship alone

Slope -2 to -.5, pivot 3.

### Drivers that multiply effort up

    name   what it is; 1 to 5          why it acts so
    -----  --------------------------  ------------------------------------
    churn  requirements that change    rework. Also adds defects
           mid-flight. 1: fixed. 5:
           reversed weekly
    wip    work in progress at once.   time lost switching between tasks
           1: one thing each. 5:       (Weinberg, 1992). Also adds defects
           several each
    deps   waits on other teams. 1:    work sits in queues. Also adds
           none. 5: most stories       defects
           blocked
    sprd   sites the team is spread    spread work takes longer to settle
           over. 1: one room. 5: many  (Herbsleb and Mockus, 2003)
           time zones
    dod    how strict "done" is. 1:    costs now. Cuts defects
           it compiles. 5: tested,
           reviewed, deployed
    pair   pair programming. 1:        about 15% more effort for fewer
           never. 5: always            defects (Cockburn and Williams,
                                       2000). Cuts defects
    tdd    tests written first. 1:     15 to 35% more time for 40 to 90%
           never. 5: always            fewer defects (Nagappan et al.,
                                       2008). Removes defects
    revu   code review. 1: none. 5:    costs reviewer time. Removes defects
           every change

Slope .05 to .2, pivot 3. dod, pair, tdd and revu are the model's
trades: effort up, defects down.

### Drivers that multiply effort down

    name   what it is; 1 to 5          why it acts so
    -----  --------------------------  ------------------------------------
    skill  how able, and how broad,    as acap and pcap in coc. Cuts
           the people are. 1: new,     defects
           narrow. 5: expert, cover
           for each other
    stay   how long the team has been  as pcon in coc. Cuts defects
           one team. 1: formed this
           month. 5: years
    po     product owner at hand. 1:   fewer wrong guesses built. Cuts
           answers in weeks. 5: sits   defects
           with the team
    auto   automated tests. 1: all by  no manual regression runs. Removes
           hand. 5: full suite on      defects
           every build
    rush   pressure to ship. 1: none.  corners cut: less effort now, more
           5: crunch                   defects, more risk

Slope -.18 to -.06, pivot 3. rush is the reverse trade: effort down,
defects up.

### Size

    name    what it is                  range
    ------  --------------------------  -----------------------------------
    points  story points to build       50 to 2000
    scale   the percent of those        10 to 100; 100 unless a change says
            points we build             so

- Effort is in person-days: a is 1 to 3 days a point, and b falls from
  1.1 to .95 as a rises.
- Defects start at .2 to .6 per point, before any nudge. Adders have
  slope .05 to .25; cutters -.2 to -.05; removers (tdd, revu, auto)
  take out up to 15% a step above 1.

### Risk: ratings that are bad together

    when this           meets any of these
    ------------------  -------------------------------------------------
    rush high           auto low; dod low
    debt high           refac low
    churn high          po low; batch high
    crowd high          ci low; arch low
    batch high          auto low
    wip high            stay low
    deps high           sprd high
    skill low           pair low

### What this model cannot see

- Value. The case for agile is that useful things arrive sooner. Here
  there are only costs, so a move that ships value early scores no
  better than one that does not.
- Overlap. ci, auto and tdd lean on each other, and the model counts
  each as if it stood alone.
- The numbers. Crunch saves about 60% of effort here, and xp costs
  about 25% more; both come from the guessed slopes.

## ai

Software built with AI help. Invented for this lesson; calibrated on
no data. Size, effort and ratings are as in agile. The one idea: AI
makes writing cheap, so the work moves to saying what is wanted, to
checking what came back, and to redoing what was wrong.

### The driver no one agrees on

    name    what it is; 1 to 5          why it acts so
    ------  --------------------------  -----------------------------------
    use     share of the code that AI   one trial had a task done 56%
            writes. 1: none. 5: nearly  faster with AI help (Peng et al.,
            all                         2023); another had experienced
                                        developers 19% slower on their own
                                        code, while sure they were faster
                                        (METR, 2025)

- Effort: slope -.25 to .1, pivot 3. The range spans zero on purpose:
  in about 7 runs of 10 more use is faster; in the rest it is slower.
- Defects: adds. That is a guess; the evidence is thin both ways.

### Checking, and redoing

    name    what it is; 1 to 5          why it acts so
    ------  --------------------------  -----------------------------------
    revM    review by people. 1: a      reading is now the slow step: it
            rubber stamp. 5: every      multiplies effort up. Removes
            line read and understood    defects
    revA    review by machines:         its cost does not grow with the
            linters, type checks,       job, and it clears the way for
            scanners, AI reviewers. 1:  people: it bends the power down.
            none. 5: all, on every      Removes defects
            change
    rework  how much of what the AI     every round is paid for again: it
            makes is sent back. 1:      multiplies effort up. Each fix can
            right first time. 5: most   break something else: adds defects
            of it, several rounds

- revM and revA remove defects alike in the model (up to 15% a step
  above 1); they differ in what they cost. So a team with little of
  either is told to automate review first; a team that already has
  revA (the agents project) is told to add people. Both follow from
  the guessed slopes.
- rework is set by hand here. In life it is a result (of spec, llm,
  novel) as much as a choice.

### Drivers that bend the power up

    name    what it is; 1 to 5          why it acts so
    ------  --------------------------  -----------------------------------
    auton   how long the AI works       every unwatched step is a
            before a person looks. 1:   person-hour saved; but a wrong step
            it suggests a line. 5:      is built on by the next, so errors
            agents work for hours, and  compound with the length of the
            merge                       job. Also adds defects
    bloat   how much generated code is  code is now cheap to make, and as
            kept. 1: only what is       dear as ever to own: each later
            needed. 5: all that is      change must read it. Also adds
            offered                     defects

Slope .5 to 2, pivot 3. auton is in the model twice: it also
multiplies effort down (slope -.2 to -.05). So small jobs gain from
autonomy, and large ones may lose.

### Drivers that bend the power down

    name    what it is; 1 to 5          why it acts so
    ------  --------------------------  -----------------------------------
    ctx     how much of what matters    an AI that cannot see the rest
            the AI can see. 1: one      guesses at it; the bigger the
            file. 5: the code, its      system, the more is unseen. Also
            documents, its conventions  cuts defects
    tests   tests that can judge what   tests let an AI find its own errors
            the AI wrote. 1: none. 5:   before they compound. Also removes
            fast, thorough, trusted     defects
    mods    how modular the code is.    a task that fits in one part fits
            1: one tangle. 5: small     in what the AI can see. Also cuts
            parts with clear edges      defects

Slope -2 to -.5, pivot 3. revA (above) is in this group too.

### Drivers that multiply effort up

    name    what it is; 1 to 5          why it acts so
    ------  --------------------------  -----------------------------------
    novel   how new the work is to the  models are best where examples are
            model. 1: seen a million    many. Also adds defects
            times. 5: new methods,
            rare tools
    rules   rules on how AI may be      approvals and records take time
            used. 1: none. 5: audited,
            safety critical
    drift   how fast models and tools   as pvol in coc: habits and prompts
            change under the team. 1:   must be relearned. Also adds
            fixed for years. 5: new     defects
            each month
    guard   limits on what the AI may   set-up and friction. No say on
            touch: sandboxes,           defects; it is there for the risk
            permissions. 1: none. 5:
            strict, on every run

Slope .05 to .2, pivot 3. revM and rework (above) are in this group
too.

### Drivers that multiply effort down

    name    what it is; 1 to 5          why it acts so
    ------  --------------------------  -----------------------------------
    llm     how able the model is. 1:   better output, fewer retries. Cuts
            completes a line. 5:        defects
            plans, and uses tools
    spec    how exact the asks are. 1:  the AI builds what was said, not
            one-line wishes. 5:         what was meant. Cuts defects
            examples, limits, tests to
            pass
    skill   how able the people are.    someone must judge what comes back.
            1: cannot tell right from   Cuts defects
            plausible. 5: expert
    fluen   practice at working with    as apex in coc. Cuts defects
            AI. 1: first week. 5:
            years, with shared habits

Slope -.18 to -.06, pivot 3.

### Size

    name    what it is                  range
    ------  --------------------------  -----------------------------------
    points  story points to build       50 to 2000
    scale   the percent of those        10 to 100; 100 unless a change says
            points we build             so

Effort and defects start as in agile: 1 to 3 person-days a point;
.2 to .6 defects a point.

### Risk: ratings that are bad together

    when this           meets any of these
    ------------------  -------------------------------------------------
    auton high          tests low; guard low; revM low; revA low; spec
                        low
    use high            skill low; revM low; ctx low; novel high
    rework high         revM low; tests low
    bloat high          revM low
    rules high          guard low
    drift high          fluen low

### What this model cannot see

- The price of the AI. Effort is person-days; tokens and licences
  are not counted.
- Time. If AI writes the code, do people still learn to judge it?
  skill is a fixed rating here.
- Cause. rework, revM and revA are separate dials; in life, good
  review is what turns hidden defects into rework.
- Value, as in agile: there are only costs.
- Its own age. What llm = 5 means changes every year.

The references above are from memory: check them before citing.
