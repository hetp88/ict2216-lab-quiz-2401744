#!/bin/sh
set -e

SONAR_URL="http://sonarqube:9000"
NEW_PASSWORD="${NEW_ADMIN_PASSWORD}"

echo "Waiting for SonarQube to be ready..."
until curl -sf "$SONAR_URL/api/system/status" | grep -q '"status":"UP"'; do
  sleep 5
done
echo "SonarQube is up."

if curl -sf -u "admin:${NEW_PASSWORD}" "$SONAR_URL/api/authentication/validate" | grep -q '"valid":true'; then
  echo "Admin password already configured."
else
  echo "Setting admin password..."
  curl -s -u admin:admin -X POST "$SONAR_URL/api/users/change_password" \
    --data-urlencode "login=admin" \
    --data-urlencode "password=${NEW_PASSWORD}" \
    --data-urlencode "previousPassword=admin"
  echo "Admin password set."
fi

echo "Ensuring project exists: ${SONAR_PROJECT_KEY}"
curl -s -u "admin:${NEW_PASSWORD}" -X POST "$SONAR_URL/api/projects/create" \
  --data-urlencode "project=${SONAR_PROJECT_KEY}" \
  --data-urlencode "name=${SONAR_PROJECT_KEY}" > /dev/null || true

echo "Generating scan token..."
curl -s -u "admin:${NEW_PASSWORD}" -X POST "$SONAR_URL/api/user_tokens/revoke" \
  --data-urlencode "name=scan-token" > /dev/null || true

curl -s -u "admin:${NEW_PASSWORD}" -X POST "$SONAR_URL/api/user_tokens/generate" \
  --data-urlencode "name=scan-token" \
  | sed -n 's/.*"token":"\([^"]*\)".*/\1/p' > /shared/token.txt

echo "Token saved to /shared/token.txt."
