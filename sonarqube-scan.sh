#!/bin/sh
set -e

TOKEN=$(cat /shared/token.txt)

sonar-scanner \
  -Dsonar.projectKey="${SONAR_PROJECT_KEY}" \
  -Dsonar.sources=/usr/src \
  -Dsonar.working.directory=/tmp/scannerwork \
  -Dsonar.exclusions=**/100k-most-used-passwords-NCSC.txt \
  -Dsonar.host.url=http://sonarqube:9000 \
  -Dsonar.token="${TOKEN}"
