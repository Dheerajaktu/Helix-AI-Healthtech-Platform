pipeline{
    agent any
    stages {
        stage('Checkout'){
            steps{
                 echo 'Source code checkout completed'
            }
        }
        stage('Build'){
            steps {
                sh './mvnw clean compile -B'
            }
        }
        stage('Test') {
            steps {
                sh './mvnw test -B'
            }
        }
        stage('Package') {
            steps {
                sh './mvnw package -DskipTests -B'
            }
        }
    }
    post {
        success {
            echo 'Helix CI Pipeline Successful!'
        }
        failure {
            echo 'Helix CI Pipeline Failed!'
        }
    }
}