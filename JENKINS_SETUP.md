# Jenkins CI/CD Setup Guide for FreeSpeech2Text

This guide walks you through setting up automated testing and building for FreeSpeech2Text using Jenkins.

## Table of Contents

1. [Prerequisites](#prerequisites)
2. [Initial Jenkins Configuration](#initial-jenkins-configuration)
3. [Creating the Pipeline Job](#creating-the-pipeline-job)
4. [Understanding the Pipeline](#understanding-the-pipeline)
5. [Triggering Builds](#triggering-builds)
6. [Viewing Results](#viewing-results)
7. [Best Practices](#best-practices)
8. [Troubleshooting](#troubleshooting)

---

## Prerequisites

### What You Need

- ✅ Jenkins running at http://localhost:8081
- ✅ Git repository for FreeSpeech2Text
- ✅ Python 3.12 installed on Jenkins server
- ✅ Windows environment (for .exe builds)

### Required Jenkins Plugins

Install these plugins via **Manage Jenkins → Plugins → Available**:

1. **Pipeline** - Core pipeline functionality
2. **Git** - Git integration
3. **JUnit** - Test result reporting
4. **HTML Publisher** - Code coverage reports
5. **Warnings Next Generation** - Code quality reports
6. **Build Timestamp** - Build metadata

To install:
```
1. Go to: http://localhost:8081/manage/pluginManager/available
2. Search for each plugin
3. Check the box and click "Install"
4. Restart Jenkins after installation
```

---

## Initial Jenkins Configuration

### 1. Configure Global Tools

**Go to: Manage Jenkins → Tools**

#### Configure Python

If Python is not in system PATH, add it:

1. Scroll to **Python installations**
2. Click **Add Python**
3. Name: `Python 3.12`
4. Installation directory: `C:\Python312` (or wherever Python is installed)
5. Save

#### Configure Git (if needed)

1. Scroll to **Git installations**
2. Should auto-detect if Git is in PATH
3. If not, click **Add Git** and specify path

### 2. Configure Global Environment (Optional)

**Go to: Manage Jenkins → System**

Under **Global properties**, check **Environment variables** and add:

```
PYTHONUNBUFFERED = 1
PYTHONIOENCODING = utf-8
```

This helps with output encoding on Windows.

---

## Creating the Pipeline Job

### Step 1: Create New Item

1. Go to Jenkins dashboard: http://localhost:8081
2. Click **New Item**
3. Enter name: `FreeSpeech2Text-Pipeline`
4. Select **Pipeline**
5. Click **OK**

### Step 2: Configure the Job

#### General Settings

- ✅ Check **Discard old builds**
  - Days to keep: `30`
  - Max # of builds: `10`

- ✅ Check **GitHub project** (if using GitHub)
  - Project URL: `https://github.com/yourusername/FreeSpeech2Text`

#### Build Triggers

Choose one or more:

**Option A: Poll SCM** (Simple, checks for changes periodically)
```
H/5 * * * *
```
This checks every 5 minutes. Syntax: minute hour day month weekday

**Option B: GitHub Webhook** (Better, instant builds)
1. In GitHub repo: Settings → Webhooks → Add webhook
2. Payload URL: `http://your-jenkins-server:8081/github-webhook/`
3. Content type: `application/json`
4. Events: Push, Pull Request
5. In Jenkins: Check **GitHub hook trigger for GITScm polling**

**Option C: Manual** (Build when you want)
- Don't check any triggers, just click "Build Now" manually

#### Pipeline Configuration

**Pipeline Definition:** `Pipeline script from SCM`

**SCM:** `Git`

**Repository URL:** Your Git repository URL
- Local: `C:\Users\johnw\Projects\FreeSpeech2Text`
- GitHub: `https://github.com/yourusername/FreeSpeech2Text.git`

**Credentials:**
- For local repo: None needed
- For GitHub: Add credentials (username/token)

**Branch Specifier:** `*/main` (or your main branch name)

**Script Path:** `Jenkinsfile`

Click **Save**

### Step 3: First Build

1. Click **Build Now** on the left sidebar
2. Watch the build progress in **Build History**
3. Click on the build number to see details

---

## Understanding the Pipeline

### Pipeline Stages Explained

The `Jenkinsfile` defines these stages:

#### 1. **Checkout**
```groovy
stage('Checkout') {
    // Downloads code from Git
    // Gets commit info for build metadata
}
```
- Pulls latest code from your repository
- Extracts commit hash and message
- Displays what's being built

#### 2. **Setup Environment**
```groovy
stage('Setup Environment') {
    // Creates Python virtual environment
    // Upgrades pip
}
```
- Creates `.venv` directory if doesn't exist
- Ensures clean Python environment for build

#### 3. **Install Dependencies**
```groovy
stage('Install Dependencies') {
    // Installs requirements.txt
    // Installs requirements-dev.txt
}
```
- Installs all project dependencies
- Installs testing and building tools

#### 4. **Run Tests**
```groovy
stage('Run Tests') {
    // Runs pytest with coverage
    // Generates JUnit XML report
    // Creates HTML coverage report
}
```
- Executes all tests in `tests/` folder
- Measures code coverage
- Publishes results to Jenkins UI

#### 5. **Code Quality Checks**
```groovy
stage('Code Quality Checks') {
    // Runs flake8 linter
    // Checks code formatting with black
}
```
- Lints code for style issues
- Checks formatting standards
- Reports issues (doesn't fail build)

#### 6. **Build .exe**
```groovy
stage('Build .exe') {
    // Runs PyInstaller via build_exe.py
    // Creates Windows executable
}
```
- Builds portable Windows executable
- Bundles all dependencies
- Creates `dist/FreeSpeech2Text/` folder

#### 7. **Package & Archive**
```groovy
stage('Package & Archive') {
    // Creates release folder
    // Copies exe + config + docs
    // Creates ZIP archive
    // Archives to Jenkins
}
```
- Packages everything needed to run
- Creates versioned ZIP file
- Stores as Jenkins artifact (downloadable)

#### 8. **Post-Build Tests**
```groovy
stage('Post-Build Tests') {
    // Smoke tests the built exe
    // Verifies it exists and has correct size
}
```
- Quick sanity check on built executable
- Fails build if exe wasn't created

### Post-Build Actions

**On Success:**
- Logs success message
- Can send email notifications (if configured)

**On Failure:**
- Logs failure message
- Can notify team (email, Slack, etc.)

**Always:**
- Cleans up temporary files
- Keeps virtual environment for faster next build

---

## Triggering Builds

### When Builds Trigger (if configured)

1. **Every Commit** (with webhook or SCM polling)
   - Automatically builds when you `git push`
   - Good for continuous integration

2. **Pull Requests** (with GitHub plugin)
   - Builds when PR is created/updated
   - Shows test results in PR
   - Prevents merging broken code

3. **Manual**
   - Click "Build Now" in Jenkins
   - Good for testing changes

4. **Scheduled** (Cron syntax)
   ```groovy
   triggers {
       cron('H 2 * * *')  // Every day at 2 AM
   }
   ```

### Build Parameters (Advanced)

You can add parameters to customize builds:

```groovy
parameters {
    choice(
        name: 'BUILD_TYPE',
        choices: ['Release', 'Debug'],
        description: 'Build type'
    )
    booleanParam(
        name: 'RUN_TESTS',
        defaultValue: true,
        description: 'Run tests?'
    )
}
```

Access in pipeline: `${params.BUILD_TYPE}`

---

## Viewing Results

### Build Dashboard

**URL:** http://localhost:8081/job/FreeSpeech2Text-Pipeline/

Shows:
- Build history (green ✓ = success, red ✗ = failure)
- Trend graphs (tests, coverage over time)
- Last successful build
- Last failed build

### Individual Build View

Click on a build number (e.g., `#5`) to see:

#### Console Output
- Full log of the build process
- Useful for debugging failures
- Shows all commands and their output

#### Test Results
- **JUnit Test Report**: Pass/fail summary
- Click on tests to see details
- Trend graph shows test stability

#### Code Coverage
- **HTML Coverage Report**: Which lines were tested
- Interactive report showing untested code
- Coverage percentage trends

#### Artifacts
- **Download ZIP**: Built executable package
- Named: `FreeSpeech2Text-{commit}-{buildnum}.zip`
- Contains everything needed to run app

### Workspace

**URL:** http://localhost:8081/job/FreeSpeech2Text-Pipeline/ws/

- Browse files in the build workspace
- See what files Jenkins is using
- Useful for debugging path issues

---

## Best Practices

### 1. **Fast Feedback**

❌ **Bad:**
```groovy
// Running slow tests on every commit
stage('Long Tests') {
    bat 'pytest --slow-tests'  // 30 minutes
}
```

✅ **Good:**
```groovy
// Fast tests on commits, slow tests nightly
stage('Fast Tests') {
    when {
        not { triggeredBy 'TimerTrigger' }
    }
    bat 'pytest -m "not slow"'  // 2 minutes
}

stage('Full Test Suite') {
    when {
        triggeredBy 'TimerTrigger'  // Nightly
    }
    bat 'pytest'  // All tests
}
```

### 2. **Fail Fast**

Put quick checks first:

```groovy
stages {
    stage('Lint') { ... }         // Seconds
    stage('Unit Tests') { ... }    // Minutes
    stage('Build .exe') { ... }    // Minutes
    stage('Integration') { ... }   // Longer
}
```

If linting fails, don't waste time on tests.

### 3. **Parallel Stages**

Run independent stages in parallel:

```groovy
stage('Tests & Checks') {
    parallel {
        stage('Unit Tests') { ... }
        stage('Lint') { ... }
        stage('Security Scan') { ... }
    }
}
```

### 4. **Separate Branches**

Different pipelines for different branches:

```groovy
when {
    branch 'main'
}
stages {
    // Deploy to production
}

when {
    branch 'develop'
}
stages {
    // Deploy to staging
}
```

### 5. **Notifications**

Let team know about failures:

```groovy
post {
    failure {
        emailext (
            subject: "Build Failed: ${env.JOB_NAME} #${env.BUILD_NUMBER}",
            body: "Check: ${env.BUILD_URL}",
            to: "team@example.com"
        )
    }
}
```

### 6. **Artifact Retention**

Don't keep everything forever:

```groovy
options {
    buildDiscarder(
        logRotator(
            numToKeepStr: '10',      // Keep last 10 builds
            artifactNumToKeepStr: '5' // Keep last 5 artifacts
        )
    )
}
```

### 7. **Use Shared Libraries**

For reusable pipeline code across projects:

```groovy
@Library('shared-pipeline-library') _

pipeline {
    agent any
    stages {
        stage('Build') {
            steps {
                pythonBuild()  // Shared function
            }
        }
    }
}
```

---

## Troubleshooting

### Common Issues

#### 1. "Python not found"

**Error:**
```
'python' is not recognized as an internal or external command
```

**Fix:**
- Add Python to system PATH
- Or use full path: `C:\Python312\python.exe`
- Or configure Python in Jenkins Tools

#### 2. "Permission denied" on Windows

**Error:**
```
Permission denied: dist/FreeSpeech2Text.exe
```

**Fix:**
- Close running app
- Or use `--clean` flag in PyInstaller
- Or delete `build/` and `dist/` folders

#### 3. Tests fail in Jenkins but pass locally

**Possible causes:**
- Different Python version
- Missing environment variables
- Different dependencies

**Fix:**
```groovy
stage('Debug Info') {
    bat '''
        python --version
        pip list
        echo %PATH%
    '''
}
```

#### 4. Build is very slow

**Causes:**
- Downloading dependencies every time
- Not using workspace caching

**Fix:**
- Keep `.venv` between builds (already done in Jenkinsfile)
- Use local PyPI mirror
- Cache large downloads

#### 5. Cannot access Jenkins from Git webhook

**Error:**
```
Failed to connect to http://localhost:8081
```

**Fix:**
- Use public URL or ngrok tunnel
- Or use SSH tunnel
- Or host Jenkins on accessible server

---

## Advanced Configuration

### Multi-Branch Pipeline

For repos with multiple active branches:

1. Create **New Item** → **Multibranch Pipeline**
2. Configure Git source
3. Jenkins auto-creates jobs for each branch
4. Detects and builds Pull Requests

### Docker Agents

Run builds in containers for consistency:

```groovy
pipeline {
    agent {
        docker {
            image 'python:3.12-windowsservercore'
        }
    }
    // stages...
}
```

### Matrix Builds

Test on multiple Python versions:

```groovy
matrix {
    axes {
        axis {
            name 'PYTHON_VERSION'
            values '3.10', '3.11', '3.12'
        }
    }
    stages {
        stage('Test') {
            steps {
                bat "py -${PYTHON_VERSION} -m pytest"
            }
        }
    }
}
```

### Blue Ocean UI

Modern pipeline visualization:

1. Install **Blue Ocean** plugin
2. Access: http://localhost:8081/blue
3. Visual pipeline editor
4. Better UX for viewing builds

---

## Next Steps

1. ✅ **Run your first build** - Click "Build Now"
2. ✅ **Fix any failures** - Check console output
3. ✅ **Set up webhook** - For automatic builds
4. ✅ **Add notifications** - Email or Slack
5. ✅ **Create release job** - Publish to GitHub releases
6. ✅ **Add deployment** - Auto-deploy successful builds

### Learning Resources

- [Jenkins Documentation](https://www.jenkins.io/doc/)
- [Pipeline Syntax Reference](https://www.jenkins.io/doc/book/pipeline/syntax/)
- [Pipeline Best Practices](https://www.jenkins.io/doc/book/pipeline/pipeline-best-practices/)
- [Blue Ocean Documentation](https://www.jenkins.io/doc/book/blueocean/)

---

## Summary

You now have:
- ✅ Automated testing on every commit
- ✅ Automated .exe builds
- ✅ Test result reporting
- ✅ Code coverage tracking
- ✅ Build artifacts for download
- ✅ Full CI/CD pipeline

**Every time you commit:**
1. Jenkins detects the change
2. Runs all tests
3. Builds the .exe
4. Packages for distribution
5. Stores build artifacts
6. Notifies you of results

Happy building! 🚀
