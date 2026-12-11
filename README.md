# [Spam Email Classifier](https://ubc-mds-2026-27.github.io/DSCI-522-group-16-Spam-Email-Classifier/analysis/spam-email-classifier-report.html)

## Authors 
Audrey Tsung, Ethan Liang, Karn Nijjar

## Summary 
This report investigates whether an email can be accurately classified as spam or non-spam using pre-extracted word frequencies, special character frequencies, and capitalization patterns. Using the UCI Spambase dataset of 4,601 emails, we trained a logistic regression classifier and found that the model's test accuracy was 92.7% (F1 score of 0.906). Dollar signs, large strings of capitalized characters, and words like "free" and "remove" emerged as the strongest predictors of spam. Automated spam detection is critical because unsolicited email drains productivity and drives phishing and fraud, while overly aggressive filters risk blocking important legitimate messages. The main limitations are that the data was collected in 1999—meaning modern spam tactics have evolved—and that the non-spam emails come primarily from a single corporate environment (Hewlett-Packard Labs), limiting generalizability to broader, contemporary inboxes.

## Usage
The analysis runs in a Docker container, so everyone uses the same software and package versions. You do **not** need to install Python, Quarto, or any Python packages on your own computer. Run all commands below from the root of this repository, in a terminal (Terminal on Mac, PowerShell on Windows).

## How To Run The Analysis 
### 1. Install the tools (if not already installed)
- [Docker Desktop](https://docs.docker.com/get-started/get-docker/) (open it and make sure it is running before the steps below)
- [Git](https://git-scm.com/downloads)

### 2. Clone this repository and go to it
 
```
git clone https://github.com/UBC-MDS-2026-27/DSCI-522-group-16-Spam-Email-Classifier.git
cd DSCI-522-group-16-Spam-Email-Classifier
```
 
### 3. Make an ssh key (if you don't have one)

You only need the ssh key to work in the container with Positron. To just run the analysis, you can skip this step and use `analysis-run` instead of `analysis-env` in the commands below, for example `docker compose run --rm analysis-run make all`.
 
```
ssh-keygen -t ed25519
```

Press Enter at each question. Without this key, Docker makes a *folder* named `~/.ssh/id_ed25519.pub`, and ssh into the container fails until you delete that folder and make the key. (If you already have `~/.ssh/id_ed25519.pub` as a file, skip this step.)

To check that the key exists as a file, run:
 
```
cat ~/.ssh/id_ed25519.pub
```
It should print one line starting with `ssh-ed25519`. This is your *public* key, so it is safe to display. If you get "No such file" or "Is a directory", the key is missing or Docker made a folder there.

### 4. Download the image
 
```
docker compose pull
```

### 5. Run the analysis scripts in the container
 
Run the four scripts below in this order, because each one reads the files that the previous one saved. Every command runs inside the container and starts with `docker compose run --rm analysis-env uv run python`. Each command should be typed as a single line.
 
**Script 1: download the data.** This downloads the Spambase data set and saves it as a raw CSV file.
 
```
docker compose run --rm analysis-env uv run python scripts/download_data.py --write-to data/raw/spambase.csv
```
 
**Script 2: clean, validate, and split the data.** This reads the raw data, runs the data validation checks (the script stops with an error if a check fails), and saves the training and test sets.
 
```
docker compose run --rm analysis-env uv run python scripts/clean_validate_split.py --raw-data data/raw/spambase.csv --write-to data/processed --seed 522
```
 
**Script 3: exploratory figures and tables.** This reads the training data and saves figures (`.png`) and tables (`.csv`) in `results/`.
 
```
docker compose run --rm analysis-env uv run python scripts/eda.py --train-data data/processed/spambase_train.csv --write-to results
```
 
**Script 4: fit and evaluate the model.** This fits the logistic regression on the training data, evaluates it on the test data, and saves the figures and tables in `results/`.
 
```
docker compose run --rm analysis-env uv run python scripts/model.py --train-data data/processed/spambase_train.csv --test-data data/processed/spambase_test.csv --write-to results --seed 522
```
 
To see what arguments a script accepts, add `--help` to its command.
 
### 6. Render the report in the container
 
```
docker compose run --rm analysis-env uv run quarto render analysis/spam-email-classifier-report.qmd
```
 
The rendered report is saved as `analysis/spam-email-classifier-report.html`. Open it in your browser.
 
### 7. How the container stops
 
The command above uses `--rm`, so the container is removed automatically when the render finishes. There is nothing to stop.
 
If you instead start the container in the background with `docker compose up -d`, stop and remove it when you are done with:
 
```
docker compose down
```

## Want to change the project?
See [CONTRIBUTING.md](CONTRIBUTING.md) for how to work in the container, add or update packages, and publish the report.
 
## Dependencies
- [Docker](https://www.docker.com/) (runs the container)
- [Git](https://git-scm.com/)
- Everything else (Python 3.14, [uv](https://docs.astral.sh/uv/), [Quarto](https://quarto.org/), and the Python packages listed in [`pyproject.toml`](pyproject.toml) and locked in `uv.lock`) is already inside the container image.

## Licenses
The code is licensed under the MIT License, and the report is licensed under the Creative Commons Attribution-NonCommercial-NoDerivatives 4.0 International License (CC BY-NC-ND 4.0). See [LICENSE.md](LICENSE.md) for details.

## AI Usage Statement 
Our team used generative AI (Claude) as an assistant during this project. All AI-assisted output was edited and verified by team members. All issues, pull requests, and code reviews were initiated and completed by team members. 

We used AI to:
- plan the order of work 
- check the report against the rubric 
- receive feedback on the work 
- suggest and troubleshoot code 
- explore potential references (each suggestion verified by a team member)

Example prompts:
- "What is a logical structure to follow?"
- "Does this paragraph cover the rubric points?"
- "What plot details would most effectively convey the information in the analysis?"

No AI instruction files were used. 

## Link to Report 
The rendered report is available at: [Spam Email Classifier Report](https://ubc-mds-2026-27.github.io/DSCI-522-group-16-Spam-Email-Classifier/analysis/spam-email-classifier-report.html)