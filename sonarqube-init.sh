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
  exit 0
fi

echo "Setting admin password..."
curl -s -u admin:admin -X POST "$SONAR_URL/api/users/change_password" \
  --data-urlencode "login=admin" \
  --data-urlencode "password=${NEW_PASSWORD}" \
  --data-urlencode "previousPassword=admin"
echo "Admin password set."
