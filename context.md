# AI Job Agent - Project Context

## Problem We Are Solving

We want to build an AI job agent that automatically finds relevant jobs for a given job title and stores the results locally in a `.csv` file.

Instead of manually searching multiple job boards every day, the agent should collect matching jobs from selected platforms, organize the job details, and keep a local CSV file updated with useful opportunities.

## Target Job Sources

The first version of the agent will collect jobs from:

- Naukri
- Remote OK
- Wellfound

## Core Workflow

1. The user provides one or more relevant job titles to search for.
2. The agent searches each supported job platform for matching roles.
3. The agent extracts useful job information from each listing.
4. The agent removes or flags duplicate jobs where possible.
5. The final job results are written to a local `.csv` file.
6. The CSV file becomes the single place to review and track all matching opportunities.

## Information To Store

Each job result should only include:

- Job title
- Company name
- Job location
- Link for that page

## Local CSV Output

The local CSV file should act as the job database. Each row should represent one job listing.

The CSV file should support:

- Appending newly found jobs
- Avoiding duplicate rows for the same job link
- Allowing the user to open and filter the file in tools like Excel, Google Sheets, Numbers, or pandas

## Initial Assumptions

- Python will be used for the first implementation.
- The project will use a local virtual environment named `venv`.
- Job search inputs can initially be stored in a config file or simple script variables.
- Job results will be saved locally, likely in a file such as `jobs.csv`.
- Some job boards may require browser automation if static HTTP scraping is not reliable.
- Scraping must be handled carefully and respectfully, with attention to each platform's terms, rate limits, and anti-bot protections.

## First Milestone

Build a working prototype that:

1. Accepts a target job title.
2. Fetches matching jobs from at least one source.
3. Normalizes the job data into a common format.
4. Writes the results into a local CSV file.

After the first source works reliably, the same pattern can be extended to Naukri, Remote OK, and Wellfound.

## Current Implementation Notes

- The main user-facing program is `job_finder.py`.
- When run, it asks for input in this format: `job title, location`.
- Each interactive search creates a new local CSV in the `jobs/` folder.
- Search CSV filenames use the format `job-title_location.csv`, for example `jobs/electrical-engineer_noida.csv`.
- Remote OK is implemented through its public JSON endpoint.
- Naukri has an initial parser based on the selectors in `scraps.py`:
  - Job card: `div.srp-jobtuple-wrapper`
  - Title/link: `a.title`
  - Company: `a.comp-name`
  - Location: `div.locWdth`
- Naukri may return a client-rendered page without those cards in the raw HTML. The implementation now falls back to Playwright with the local Google Chrome app when static HTML/API access cannot return rows.
- Wellfound has an initial parser for available HTML and JSON-LD job data.
- Wellfound may block live non-browser requests with a JS/ad-blocker challenge. If that happens, the next step is browser automation for Wellfound.
