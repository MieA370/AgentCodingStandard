# Frontend Task Standard

[中文](FRONTEND_STANDARDS-CN.md)

Use this standard for Web and desktop frontend work covered by the [task standards index](../AGENTS.md#task-specific-standards). Follow the [coding standards](CODE_STANDARDS.md) for development, performance budgets, and module commits.

## Project File and Directory Index

Locate the files and directories for the current task using the project's actual structure. Projects can record their repository-relative paths in `AGENTS.md` or link to an existing project index. The names below are discovery examples.

| What to locate | Files and directories to look for |
| --- | --- |
| Requirements and design references | Feature specifications, prototypes, design annotations, and acceptance criteria, often under `docs/` or `design/` |
| Application entry and feature views | Bootstrap, routes, windows, pages, and feature modules, often under `app/`, `src/`, `frontend/`, or `ui/` |
| Shared presentation | Components, layout, theme and style definitions, fonts, icons, and localized strings, often under `components/`, `styles/`, `assets/`, or `locales/` |
| State and service contracts | State owners, actions, API clients, adapters, and interface definitions, often under `features/`, `state/`, `services/`, or `api/` |
| Build and acceptance | Build manifests and configuration, test entry points, fixtures, and existing acceptance records, often under `tests/` or alongside feature code |

## Development Workflow

1. **Scope the task.** Identify affected views and user operations, required existing behavior, and expected results. Treat sample data and text in screenshots as illustrative unless included in the requirements. A design-only task concludes with the design deliverable.
2. **Define the UI when the design changes.** Record component hierarchy and identity, layout and size behavior, styles, interaction states, motion, and responsiveness. Identify approved values, measured values, and unresolved details. Use the project's format for structured design data and its established validation when applicable.
3. **Plan implementation and verification.** Trace existing entry points, components, state owners, and service contracts. Map the design to the target framework and document any material differences. Define feature boundaries, performance budgets, and observable acceptance cases before implementation.
4. **Implement through the normal entry points.** Reuse existing components, themes, commands, and service logic where they support the required behavior. Implement and commit each functional module under Article 15 for multi-feature tasks.
5. **Build and verify together.** Use the same build and the intended running components for visual, functional, and regression checks. Use existing test interfaces for application logic and actual UI input for input-dependent behavior.
6. **Correct and re-verify.** Record deviations against the design or expected result, correct affected behavior, and verify it again. Report covered scenarios, results, and any unresolved or unverified behavior.

For a localized fix, use the existing design and combine planning steps as appropriate. Keep a reproducible case, the expected behavior, and an affected regression check.

## Implementation Requirements

- **Components and state.** Keep application assembly, presentation, state ownership, and service calls in their responsible modules. Use public interfaces across module boundaries. Preserve stable identifiers where tests, automation, or component references depend on them.
- **Layout and appearance.** Preserve fixed, adaptive, and content-driven sizing according to the design. Use the project's theme and resource mechanisms for adjustable values. Define overflow, scrolling, wrapping, and viewport or window resizing where the feature needs them.
- **Interaction and async work.** Define relevant normal, loading, empty, failed, and canceled states. Keep focus and feedback consistent with the operation. Account for late responses, cancellation, and cleanup when changing views. Keep blocking work off the UI thread and apply UI updates through the framework's supported mechanism.
- **Input and accessibility.** Use the platform's standard input and accessibility semantics. Verify applicable keyboard operation, visible focus, control labels, and text scaling. Cover input methods, touch, assistive technology, and localization according to project support.
- **Performance.** Budget the complete path from user action through data access, state updates, and rendering. Favor implementations that fit the budget and preserve required behavior.

## Acceptance

| Area | What to verify |
| --- | --- |
| Layout and visuals | Compare the running UI with the design at the default and supported boundary sizes. Check relevant breakpoints, display scaling, real content, overflow, and agreed tolerances. |
| Interaction and motion | Exercise applicable pointer and keyboard paths, focus changes, state transitions, and animation timing. Check that resizing and overlapping content preserve access to affected controls. |
| Function and regression | Verify the result through the normal user path with representative data. Verify the actual data or service outcome where relevant, along with affected existing behavior. |
| Performance | Use Articles 21 and 24 of the [coding standards](CODE_STANDARDS.md) for startup, steady-state, and peak-load checks, including the existing five-minute authorization boundary. For a Web scenario, define the navigation or entry event and the point at which the required UI becomes interactive. |
| Evidence | Record the build, environment, scenario, input, expected result, measured or observed result, and verdict. Identify which sizes, states, and platforms were covered. |
