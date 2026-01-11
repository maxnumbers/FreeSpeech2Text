// Jenkinsfile for FreeSpeech2Text CI/CD Pipeline
// This pipeline runs automated tests and builds the .exe on commits

pipeline {
    agent any

    // Environment variables for the build
    environment {
        PROJECT_NAME = 'FreeSpeech2Text'
        PYTHON_VERSION = '3.12'
        VENV_DIR = '.venv'
    }

    // Trigger on Git changes
    triggers {
        // Poll SCM every 5 minutes for changes
        pollSCM('H/5 * * * *')
        // Or use webhooks (better): Configure in Git repo settings
    }

    stages {
        stage('Checkout') {
            steps {
                echo 'Checking out code from Git...'
                checkout scm

                script {
                    // Get commit info for build metadata
                    env.GIT_COMMIT_SHORT = sh(
                        script: "git rev-parse --short HEAD",
                        returnStdout: true
                    ).trim()
                    env.GIT_COMMIT_MSG = sh(
                        script: "git log -1 --pretty=%B",
                        returnStdout: true
                    ).trim()
                }

                echo "Building commit: ${env.GIT_COMMIT_SHORT}"
                echo "Commit message: ${env.GIT_COMMIT_MSG}"
            }
        }

        stage('Setup Environment') {
            steps {
                echo 'Setting up Python virtual environment...'

                bat '''
                    REM Create virtual environment if it doesn't exist
                    if not exist %VENV_DIR% (
                        python -m venv %VENV_DIR%
                    )

                    REM Activate and upgrade pip
                    call %VENV_DIR%\\Scripts\\activate.bat
                    python -m pip install --upgrade pip
                '''
            }
        }

        stage('Install Dependencies') {
            steps {
                echo 'Installing project dependencies...'

                bat '''
                    call %VENV_DIR%\\Scripts\\activate.bat

                    REM Install runtime dependencies
                    pip install -r requirements.txt

                    REM Install dev dependencies (for testing & building)
                    pip install -r requirements-dev.txt
                '''
            }
        }

        stage('Run Tests') {
            steps {
                echo 'Running automated tests...'

                bat '''
                    call %VENV_DIR%\\Scripts\\activate.bat

                    REM Run pytest with coverage and JUnit XML output
                    pytest tests/ ^
                        --verbose ^
                        --junitxml=test-results.xml ^
                        --cov=src ^
                        --cov-report=html ^
                        --cov-report=term
                '''
            }

            post {
                always {
                    // Publish test results
                    junit 'test-results.xml'

                    // Publish coverage report
                    publishHTML([
                        reportDir: 'htmlcov',
                        reportFiles: 'index.html',
                        reportName: 'Code Coverage Report',
                        keepAll: true
                    ])
                }
            }
        }

        stage('Code Quality Checks') {
            steps {
                echo 'Running code quality checks...'

                bat '''
                    call %VENV_DIR%\\Scripts\\activate.bat

                    REM Run flake8 for linting
                    flake8 src/ --max-line-length=120 --output-file=flake8-report.txt || exit 0

                    REM Run black check (formatting)
                    black --check src/ || exit 0
                '''
            }

            post {
                always {
                    // Archive quality reports
                    archiveArtifacts artifacts: 'flake8-report.txt', allowEmptyArchive: true
                }
            }
        }

        stage('Build .exe') {
            steps {
                echo 'Building Windows executable with PyInstaller...'

                bat '''
                    call %VENV_DIR%\\Scripts\\activate.bat

                    REM Run the build script
                    python build_exe.py
                '''
            }
        }

        stage('Package & Archive') {
            steps {
                echo 'Packaging build artifacts...'

                bat '''
                    REM Create release package directory
                    if not exist "release" mkdir release

                    REM Copy executable and dependencies
                    xcopy /E /I /Y dist\\FreeSpeech2Text release\\FreeSpeech2Text

                    REM Copy config and documentation
                    copy config.yaml release\\FreeSpeech2Text\\
                    copy README.md release\\FreeSpeech2Text\\README.txt

                    REM Create version file
                    echo Build: %GIT_COMMIT_SHORT% > release\\FreeSpeech2Text\\VERSION.txt
                    echo Date: %DATE% %TIME% >> release\\FreeSpeech2Text\\VERSION.txt
                '''

                script {
                    // Create ZIP archive
                    def zipName = "${PROJECT_NAME}-${env.GIT_COMMIT_SHORT}-${env.BUILD_NUMBER}.zip"

                    bat """
                        cd release
                        powershell -Command "Compress-Archive -Path FreeSpeech2Text -DestinationPath ${zipName} -Force"
                    """

                    // Archive the build
                    archiveArtifacts artifacts: "release/${zipName}", fingerprint: true

                    echo "Build packaged as: ${zipName}"
                }
            }
        }

        stage('Post-Build Tests') {
            steps {
                echo 'Testing the built executable...'

                bat '''
                    REM Quick smoke test - check if exe exists and has correct size
                    if exist dist\\FreeSpeech2Text\\FreeSpeech2Text.exe (
                        echo [OK] Executable created successfully
                        dir dist\\FreeSpeech2Text\\FreeSpeech2Text.exe
                    ) else (
                        echo [ERROR] Executable not found!
                        exit 1
                    )
                '''
            }
        }
    }

    post {
        success {
            echo '✓ Build completed successfully!'

            script {
                // You can add notifications here
                // emailext subject: "Build Success: ${PROJECT_NAME} #${BUILD_NUMBER}",
                //          body: "Commit: ${GIT_COMMIT_MSG}",
                //          to: "your-email@example.com"
            }
        }

        failure {
            echo '✗ Build failed!'

            script {
                // Notify on failures
                // emailext subject: "Build Failed: ${PROJECT_NAME} #${BUILD_NUMBER}",
                //          body: "Check console output: ${BUILD_URL}console",
                //          to: "your-email@example.com"
            }
        }

        always {
            // Clean up workspace (optional)
            echo 'Cleaning up temporary files...'

            bat '''
                REM Remove test artifacts
                if exist test-results.xml del test-results.xml
                if exist .coverage del .coverage

                REM Keep venv for faster subsequent builds
                REM if exist %VENV_DIR% rmdir /S /Q %VENV_DIR%
            '''
        }
    }
}
