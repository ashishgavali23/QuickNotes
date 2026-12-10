#!/usr/bin/env groovy

/**
 * QuickNotes CI/CD Pipeline
 * Jenkins Declarative Pipeline (Windows-compatible)
 * Demo-friendly: gracefully handles missing Python/Docker on Windows Jenkins agent
 */

pipeline {
    agent any

    environment {
        IMAGE_TAG = "${BUILD_NUMBER}"
        COMPOSE_PROJECT_NAME = "quicknotes"
    }

    options {
        buildDiscarder(logRotator(numToKeepStr: '10'))
        timeout(time: 30, unit: 'MINUTES')
        disableConcurrentBuilds()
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
        // STAGE 2: Install Frontend Dependencies
        // ============================================
        stage('Install Frontend Dependencies') {
            steps {
                dir('frontend') {
                    echo 'Installing frontend dependencies...'
                    bat 'npm install'
                    echo 'Frontend dependencies installed successfully.'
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
                    echo 'Frontend build completed. Output in dist/'
                }
            }
            post {
                success {
                    archiveArtifacts artifacts: 'frontend/dist/**/*', fingerprint: true
                }
            }
        }

        // ============================================
        // STAGE 4: Backend Dependencies (Optional on Windows)
        // ============================================
        stage('Install Backend Dependencies') {
            steps {
                script {
                    def pythonAvailable = bat label: 'Check Python', returnStatus: true, script: 'python --version'
                    if (pythonAvailable == 0) {
                        dir('backend') {
                            echo 'Installing backend dependencies...'
                            bat '''
                                python -m venv venv
                                call venv\\Scripts\\activate.bat
                                pip install --upgrade pip
                                pip install -r requirements.txt
                            '''
                            echo 'Backend dependencies installed successfully.'
                        }
                    } else {
                        echo 'Python not found on this Jenkins agent. Skipping backend dependency installation.'
                    }
                }
            }
        }

        // ============================================
        // STAGE 5: Test Backend (Optional on Windows)
        // ============================================
        stage('Test Backend') {
            steps {
                script {
                    def pythonAvailable = bat label: 'Check Python', returnStatus: true, script: 'python --version'
                    if (pythonAvailable == 0) {
                        dir('backend') {
                            echo 'Running backend tests...'
                            bat '''
                                call venv\\Scripts\\activate.bat
                                python -c "from app import app; print('App imports successfully')"
                                python -c "from database import init_db; init_db(); print('Database initializes successfully')"
                            '''
                            echo 'Backend tests passed.'
                        }
                    } else {
                        echo 'Python not found. Skipping backend tests.'
                    }
                }
            }
        }

        // ============================================
        // STAGE 6: Build Docker Images (Optional on Windows)
        // ============================================
        stage('Build Docker Images') {
            steps {
                script {
                    def dockerAvailable = bat label: 'Check Docker', returnStatus: true, script: 'docker --version'
                    if (dockerAvailable == 0) {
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
                        echo 'All Docker images built successfully!'
                    } else {
                        echo 'Docker not found on this Jenkins agent. Skipping Docker image builds.'
                    }
                }
            }
        }

        // ============================================
        // STAGE 7: Deploy with Docker Compose (Optional on Windows)
        // ============================================
        stage('Deploy') {
            when {
                branch 'main'
            }
            steps {
                script {
                    def dockerAvailable = bat label: 'Check Docker', returnStatus: true, script: 'docker --version'
                    if (dockerAvailable == 0) {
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
                        echo 'Deployment successful!'
                    } else {
                        echo 'Docker not found. Skipping deployment.'
                    }
                }
            }
        }

        // ============================================
        // STAGE 8: Post-Deployment Verification (Optional on Windows)
        // ============================================
        stage('Verify Deployment') {
            when {
                branch 'main'
            }
            steps {
                script {
                    def dockerAvailable = bat label: 'Check Docker', returnStatus: true, script: 'docker --version'
                    if (dockerAvailable == 0) {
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
                    } else {
                        echo 'Docker not found. Skipping deployment verification.'
                    }
                }
            }
        }
    }

    // ============================================
    // POST ACTIONS (Run after all stages)
    // ============================================
    post {
        always {
            echo 'Pipeline completed. Cleaning up...'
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