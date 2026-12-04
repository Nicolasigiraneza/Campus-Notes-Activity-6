pipeline {
    agent any

    environment {
        SECURITY_IMAGE = "campus-notes-security:1.0"
        SECURITY_CONTAINER = "campus-notes-security-${BUILD_NUMBER}"
    }

    stages {
        stage('Build Security Scanner') {
            steps {
                echo 'Building Activity 5 security scanner...'

                sh '''
                    docker build \
                        -f /workspace/campus-notes-sast/Dockerfile.security \
                        -t campus-notes-security:1.0 \
                        /workspace/campus-notes-sast
                '''
            }
        }

        stage('Run SAST Scan') {
            steps {
                echo 'Scanning Campus Notes source code with Bandit...'

                sh '''
                    set +e

                    docker create \
                        --name "$SECURITY_CONTAINER" \
                        campus-notes-security:1.0

                    if [ $? -ne 0 ]; then
                        exit 1
                    fi

                    docker start -a "$SECURITY_CONTAINER"
                    SCAN_STATUS=$?

                    docker cp \
                        "$SECURITY_CONTAINER:/app/bandit-report.json" \
                        "$WORKSPACE/bandit-report.json"

                    REPORT_STATUS=$?

                    docker rm -f "$SECURITY_CONTAINER"

                    if [ "$REPORT_STATUS" -ne 0 ]; then
                        exit "$REPORT_STATUS"
                    fi

                    exit 0
                '''
            }
        }

        stage('Publish Security Report') {
            steps {
                archiveArtifacts artifacts: 'bandit-report.json',
                                 fingerprint: true

                echo 'Bandit security report archived successfully.'
            }
        }
    }

    post {
        success {
            echo 'Activity 5 SAST scan completed successfully!'
        }

        failure {
            echo 'Activity 5 SAST pipeline failed. Check the console output.'
        }
    }
}
