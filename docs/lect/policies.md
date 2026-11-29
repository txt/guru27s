[Home](../../README.md) · [Schedule](../../README.md#schedule) · [Project](project.md) · [Policies](policies.md)

# Course Policies

| About | Notes |
|------:|-----|
|What   | guru: software engineering for AI-assisted development |
|Term   | 2027 Spring Term |
|Subject / Catalog Nbr / Section | CSC 491, Section 014 (9808) — undergraduate <br> CSC 591, Section 014 (9812) — graduate |
|When   | Tu 4:30PM - 7:15PM, Jan 12 – Apr 27, 2027 |
|Where  | 02211 Textiles Complex |
|Who    | Lecturer: [Prof Tim Menzies](http://timm.fyi), <timm@ieee.org> |
|Office hours | By appointment |
|Course website | [https://github.com/txt/guru27s](https://github.com/txt/guru27s) |
|Credit hours | 3 |
|Textbook | None |
|Auditing | Not permitted |

The two section numbers are one class, meeting together. CSC 591 students also write a literature-based essay and have a different
project weight.

## Course Description

Code generation is now cheap and checking it is not. This course is about
the half of software engineering that did not get cheaper: deciding what a
system should do, and knowing whether it does it.

Students work in teams of three to extend a supplied data-mining system.
They build batch and terminal workflows, design configuration contracts,
evaluate their tool on real data, and exchange it with other teams. Each
exchange tests whether a new user can discover an operation, avoid mistakes,
replay a result, and run the tool in another environment. Teams use these
observations to guide and test a redesign.

The [course schedule](../../README.md#schedule) may change with appropriate
notification to students.

## Student Learning Outcomes

Upon completion of this course, students will be able to:

1. Analyze an observed computing problem and turn it into a requirement
   with a baseline, a test, and a criterion for success.
2. Design, implement, and evaluate a computing-based solution whose batch
   and interactive interfaces share a core, validate configuration choices,
   and produce reproducible runs on a second supported environment.
3. Communicate a workflow and its results so another team can use it unaided,
   interpret the outcome, and report a reproducible failure.
4. Make informed professional judgments about data provenance, train/test
   separation, and the verification and disclosure of AI-assisted work.
5. Function effectively as a member of a team by rotating handoff roles,
   giving actionable feedback, and acting on a recipient's evidence.
6. Apply computing fundamentals to trace and evaluate a tree, ensemble, or
   active-learning workflow, and use tests to check its implementation.
7. **CSC 591 only.** Survey and critique current software engineering
   methods against the research literature in a written essay.

### Mapping to NC State CSC Student Outcomes

The [department's undergraduate student outcomes](https://csc.ncsu.edu/academics/objectives-and-outcomes/)
(SO1–SO6) provide the program mapping for CSC 491. Students in both sections
carry out the shared project. The CSC 591 essay is assessed separately.

| CSC outcome | Course outcomes | Assessed by |
|---|---|---|
| SO1 Analyze a complex computing problem | 1, 6 | P3 test oracles, midterm |
| SO2 Design, implement, and evaluate a solution | 2, 6 | P4 prototype, P6 configuration, P7 portability, P10 redesign |
| SO3 Communicate effectively in professional contexts | 3 | P5 and P9 handoffs, P8 results |
| SO4 Make informed professional judgments | 4 | Project data and AI-use record, exam question |
| SO5 Function effectively on a team | 5 | Recorded roles and feedback from P5, P7, and P9 |
| SO6 Apply CS theory and software development fundamentals | 1, 2, 6 | P1 port, P3 tests, quizzes and exams |

See [the project brief](project.md) for submission evidence and
[exchange cards](exchanges.md) for the assessment rubric.

## Student Performance Assessment

The project is done in **teams of three**. Quizzes, exams and the 591
essay are individual work.

Graded on in-class quizzes, a project, a mid-term and a final exam.
591 students also write an essay. The final exam is worth exactly twice
the mid-term. See the [course schedule](../../README.md#schedule) for exam and submission dates.
Monthly project deliverables are assessed in a [live tutor demo](exchanges.md#graded-demo-with-your-tutor), beginning with a three-minute team video showing all required items.

The January 12 and 19 quizzes are completion-only and can be done in class
from the guided demo. No installation, coding assignment, team commitment,
or project submission is required before the January 25 census.

**CSC 491 (undergraduate) — total 100 marks:**

| Marks | Component |
|------:|-----------|
| 13 | In-class quizzes: 1 mark each, one per class, no quiz on mid-term night |
| 33 | Project (P1–P10), graded across the semester |
| 18 | Mid-term exam |
| 36 | Final exam |

**CSC 591 (graduate) — total 100 marks:**

| Marks | Component |
|------:|-----------|
| 13 | In-class quizzes: 1 mark each, one per class, no quiz on mid-term night |
| 21 | Project (P1–P10), graded across the semester |
| 12 | Essay (see below) |
| 18 | Mid-term exam |
| 36 | Final exam |

### Essay (591 students only)

One essay per person — not per team. Topic: specific software engineering
methods and practices in the age of LLMs. Name the methods, say what
changed and what did not, and argue it from the literature rather than
from opinion.

- Eight pages maximum, **including** references.
- ACM journal format: `\documentclass[acmsmall]{acmart}`. PDF to Moodle.
- References are extensive and load-bearing. A claim about what LLMs
  changed needs a citation or a measurement, not an assertion.
- The marks are for the argument and its evidence, not for length.

### Voiding a component to bet on the final

If the project or the mid-term went badly, you may transfer those marks
onto the final exam instead of repeating the work.

**How it works.** You declare, in writing, that your project mark and/or
your mid-term mark is void. A voided component is then worth 0 marks to
you, and its marks are added to the value of the final exam. The course
still totals 100.

For a 491 student, whose final is normally worth 36:

| You void | Final exam becomes worth | Everything else |
|----------|-------------------------:|-----------------|
| nothing | 36 | quizzes 13, project 33, mid-term 18 |
| the mid-term | 54 | quizzes 13, project 33, mid-term 0 |
| the project | 69 | quizzes 13, project 0, mid-term 18 |
| both | 87 | quizzes 13, project 0, mid-term 0 |

591 students work the same way, using their own numbers from the table
above: a voided project moves 21 marks onto the final, a voided mid-term
moves 18.

**Rules.**

- Declare it in writing to <timm@ieee.org> by the last class, Apr 27.
- It is irreversible. Once a component is void, its original mark is gone
  even if the final goes worse than it did.
- Quizzes and the 591 essay cannot be voided.
- This replaces any other make-up work. There is no extra assignment.

**Attendance and participation:** Classes are in person. Quizzes happen in
class and are the attendance mechanism. Projects are team submissions; all
team members are expected to contribute, and members may be graded
individually where contributions are unequal. Absences are handled under NCSU
REG 02.20.03 (Attendance Regulations).

**Late work:** Late submissions lose one mark per day late (weekends count
as one day).

**Grading scale:**

    A+ (97-100),  A (93-96),   A- (90-92)
    B+ (87-89),   B (83-86),   B- (80-82)
    C+ (77-79),   C (73-76),   C- (70-72)
    D+ (67-69),   D (63-66),   D- (60-62)
    F  (below 60)

## Additional Required Cost-Bearing Course Materials

This course engages diverse scholarly perspectives to develop critical
thinking, analysis, and debate; inclusion of a reading does not imply
endorsement.

There is no required textbook and there are no course-related fees.

A laptop computer is required in each lecture. NC State University Libraries
offers Technology Lending, where many devices are available to borrow for a
7-day period, and computer labs are available in various locations around
campus for student use.

## Communication

- For private queries, use <timm@ieee.org>.
- For most queries, use the class chat server. It is each student's
  responsibility to join; all class communication from staff to students
  will be via that server.
- Expect a response within two business days (i.e. not over the weekend).
  Messages sent outside office hours need not be answered until the next
  working day.
- Always include a descriptive, specific but concise subject, your course
  number and section, and adequate context. Use your NC State email account.
- Any temporary change in course modality due to unforeseen circumstances
  will be announced via both Moodle and the class chat server.
- Remember: all your posts here are public. Always be professional and polite.

## Academic Integrity

Students are expected to do their own work on quizzes and exams. For the
project and the essay, use of AI assistants and other tools is permitted
and encouraged, but all submitted work must disclose what tools were used
and how, and students must be able to explain everything they submit.

Students are bound by the Pack Pledge: "I have neither given nor received
unauthorized aid on this test or assignment."

Violations of academic integrity will be handled in accordance with the
Student Discipline Procedures (NCSU REG 11.35.02).

## Accommodations

Reasonable accommodations will be made for students with verifiable
disabilities. To take advantage of available accommodations, students must
register with the NC State University Disability Resource Office. For more
information on NC State's policy on working with students with disabilities,
please see the Academic Accommodations for Students with Disabilities
Regulation (NCSU REG 02.20.01).

## Student Mental Health

As a student, you may experience a range of personal issues that can impede
learning. The Counseling Center at NC State offers confidential mental health
services for full-time NC State students, including same-day emergency
services. A full overview of campus wellness resources can be found on the
[WolfPack Wellness website](https://wellness.ncsu.edu). Please do not hesitate
to get connected early for the support you need to be successful.

## Digital Course Components and Recording

Course materials and student work live in public GitHub repositories and the
class chat server. Students may be required to disclose personally identifiable
information to other students in the course, via digital tools, where relevant
to the course. All students are expected to respect the privacy of each other
by not sharing or using such information outside the scope of the course.

Lectures may be recorded. Unauthorized audio or video recordings and
photographs of class lectures or discussions are prohibited; unauthorized
recording and distribution may violate federal privacy laws (FERPA),
copyright laws, and the university's Code of Student Conduct.

## University Policies

Students are responsible for reviewing the NC State University Policies,
Rules, and Regulations (PRRs), which pertain to their course rights and
responsibilities, including, but not limited to:

- POL 04.25.05 Equal Opportunity and Non-Discrimination Policy Statement
- REG 02.20.01 Academic Accommodations for Students with Disabilities
- POL 11.35.01 Student Conduct
- REG 11.35.05 Code of Student Conduct
- REG 11.35.02 Student Discipline Procedures
- REG 02.20.03 Attendance Regulations
- REG 02.50.03 Grades and Grade Point Average
- REG 02.20.15 Credit-Only Courses
- REG 02.20.04 Audits
- REG 08.00.11 Online Course Material Host Requirements
