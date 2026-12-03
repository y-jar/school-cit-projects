# Internal App Development Project Schedule Analysis

**Prepared by:** Park Jones  
**Course:** CIT 291 CIT Capstone  
**Track:** Programming  
**Deliverable:** Final ProjectLibre schedule  
**Project file:** `jones.park.internal.app.final.pod`  
**Analysis date:** December 2026

## 1. Project summary

This project plans the development, testing, and deployment of an internal application for a business user group. The plan contains 20 tasks, including a zero-day completion milestone. Work begins on Monday, November 2, 2026 and finishes on Thursday, December 17, 2026.

The schedule uses a five-day workweek, eight-hour workdays, no holidays, and no resource leveling. Separate specialists may work in parallel. The project uses finish-to-start (FS), start-to-start (SS), and finish-to-finish (FF) relationships. All lags are zero except the two-working-day SS lag on Task 10.

**Earliest completion:** 34 working days, Thursday, December 17, 2026.

## 2. Schedule assumptions

- Calendar: Monday through Friday, eight hours per day.
- No holidays are applied, including the Thanksgiving week.
- Durations are classroom estimates in working days.
- Work is scheduled from a fixed project start of Monday, November 2, 2026.
- Separate specialists can work in parallel without resource leveling.
- Task 20 is a zero-day milestone and does not add duration.
- Dependency types follow the scheduling handout: FS, SS, SS plus two days on Task 10, and FF on Task 16.

## 3. Task schedule

| ID | Task | Days | Start day | Finish day | Start | Finish | Predecessors |
|---:|---|---:|---:|---:|---|---|---|
| 1 | Define project scope and success criteria | 2 | 1 | 2 | Mon Nov 2 | Tue Nov 3 | None |
| 2 | Interview users and map the current workflow | 3 | 3 | 5 | Wed Nov 4 | Fri Nov 6 | 1 FS |
| 3 | Approve requirements and acceptance criteria | 2 | 6 | 7 | Mon Nov 9 | Tue Nov 10 | 2 FS |
| 4 | Create and review the user interface prototype | 3 | 8 | 10 | Wed Nov 11 | Fri Nov 13 | 3 FS |
| 5 | Design the architecture and database | 3 | 8 | 10 | Wed Nov 11 | Fri Nov 13 | 3 FS |
| 6 | Set up development and test environments | 2 | 11 | 12 | Mon Nov 16 | Tue Nov 17 | 5 FS |
| 7 | Develop the test plan and test cases | 3 | 8 | 10 | Wed Nov 11 | Fri Nov 13 | 4 SS |
| 8 | Build the database and backend services | 6 | 13 | 18 | Wed Nov 18 | Wed Nov 25 | 5 FS, 6 FS |
| 9 | Build the user interface | 5 | 13 | 17 | Wed Nov 18 | Tue Nov 24 | 4 FS, 6 FS |
| 10 | Implement login and role based permissions | 3 | 15 | 17 | Fri Nov 20 | Tue Nov 24 | 8 SS + 2 days |
| 11 | Integrate the application components | 3 | 19 | 21 | Thu Nov 26 | Mon Nov 30 | 8 FS, 9 FS, 10 FS |
| 12 | Perform system and functional testing | 3 | 22 | 24 | Tue Dec 1 | Thu Dec 3 | 11 FS, 7 FS |
| 13 | Perform security and performance testing | 2 | 22 | 23 | Tue Dec 1 | Wed Dec 2 | 11 FS |
| 14 | Fix defects and perform regression testing | 3 | 25 | 27 | Fri Dec 4 | Tue Dec 8 | 12 FS, 13 FS |
| 15 | Conduct user acceptance testing | 3 | 28 | 30 | Wed Dec 9 | Fri Dec 11 | 14 FS |
| 16 | Finalize user documentation and staff training | 4 | 28 | 31 | Wed Dec 9 | Mon Dec 14 | 15 SS and 15 FF |
| 17 | Prepare production deployment and rollback plan | 2 | 28 | 29 | Wed Dec 9 | Thu Dec 10 | 14 FS |
| 18 | Approve the production release | 1 | 32 | 32 | Tue Dec 15 | Tue Dec 15 | 15 FS, 16 FS, 17 FS |
| 19 | Deploy the app and verify production operation | 2 | 33 | 34 | Wed Dec 16 | Thu Dec 17 | 18 FS |
| 20 | Application live and handed over to support | 0 | 34 | 34 | Thu Dec 17 | Thu Dec 17 | 19 FS |

## 4. Earliest completion and critical path

The earliest completion is working day 34, Thursday, December 17, 2026. The driving chain is:

1 Define scope (2 days)  
2 Interview users (3 days)  
3 Approve requirements (2 days)  
5 Design architecture and database (3 days)  
6 Set up environments (2 days)  
8 Build backend services (6 days)  
11 Integrate components (3 days)  
12 System and functional testing (3 days)  
14 Fix defects and regression testing (3 days)  
15 User acceptance testing start, which allows Task 16 to start under the SS link  
16 Finalize documentation and training (4 days)  
18 Approve production release (1 day)  
19 Deploy and verify (2 days)  
20 Completion milestone

The sum of the driving durations is 34 working days. Task 16 is on the critical path because its four-day duration ends on day 31, one day after Task 15 finishes. Task 18 then starts on day 32, and deployment and verification occupy days 33 and 34. The completion milestone is reached at the end of day 34.

The critical path does not run through Task 4 or Task 9. Task 9 waits for Task 6, and Task 11 waits for Task 8. Task 4 and Task 9 therefore carry slack even though they are important design and build activities.

## 5. How overlaps compress the schedule

The task durations add up to 55 working days if every task is performed in strict sequence. The dependency plan completes the project in 34 working days, a compression of 21 working days. The compression comes from deliberate overlap, not from shortening task durations.

### 5.1 Task 7 starts with Task 4 (SS)

Task 7, develop the test plan and test cases, starts when Task 4, create and review the user interface prototype, starts. Both tasks occupy working days 8 through 10. Test planning can begin while the prototype is still being reviewed, so the test team does not wait for the prototype to finish. The SS link removes three working days of waiting from the test-planning sequence. Task 7 finishes on day 10, well before system testing begins on day 22, so it has substantial float.

### 5.2 Task 10 starts two days after Task 8 (SS plus two days)

Task 8, build the database and backend services, runs from day 13 through day 18. Task 10, implement login and role based permissions, starts two working days after Task 8 starts, on day 15, and runs through day 17. The two-day SS lag allows the login work to begin once the initial backend structure is available, while backend development continues. Task 10 finishes on day 17, before the backend finishes on day 18. Task 11 waits for the backend, so Task 10 does not drive the critical path. Without the SS link and lag, login work could not start until the backend finished, which would push integration and every later task later.

### 5.3 Task 16 starts with Task 15 and cannot finish before Task 15 (SS plus FF)

Task 15, conduct user acceptance testing, runs from day 28 through day 30. Task 16, finalize user documentation and staff training, starts on day 28 under the SS link and runs for four days, through day 31. The FF relationship expresses the rule that documentation and training cannot finish before user acceptance testing finishes. Because Task 16 is four days long and Task 15 is three days long, Task 16 finishes on day 31 and naturally satisfies the FF condition. The FF link does not delay the baseline, but it protects the schedule if acceptance testing is extended. If Task 15 grows, Task 16 cannot finish before the new acceptance-testing finish.

ProjectLibre stores one dependency between a given pair of tasks. In the project file, Task 16 stores the SS relationship with Task 15 as `15SS`. The FF requirement is represented by the schedule logic and is satisfied by the four-day duration of Task 16. The analysis and the project narrative document the FF rule explicitly.

### 5.4 Parallel release preparation

Task 17, prepare the production deployment and rollback plan, also starts on day 28 after Task 14 finishes. It runs for two days and finishes on day 29. Task 18 waits for Task 15, Task 16, and Task 17. Because Task 16 finishes on day 31, the release approval waits for Task 16, and Task 17 has two days of float. This parallel preparation avoids adding two extra days to the end of the project.

## 6. Float and schedule risk

The critical path has zero float on Tasks 1, 2, 3, 5, 6, 8, 11, 12, 14, 16, 18, 19, and 20. The following tasks have float:

- Task 4: two days of float before it would affect the start of Task 9.
- Task 7: eleven days of float before it would affect Task 12.
- Task 9: one day of float before it would affect Task 11.
- Task 10: one day of float before it would affect Task 11.
- Task 13: one day of float before it would affect Task 14.
- Task 15: one day of finish float; its start is critical because Task 16 starts with it.
- Task 17: two days of float before it would affect Task 18.

The largest schedule risks are:

1. **Backend delay.** Task 8 is on the critical path and has six days of work. A delay in the backend pushes integration, testing, and release.
2. **Defect repair.** Task 14 is on the critical path. If system or security testing finds more defects than planned, regression testing grows and the release moves.
3. **Acceptance-testing feedback.** Task 15's start drives Task 16 under the SS link. A late start to acceptance testing delays documentation and training.
4. **Calendar assumptions.** The plan uses a five-day week with no holidays. If the organization observes a holiday in the November or December window, the finish date moves by the number of lost working days.
5. **Resource assumptions.** The plan assumes separate specialists can work in parallel without leveling. If one person must perform overlapping tasks, the overlaps disappear and the schedule lengthens toward the 55-day sequential total.

Mitigations include starting backend work as early as possible, keeping the test plan ready before integration, reviewing defects daily during the testing window, and confirming the holiday calendar before the schedule is baselined.

## 7. Milestone and completion

Task 20 is a zero-day milestone named "Application live and handed over to support." It occurs at the end of day 34, on Thursday, December 17, 2026. The milestone is linked to Task 19 with a finish-to-start relationship. Reaching this milestone means the application is deployed, production operation is verified, and support has accepted the handover.

## 8. ProjectLibre open and verification checklist

1. Open `jones.park.internal.app.final.pod` in ProjectLibre 1.9.8 or later.
2. Confirm the project contains 20 tasks and that Task 20 is a zero-day milestone.
3. Confirm the project start is Monday, November 2, 2026 and the calendar is a five-day, eight-hour workweek with no holidays.
4. Confirm the Predecessors column shows `4SS` for Task 7, `8SS+2 days` for Task 10, and `15SS` for Task 16.
5. Confirm Task 16 has a four-day duration and finishes on Monday, December 14, 2026, after Task 15 finishes on Friday, December 11, 2026. This satisfies the FF rule.
6. Confirm Task 19 finishes on Thursday, December 17, 2026 and Task 20 falls on the same day.
7. Review the Gantt chart for the intended overlaps: Tasks 4 and 7 on days 8 through 10, Tasks 8 and 10 on days 13 through 17, and Tasks 15, 16, and 17 on days 28 through 31.

## 9. Conclusion

The final schedule meets the 20-task requirement, uses the required FS, SS, and FF logic, applies the two-day SS lag on Task 10, and includes the Task 20 milestone. The plan completes in 34 working days on Thursday, December 17, 2026. The deliberate overlaps in test planning, login development, documentation, and release preparation compress the schedule by 21 working days compared with a strictly sequential plan. The critical path runs through backend development, integration, testing, defect repair, documentation and training, release approval, and deployment, so those activities deserve the closest monitoring.
