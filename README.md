# SoloBid

Predicting, from the notice of a French public contract, whether it is at risk of receiving **only one bid**.

A single bid signals weak competition. It helps decide which contracts to review first. It is **not** evidence of fraud.

**Authors:** Marwane DRISSI and Mouad FEKKAK, EMSI Rabat, 5IIR DDSI, Data Mining, 2026-2027

## Core idea

Preprocessing is the heart of the project. The same model is trained on five versions of the data to measure what each step brings.

| Version | What it adds |
|---|---|
| V0 | Almost raw data |
| V1 | Duplicates handled, text standardised |
| V2 | Outliers treated |
| V3 | Missing values imputed |
| V4 | New features |

## Results

- **Final model:** a random forest trained on V4. Average Precision on the test set: **0.367**, against 0.233 for a random ranking.
- **Usefulness:** among the 10% of lots ranked as most at risk, **46 out of 100** received a single bid, against 23 when drawing at random.
- **Preprocessing:** the gains are measurable but modest. Standardising town names mostly helps logistic regression; the new features mostly help the decision tree.
- **Limits:** about 7 alerts out of 10 are false at the chosen threshold, so the ranking is more useful than the alerts.

The full summary is in the [report](report/rapport-solobid.pdf) (in French, 6 pages).

## Data

European public procurement notices (TED, CSV format), limited to France:

- contract notices published in 2021 and 2022;
- contract award notices published in 2022.

Source: [European Commission, TED CSV](https://data.europa.eu/data/datasets/ted-csv?locale=en), licence CC BY 4.0.

Data files are stored on Kaggle, never in this repository: [SoloBid - TED France 2022](https://www.kaggle.com/datasets/mouadfekkak/solobid-ted-france-2022).

To rebuild them from the official source (about 190 MB to download):

```
python scripts/fetch_ted_data.py
```

## Notebooks

| Notebook | Content | Epics |
|---|---|---|
| [`01-solobid-exploration`](https://www.kaggle.com/code/mouadfekkak/01-solobid-exploration) | Data collection, linking, go / no-go decision, exploration | EPIC-01, EPIC-02 |
| [`02-solobid-pretraitement`](https://www.kaggle.com/code/mouadfekkak/02-solobid-pretraitement) | Preprocessing, versions V0 to V4 | EPIC-03 |
| [`03-solobid-modelisation`](https://www.kaggle.com/code/mouadfekkak/03-solobid-modelisation) | Models, evaluation, interpretation | EPIC-04, EPIC-05 |

They run in this order: each notebook reads the output of the previous one.

Each notebook has its own folder in `notebooks/`, with a `kernel-metadata.json` file that lists its Kaggle inputs. To publish a notebook and run it on Kaggle:

```
kaggle kernels push -p notebooks/01-solobid-exploration
```

## Report

The LaTeX source and its figures are in `report/`. To rebuild the PDF, run this command twice from that folder:

```
pdflatex rapport-solobid.tex
```

## Workflow

1. Pick the next user story in Jira (project `SOLO`).
2. Write the code locally, then commit and push it to GitHub.
3. Run the notebooks on Kaggle.

Only one person edits a given notebook at a time.

## Conventions

- **Language:** English for commits and GitHub documentation. French for the notebooks, the Kaggle pages and all code comments.
- **Commits:** `type(us-xx-yy): description`, for example `docs(us-01-01): add README and conventions`. Common types: `feat`, `fix`, `docs`, `refactor`, `chore`.
- **Random seed:** `42` everywhere.
- **Reference environment:** Kaggle, scikit-learn 1.6.1. Another version draws a different train/test split, even with the same seed.
- **File names:** lowercase; notebooks are numbered in execution order.

## Method rules

- Use only information known before the contract is awarded.
- Keep the same test set for all versions.
- Compute medians, bounds, encodings and scaling on the training set only.
- Keep all lots of a notice on the same side of the train/test split.
