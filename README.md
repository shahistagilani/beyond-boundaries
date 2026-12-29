# Beyond Boundaries

Beyond Boundaries is a public guide to learning opportunities for high school and university students in India, roughly ages 14 to 25.

It lists scholarships, grants, exchanges, fellowships, conferences, Model UN, internships and externships, and always links to the organiser's official page. Deadlines and amounts appear only when an official source confirmed them. Otherwise the listing says **Check official site**.

## Run locally

```bash
npm install
npm run dev
```

## Build

```bash
npm run build
npm run preview
```

The production files are written to `dist`.

## Add an opportunity

Edit `src/data/opportunities.ts`. Add one object to the `opportunities` array with a unique `id`, the official page in `officialUrl`, and `lastVerified` set to the date you checked it. Use `deadline: null` and write `Check official site` in `deadlineNote` when a date is not confirmed. Leave amounts out of `funding` unless an official source states them.

Saved opportunities stay in the browser (`localStorage`). There are no accounts in this version.
