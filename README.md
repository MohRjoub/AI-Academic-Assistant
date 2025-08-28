# AI Academic Assistant

## Introduction
AI Academic Assistant is a smart learning platform that helps students manage their academic progress. It generates personalized study plans based on course outlines and student input, and processes uploaded materials (e.g., lecture slides) to summarize content and simplify complex topics. The system adapts plans based on performance and suggests productivity tools. This MVP focuses on core features.


## Getting Started

### Installation Process
1. Clone the repository:
   `git clone https://AI2025@dev.azure.com/AI2025/Project%20F/_git/Project%20F`
2. Navigate to the project directory:
   `cd Project%20F`
3. Create the Conda environment:
   `conda env create -f environment.yml`
4. Activate the environment:
   `conda activate ai-academic-assistant`


### Notes for Developers

- If you use a new library in the project, make sure to add it to `environment.yml` under the correct section (`dependencies` or `pip`).
- After modifying `environment.yml`, run the following command to update the environment:

  `conda env update --file environment.yml --prune`


## Environment Variables Setup
this project uses a .env file to store sensitive information like API keys and endpoints.

### For macOS/Linux:
- Run the provided script to generate the .env file:
   `./scripts/setup_env.sh`

### For Windows (using Git Bash):
- Run the provided script to generate the .env file:
   `./scripts/setup_env.sh`

## Code Style & Linting

We use [pylint](https://pylint.readthedocs.io/) and [autopep8] to keep the codebase clean and consistent.

- **Run linting checks**:
    `pylint .`

* **Automatically fix formatting issues**:

   The example below uses `app.py`, but you should replace it with the name of your own file.

   `autopep8 --in-place --aggressive --aggressive app.py`

 Please lint and format your code before submitting a PR.

### Using Azure Key Vault for Secrets

This project uses Azure Key Vault to manage sensitive information like API keys and passwords. Follow these steps to ensure your local environment and deployment can access the secrets safely.

- Prerequisites
   - Azure CLI installed (az command).
   - Log in to Azure:
      `az login`

# Build and Test
TODO: Describe and show how to build your code and run the tests.

# Install Pre-Commit Hooks for Automatic Checks
1. Install pre-commit
    `pip install pre-commit`
2. Install the hooks for automatic checks on commit and push
   `pre-commit install --hook-type pre-commit --hook-type pre-push`

# Contribute
TODO: Explain how other users and developers can contribute to make your code better.

# Team members:
- Hossam Shehadeh
- Mohammad Rjoub
- Mays Ajaleen
- Karmel Bader
- Layan Buirat
