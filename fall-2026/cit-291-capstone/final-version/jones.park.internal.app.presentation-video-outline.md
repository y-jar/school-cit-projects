# Internal App Development Project Presentation and Video Outline

**Presenter:** Park Jones  
**Course:** CIT 291 CIT Capstone  
**Project file:** `jones.park.internal.app.final.pod`  
**Format:** 8 to 10 minute oral presentation or recorded video

## Presentation goal

Explain how the 20-task internal application plan was built in ProjectLibre, why the project finishes in 34 working days, and how the FS, SS, SS plus two days, and FF dependencies create the intended overlaps.

## Slide 1: Title

**On screen**

- Internal App Development Project
- CIT 291 CIT Capstone, Programming Track
- Park Jones
- Final ProjectLibre Schedule

**Speaker notes**

Introduce the project as a plan for developing, testing, and deploying an internal application. State the finish date up front: Thursday, December 17, 2026, after 34 working days.

## Slide 2: Project scope and assumptions

**On screen**

- Plan the development, testing, and deployment of an internal application.
- 20 tasks, including a zero-day completion milestone.
- Start: Monday, November 2, 2026.
- Finish: Thursday, December 17, 2026.
- Calendar: five-day week, eight-hour days, no holidays.
- Separate specialists can work in parallel, with no resource leveling.

**Speaker notes**

Explain that this is a project management plan, not a software build. The schedule is built from classroom duration estimates and uses a fixed start date. The calendar and resource assumptions are important because they set the baseline.

## Slide 3: Schedule at a glance

**On screen**

- Initiation and requirements: days 1 through 7.
- Design and environment setup: days 8 through 12.
- Build and integration: days 13 through 21.
- System and security testing: days 22 through 27.
- Acceptance, documentation, and release: days 28 through 34.
- Milestone: day 34, Thursday, December 17, 2026.

**Speaker notes**

Walk through the five phases. Point out that the phases overlap at the edges. Design begins on day 8, test planning also begins on day 8, and release preparation begins on day 28 while acceptance testing is still running.

## Slide 4: Dependency types used

**On screen**

- FS: finish-to-start for most handoffs.
- SS: start-to-start for overlapping work.
- SS plus two days: Task 10 starts two working days after Task 8 starts.
- FF: Task 16 cannot finish before Task 15 finishes.
- Task 20 is a zero-day milestone.

**Speaker notes**

Define each dependency type in one sentence. Emphasize that the dependency type controls the relationship, not the task order alone. The plan uses FS for normal handoffs, SS for deliberate overlap, and FF for a minimum-finish rule.

## Slide 5: Key overlaps

**On screen**

- Task 4 and Task 7: prototype and test planning both run on days 8 through 10.
- Task 8 and Task 10: backend runs on days 13 through 18; login starts on day 15 with a two-day SS lag.
- Task 15, Task 16, and Task 17: acceptance testing, documentation, and release preparation run in parallel starting on day 28.
- Task 16 finishes on day 31, after Task 15, satisfying the FF rule.

**Speaker notes**

Explain the purpose of each overlap. Test planning can start while the prototype is being reviewed. Login work can start once the initial backend structure exists. Documentation and release preparation can proceed while acceptance testing is underway. The two-day lag on Task 10 is the only lag in the plan.

## Slide 6: Critical path and float

**On screen**

- Critical path: 1, 2, 3, 5, 6, 8, 11, 12, 14, 15 start, 16, 18, 19, 20.
- Driving duration: 34 working days.
- Task 16 is critical because it is four days long and finishes after Task 15.
- Float examples: Task 4 has two days, Task 7 has eleven days, Task 17 has two days.

**Speaker notes**

Explain that the critical path is the longest chain through the network. Task 8, Task 14, and Task 16 are the most important monitoring points. A delay in any of them moves the finish date. Tasks with float can slip without moving the milestone, but only within their available slack.

## Slide 7: Schedule compression and risk

**On screen**

- Sequential total: 55 working days.
- Planned total: 34 working days.
- Compression: 21 working days from overlap.
- Main risks: backend delay, defect repair, acceptance-testing feedback, holiday calendar, resource availability.
- Mitigations: early backend start, ready test plan, daily defect review, confirmed calendar, protected specialist time.

**Speaker notes**

The compression comes from overlap, not from shortening tasks. The biggest risk is a backend delay because Task 8 is on the critical path. The second is defect repair because Task 14 is also critical. The plan assumes separate specialists; if one person must do overlapping work, the schedule will lengthen.

## Slide 8: Completion and handover

**On screen**

- Task 19 deploys and verifies production operation on days 33 and 34.
- Task 20 is the zero-day milestone: application live and handed over to support.
- Milestone date: Thursday, December 17, 2026.
- The ProjectLibre file contains all 20 tasks, durations, dependencies, and the milestone.

**Speaker notes**

Close with the milestone. Explain that the schedule is ready for review in ProjectLibre. Mention the verification checklist: 20 tasks, `4SS` on Task 7, `8SS+2 days` on Task 10, `15SS` on Task 16, and the milestone on December 17.

## Slide 9: Lessons learned

**On screen**

- Overlap shortens the schedule but increases coordination needs.
- SS links need a clear start condition, such as the initial backend structure.
- FF links protect finish dates when predecessor work grows.
- Critical-path tasks deserve the most frequent progress checks.
- A documented calendar and resource assumption prevents false precision.

**Speaker notes**

Summarize the main project management lessons. The plan shows that dependency types are scheduling tools, not just labels. The two-day lag on Task 10 and the FF rule on Task 16 are good examples of using the right relationship for the work.

## Video recording plan

**Target length:** 6 to 8 minutes.

**Recording setup**

- Open ProjectLibre with the final project file.
- Show the Gantt chart and the task table.
- Keep the Predecessors column visible.
- Use a pointer or cursor to highlight the overlaps and the critical path.
- Record in a quiet space with a clear microphone.

**Timeline**

| Time | Segment | Visual |
|---:|---|---|
| 0:00 to 0:30 | Title and project purpose | Title slide or ProjectLibre project summary |
| 0:30 to 1:15 | Scope, start date, finish date, assumptions | Task table and project calendar |
| 1:15 to 2:15 | Phase walkthrough | Gantt chart zoomed to the full schedule |
| 2:15 to 3:30 | Dependency types and key overlaps | Predecessors column and Gantt links |
| 3:30 to 4:30 | Task 10 two-day SS lag | Zoom to Tasks 8 and 10 |
| 4:30 to 5:30 | Task 15 and Task 16 SS and FF logic | Zoom to Tasks 15, 16, and 17 |
| 5:30 to 6:30 | Critical path and float | Highlight the critical chain |
| 6:30 to 7:15 | Risks and mitigations | Risk list or speaker notes |
| 7:15 to 8:00 | Milestone and conclusion | Task 20 milestone on December 17 |

## Delivery checklist

- Confirm the project file opens with 20 tasks.
- Confirm Task 20 is a zero-day milestone.
- Confirm the Predecessors column shows `4SS`, `8SS+2 days`, and `15SS`.
- Confirm the finish date is Thursday, December 17, 2026.
- Speak to the audience, not to the screen.
- Pause after each dependency explanation.
- End with the milestone and the project management lesson.
