# Tailspin Toys

This repository contains the project for a guided workshop to explore GitHub Copilot CLI. The project is a website for a fictional game crowd-funding company, with a [Flask](https://flask.palletsprojects.com/en/stable/) backend using [SQLAlchemy](https://www.sqlalchemy.org/) and [Astro](https://astro.build/) frontend using [Svelte](https://svelte.dev/) for dynamic pages.

## Start the workshop

**To begin the workshop, start at [workshop/README.md](./workshop/README.md)**

Or, if just want to run the app...

## Launch the site

A script file has been created to launch the site. You can run it by:

```bash
# Linux/macOS/Codespaces
./scripts/start-app.sh

# Windows (PowerShell)
.\scripts\start-app.ps1
```

Then navigate to the [website](http://localhost:4321) to see the site!

## Game listing filters

The home page game list supports filtering by category and publisher.

- Backend API: `GET /api/games?categoryId=<id>&publisherId=<id>`
- Filter options endpoints:
  - `GET /api/categories`
  - `GET /api/publishers`

Filters can be used independently or combined, and clearing filters restores the full game list.

## License 

This project is licensed under the terms of the MIT open source license. Please refer to the [LICENSE](./LICENSE) for the full terms.

## Support

This project is provided as-is, and may be updated over time. If you have questions, please open an issue.
