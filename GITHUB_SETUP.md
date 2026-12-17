# Publish OpsCheck on GitHub (step by step)

These steps publish the project from your computer to your GitHub account. You must be signed in to GitHub to create the repository.

## Option A — GitHub website + Git commands (recommended)

### Step 1: Create a new GitHub repository

1. Go to https://github.com/new and sign in.
2. Repository name: `opscheck-operations-dashboard`
3. Description: `Python and Streamlit dashboard for validating order data and generating business reports.`
4. Choose **Public** if you want recruiters to view it. Choose **Private** if you do not want it publicly visible.
5. Do not select “Add a README file”, “Add .gitignore”, or “Choose a license”. These files are already included in this project.
6. Click **Create repository**.

### Step 2: Download and extract this project

1. Download the project ZIP provided with this conversation.
2. Extract it to a convenient location, such as your Desktop.
3. Open the extracted `OpsCheck_GitHub_Repository` folder in VS Code.
4. In VS Code, choose **Terminal → New Terminal**.

### Step 3: Check Git is installed

Run:

```bash
git --version
```

If the command is not found, install Git from https://git-scm.com/downloads, then reopen VS Code.

### Step 4: Configure your Git identity (one-time setup)

Use the name and email you want associated with your Git commits. The email can be your GitHub-provided `noreply` email if you prefer not to expose your personal email.

```bash
git config --global user.name "Your Name"
git config --global user.email "YOUR_GITHUB_EMAIL"
```

### Step 5: Initialise the repository and make the first commit

Run these commands inside the project folder:

```bash
git init
git add .
git status
git commit -m "Initial commit: add OpsCheck dashboard"
git branch -M main
```

Review `git status` before committing. It should show the project files and should not show `.venv`, `__pycache__`, or secret files.

### Step 6: Connect the GitHub repository and push

Replace `YOUR_GITHUB_USERNAME` with your username:

```bash
git remote add origin https://github.com/YOUR_GITHUB_USERNAME/opscheck-operations-dashboard.git
git push -u origin main
```

GitHub may ask you to authenticate in a browser. Follow its sign-in prompt. Do not put your password or personal access token into the project files.

Refresh your GitHub repository page. You should see the README, Python files, sample CSV, tests, and workflow.

## Option B — Upload through the GitHub website (no terminal)

1. Create the empty repository using Step 1 above.
2. Open the new repository page.
3. Select **Add file → Upload files**.
4. Extract the project ZIP on your computer.
5. Upload the contents *inside* `OpsCheck_GitHub_Repository` (including the `.github` folder). Do not upload the ZIP itself.
6. Add commit message: `Add OpsCheck dashboard project`.
7. Click **Commit changes**.

The terminal method is recommended because it also sets up Git history on your computer.

## Step 7: Check the automated tests

After pushing, open the repository's **Actions** tab. The workflow named **OpsCheck tests** should run automatically. A green check means the unit tests passed.

You can also run tests locally:

```bash
python -m unittest discover -s tests -v
```

## Optional: Deploy the dashboard with Streamlit Community Cloud

1. Push the repository to GitHub first.
2. Visit https://share.streamlit.io/ and sign in using GitHub.
3. Select **Create app** and choose your `opscheck-operations-dashboard` repository.
4. Set the branch to `main` and the main file path to `app.py`.
5. Deploy. Streamlit Cloud installs packages listed in `requirements.txt`.

Do not upload API keys, passwords, personal datasets, or `.streamlit/secrets.toml` to a public repository.

## Common Git commands for future updates

After changing code, use:

```bash
git add .
git commit -m "Describe your update"
git push
```

This sends the new commit to GitHub.
