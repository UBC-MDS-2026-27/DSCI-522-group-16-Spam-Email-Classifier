# Makefile for the Spam Email Classifier analysis pipeline.
#
# Run it inside the container, from the root of the repository:
#   docker compose run --rm analysis-env make all     # run everything
#   docker compose run --rm analysis-env make clean   # start again from scratch
#   docker compose run --rm analysis-env make test    # run the tests
#
# Each rule says: target : dependencies, then the command that makes the target.
# Make reruns a command only when the target is missing or older than a dependency.

# Settings used by several rules
SEED := 522

# Files made by the pipeline
RAW          := data/raw/spambase.csv
TRAIN        := data/processed/spambase_train.csv
TEST         := data/processed/spambase_test.csv
EDA_TABLES   := results/tables/class_balance.csv
EDA_FIGURES  := results/figures/eda_word_char_means.png
MODEL_TABLES := results/tables/cv_scores.csv \
                results/tables/test_scores.csv \
                results/tables/top_spam_features.csv \
                results/tables/top_ham_features.csv \
                results/tables/best_params.csv
MODEL_FIGURES := results/figures/confusion_matrix_roc.png \
                 results/figures/top_predictors.png
MODEL_FILE   := results/models/spam_pipeline.pickle
REPORT_QMD   := analysis/spam-email-classifier-report.qmd
# _quarto.yml sends rendered output to docs/, so Quarto writes the report here:
REPORT       := docs/analysis/spam-email-classifier-report.html

# Functions in src/ are imported by the scripts, so a change there reruns them.
SRC := $(wildcard src/*.py)

# Group names are not files, so they are listed as phony.
.PHONY : all publish test clean

# Run the whole analysis from top to bottom, including publishing the report.
all : publish

# Step 1: download the raw data.
$(RAW) : scripts/download_data.py
	uv run python scripts/download_data.py --write-to $(RAW)

# Step 2: validate the raw data and split it into training and test sets.
# The "&:" means that one command makes both files.
$(TRAIN) $(TEST) &: $(RAW) scripts/clean_validate_split.py $(SRC)
	uv run python scripts/clean_validate_split.py --raw-data $(RAW) --write-to data/processed --seed $(SEED)

# Step 3: exploratory figures and tables, from the training data only.
$(EDA_TABLES) $(EDA_FIGURES) &: $(TRAIN) scripts/eda.py $(SRC)
	uv run python scripts/eda.py --train-data $(TRAIN) --write-to results

# Step 4: fit and evaluate the model, saving scores, figures and the fitted model.
$(MODEL_TABLES) $(MODEL_FIGURES) $(MODEL_FILE) &: $(TRAIN) $(TEST) scripts/model.py $(SRC)
	uv run python scripts/model.py --train-data $(TRAIN) --test-data $(TEST) --write-to results --seed $(SEED)

# Step 5: render the report. It depends on the .qmd and on every figure and
# table it shows (edit this list if the report shows more or fewer files).
$(REPORT) : $(REPORT_QMD) $(EDA_TABLES) $(EDA_FIGURES) $(MODEL_TABLES) $(MODEL_FIGURES)
	uv run quarto render $(REPORT_QMD)

# Step 6: copy the rendered report to docs/index.html, which GitHub Pages serves.
# .nojekyll tells GitHub Pages not to process the page.
docs/index.html : $(REPORT)
	mkdir -p docs
	cp $(REPORT) docs/index.html
	touch docs/.nojekyll

# Publish is the name for step 6.
publish : docs/index.html

# Run the unit tests in tests/ (run from the root so that "src" can be imported).
test :
	uv run python -m pytest

# Delete everything the pipeline made, so that "make all" starts fresh.
# docs/ is kept because GitHub Pages serves the report from it.
clean :
	rm -f $(RAW) $(TRAIN) $(TEST)
	rm -f $(EDA_TABLES) $(EDA_FIGURES)
	rm -f $(MODEL_TABLES) $(MODEL_FIGURES) $(MODEL_FILE)
	rm -f $(REPORT)
	rm -rf docs/analysis/spam-email-classifier-report_files