E2E tests
===========
We added Cypress-based end-to-end tests covering authentication and admin quiz flows.

To run the tests locally:

1. Ensure backend (localhost:5000) and frontend dev server (localhost:3000) are running.
2. In the frontend folder install dev dependencies: `npm install` (this will install Cypress).
3. Run tests headless:

```
npm run test:e2e
```

Or open the Cypress UI for interactive testing:

```
npm run cypress:open
```
