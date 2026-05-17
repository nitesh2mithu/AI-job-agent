# AI Job Agent

Collect jobs for a target title and save them locally to a CSV file.

## Current Status

The first prototype supports:

- Remote OK job search
- Naukri parsing using the current selectors from `scraps.py`
- Wellfound parsing for available HTML/JSON job data
- Local CSV output
- Duplicate prevention by job link

Wellfound may block live non-browser requests with a JS challenge. If that happens,
the CLI skips it with a clear message instead of failing the whole run.

## CSV Columns

The output file contains only:

- `job_title`
- `company_name`
- `job_location`
- `link`

## Usage

Activate the virtual environment:

```bash
source venv/bin/activate
```

Run a search:

```bash
python job_finder.py
```

Then enter:

```text
python developer, bangalore
```

The interactive program creates a separate CSV for each search in the `jobs/`
folder instead of appending every search to one file. For example:

```text
jobs/python-developer_bangalore.csv
```

You can also use the non-interactive CLI:

```bash
python -m job_agent.main "python developer" --location bangalore
```

Choose a custom output file:

```bash
python -m job_agent.main "data analyst" --output data/jobs.csv
```

Limit results:

```bash
python -m job_agent.main "frontend developer" --limit 10
```

Search Naukri for a location:

```bash
python -m job_agent.main "python developer" --sources naukri --location bangalore
```

Search Wellfound:

```bash
python -m job_agent.main "python developer" --sources wellfound
```
