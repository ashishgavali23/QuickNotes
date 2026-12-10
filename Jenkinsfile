#!/usr/bin/env groovy

/**
 * QuickNotes CI/CD Pipeline
 * Jenkins Declarative Pipeline (Windows-compatible)
 *
 * Stages:
 * 1. Checkout - Get source code from GitHub
 * 2. Install Dependencies - Install npm and Python deps
 * 3. Build Frontend - Compile React app for production
 * 4. Test Backend - Run Python tests
 * 5. Build Docker Images - Build all Docker images
 * 6. Deploy - Deploy using Docker Compose
 */

pipeline {
    agent any

    // Environment variables available to all stages
    environment {
        DOCKER_REGISTRY = ''  // Set to your registry if pushing (e.g., 'docker.io/username')
        IMAGE_TAG = "${BUILD_NUMBER}"
        COMPOSE_PROJECT_NAME = "quicknotes"
        // Windows-specific paths (adjust if Python/Docker installed elsewhere)
        PYTHON_EXE = ''
        PIP_EXE = ''
        NPM_EXE = ''
        DOCKER_EXE = ''
    }

    // Options for pipeline behavior
    options {
        // Keep only last 10 builds
        buildDiscarder(logRotator(numToKeepStr: '10'))
        // Timeout for entire pipeline
        timeout(time: 30, unit: 'MINUTES')
        // Disable concurrent builds
        disableConcurrentBuilds()
        // Add timestamps to console output
        timestamps()
    }

    stages {
        // ============================================
        // STAGE 1: Checkout Source Code
        // ============================================
        stage('Checkout') {
            steps {
                echo 'Checking out source code from GitHub...'
                checkout scm
                echo "Branch: ${env.BRANCH_NAME}"
                echo "Commit: ${env.GIT_COMMIT}"
            }
        }

        // ============================================
        // STAGE 2: Install Dependencies
        // ============================================
        stage('Install Dependencies') {
            parallel {
                stage('Frontend Dependencies') {
                    steps {
                        dir('frontend') {
                            echo 'Installing frontend dependencies...'
                            bat 'npm install'
                        }
                    }
                }
                stage('Backend Dependencies') {
                    steps {
                        dir('backend') {
                            echo 'Installing backend dependencies...'
                            bat '''
                                python -m venv venv
                                call venv\\Scripts\\activate.bat
                                pip install --upgrade pip
                                pip install -r requirements.txt
                            '''
                        }
                    }
                }
            }
        }

        // ============================================
        // STAGE 3: Build Frontend
        // ============================================
        stage('Build Frontend') {
            steps {
                dir('frontend') {
                    echo 'Building React application for production...'
                    bat 'npm run build'
                    echo 'Build completed. Output in dist/'
                }
            }
            // Archive build artifacts
            post {
                success {
                    archiveArtifacts artifacts: 'frontend/dist/**/*', fingerprint: true
                }
            }
        }

        // ============================================
        // STAGE 4: Test Backend
        // ============================================
        stage('Test Backend') {
            steps {
                dir('backend') {
                    echo 'Running backend tests...'
                    bat '''
                        call venv\\Scripts\\activate.bat
                        :: Run basic import test to verify app loads
                        python -c "from app import app; print('App imports successfully')"
                        :: Run database initialization test
                        python -c "from database import init_db; init_db(); print('Database initializes successfully')"
                    '''
                }
            }
            post {
                failure {
                    echo 'Backend tests failed!'
                }
            }
        }

        // ============================================
        // STAGE 5: Build Docker Images
        // ============================================
        stage('Build Docker Images') {
            // Build images in parallel
            parallel {
                stage('Build Nginx Image') {
                    steps {
                        dir('nginx') {
                            echo 'Building Nginx reverse proxy image...'
                            bat '''
                                docker build -t %COMPOSE_PROJECT_NAME%-nginx:%IMAGE_TAG% .
                                docker tag %COMPOSE_PROJECT_NAME%-nginx:%IMAGE_TAG% %COMPOSE_PROJECT_NAME%-nginx:latest
                            '''
                        }
                    }
                }
                stage('Build Frontend Image') {
                    steps {
                        dir('frontend') {
                            echo 'Building Frontend image...'
                            bat '''
                                docker build -t %COMPOSE_PROJECT_NAME%-frontend:%IMAGE_TAG% .
                                docker tag %COMPOSE_PROJECT_NAME%-frontend:%IMAGE_TAG% %COMPOSE_PROJECT_NAME%-frontend:latest
                            '''
                        }
                    }
                }
                stage('Build Backend Image') {
                    steps {
                        dir('backend') {
                            echo 'Building Backend image...'
                            bat '''
                                docker build -t %COMPOSE_PROJECT_NAME%-backend:%IMAGE_TAG% .
                                docker tag %COMPOSE_PROJECT_NAME%-backend:%IMAGE_TAG% %COMPOSE_PROJECT_NAME%-backend:latest
                            '''
                        }
                    }
                }
            }
            post {
                success {
                    echo 'All Docker images built successfully!'
                    bat 'docker images | findstr quicknotes'
                }
            }
        }

        // ============================================
        // STAGE 6: Deploy with Docker Compose
        // ============================================
        stage('Deploy') {
            // Only deploy on main/master branch
            when {
                branch 'main'
            }
            steps {
                echo 'Deploying with Docker Compose...'
                bat '''
                    :: Stop existing containers
                    docker compose down --remove-orphans

                    :: Start new containers
                    docker compose up -d --build

                    :: Wait for services to start
                    echo Waiting for services to start...
                    timeout /t 10

                    :: Verify deployment
                    echo Checking service health...
                    docker compose ps
                '''
            }
            post {
                success {
                    echo 'Deployment successful!'
                    bat '''
                        echo Application should be available at:
                        echo   http://localhost (via Nginx)
                        echo   http://localhost/api/health (backend health)
                    '''
                }
                failure {
                    echo 'Deployment failed!'
                    bat 'docker compose logs --tail=50'
                }
            }
        }

        // ============================================
        // STAGE 7: Post-Deployment Verification
        // ============================================
        stage('Verify Deployment') {
            when {
                branch 'main'
            }
            steps {
                echo 'Verifying deployment...'
                bat '''
                    :: Test health endpoints
                    echo Testing backend health endpoint...
                    curl -f -s http://localhost/api/health > nul
                    if errorlevel 1 (
                        echo BACKEND HEALTH CHECK FAILED
                        exit /b 1
                    ) else (
                        echo Backend health check passed
                    )

                    echo Testing frontend availability...
                    curl -f -s http://localhost/ > nul
                    if errorlevel 1 (
                        echo FRONTEND CHECK FAILED
                        exit /b 1
                    ) else (
                        echo Frontend accessible
                    )

                    echo All verification checks passed!
                '''
            }
        }
    }

    // ============================================
    // POST ACTIONS (Run after all stages)
    // ============================================
    post {
        always {
            echo 'Pipeline completed. Cleaning up...'
            bat 'docker image prune -f || exit /b 0'
        }
        success {
            echo 'Pipeline completed successfully!'
        }
        failure {
            echo 'Pipeline failed!'
        }
        unstable {
            echo 'Pipeline completed with warnings.'
        }
    }
}