# Aage

Aage is a public guide to learning opportunities for high school and university students in India, roughly ages 14 to 25.

It lists scholarships, grants, exchanges, fellowships, conferences, Model UN, internships and externships, and always links to the organiser's official page. Deadlines and amounts appear only when an official source confirmed them. Otherwise the listing says **Check official site**.

## Run locally

```bash
npm install
npm run dev
```

## Add an opportunity

Edit `src/data/opportunities.ts`. Keep `officialUrl` pointed at the organiser, and set `lastVerified` to the date you checked it.

Saved opportunities stay in the browser (`localStorage`). There are no accounts in this version.
