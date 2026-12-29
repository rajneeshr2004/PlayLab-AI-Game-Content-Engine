# Quality assurance report

## Observed local checks

- Backend pytest suite passed 31 tests. It covered curated banks, structured judge scoring with a stub, validation, approval, publication, rejection, answers, feedback, analytics and iteration.
- Frontend Node test suite passed 3 tests for API path and percentage formatting.
- TypeScript checking and Vite production build passed.
- ESLint passed.
- The health endpoint returned status ok and the Vite proxy returned the provider status.
- The local API and Vite development server started successfully.

## Benchmark

The demo benchmark ran 24 cases per prompt version. See reports/benchmarks/comparison.md for measured counts and latency. Demo content repeated in 8 of 24 cases per version. No live model judge score was produced.

## Not run

Live OpenAI generation and judgment were not tested because no API key was configured for this project. Browser-based visual testing could not run because the in-app browser connection was unavailable and available native browser windows were minimized. Automated API tests cover the player endpoints, but do not verify visual layout or full browser interaction.

## Limitations

The backend test client emitted a deprecation warning from its dependency. Demo scores do not measure model performance. The frontend tests are limited to helper conventions. No load test or real-player study was performed. The PDF was rendered and checked at 15 A4 pages. DOCX visual rendering was unavailable because LibreOffice was not installed.
