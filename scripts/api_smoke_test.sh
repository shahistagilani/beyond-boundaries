#!/usr/bin/env bash
# Create, read, update, and soft-delete the draft sample opportunity.
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
BASE_URL="${BASE_URL:-http://127.0.0.1:8000/api/v1}"
if [[ -z "${ADMIN_API_TOKEN:-}" ]]; then
  echo "ADMIN_API_TOKEN is required" >&2
  exit 1
fi

auth=(-H "Authorization: Bearer ${ADMIN_API_TOKEN}" -H "Content-Type: application/json")
create_payload="$ROOT/docs/api/samples/create_opportunity.json"
update_payload="$ROOT/docs/api/samples/update_opportunity.json"

cleanup() {
  if [[ -n "${OPPORTUNITY_ID:-}" ]]; then
    curl -sS -X DELETE "$BASE_URL/admin/opportunities/${OPPORTUNITY_ID}" \
      -H "Authorization: Bearer ${ADMIN_API_TOKEN}" >/dev/null || true
  fi
}
trap cleanup EXIT

echo "Creating sample-test-opportunity"
create_body="$(mktemp)"
create_code="$(curl -sS -o "$create_body" -w '%{http_code}' -X POST "$BASE_URL/admin/opportunities" \
  "${auth[@]}" --data @"$create_payload")"
if [[ "$create_code" == "409" ]]; then
  echo "Sample already exists; looking it up"
  list_body="$(curl -sS "$BASE_URL/admin/opportunities?status=draft&include_expired=true&include_deleted=true&page_size=200" \
    -H "Authorization: Bearer ${ADMIN_API_TOKEN}")"
  OPPORTUNITY_ID="$(python3 -c 'import json,sys; data=json.load(sys.stdin); print(next(item["id"] for item in data["items"] if item["slug"]=="sample-test-opportunity"))' <<<"$list_body")"
  curl -sS -X PATCH "$BASE_URL/admin/opportunities/${OPPORTUNITY_ID}" \
    "${auth[@]}" --data @"$create_payload" >/dev/null || true
elif [[ "$create_code" != "201" ]]; then
  echo "Create failed ($create_code): $(cat "$create_body")" >&2
  exit 1
else
  OPPORTUNITY_ID="$(python3 -c 'import json,sys; print(json.load(sys.stdin)["id"])' < "$create_body")"
fi

echo "Fetching $OPPORTUNITY_ID"
get_body="$(curl -sS -w '\n%{http_code}' "$BASE_URL/admin/opportunities/${OPPORTUNITY_ID}" \
  -H "Authorization: Bearer ${ADMIN_API_TOKEN}")"
get_code="$(tail -n1 <<<"$get_body")"
if [[ "$get_code" != "200" ]]; then
  echo "Get failed ($get_code)" >&2
  exit 1
fi

echo "Updating $OPPORTUNITY_ID"
update_code="$(curl -sS -o /tmp/bb_update.json -w '%{http_code}' -X PATCH \
  "$BASE_URL/admin/opportunities/${OPPORTUNITY_ID}" "${auth[@]}" --data @"$update_payload")"
if [[ "$update_code" != "200" ]]; then
  echo "Update failed ($update_code): $(cat /tmp/bb_update.json)" >&2
  exit 1
fi

echo "Soft-deleting $OPPORTUNITY_ID"
delete_code="$(curl -sS -o /tmp/bb_delete.json -w '%{http_code}' -X DELETE \
  "$BASE_URL/admin/opportunities/${OPPORTUNITY_ID}" -H "Authorization: Bearer ${ADMIN_API_TOKEN}")"
if [[ "$delete_code" != "200" ]]; then
  echo "Delete failed ($delete_code): $(cat /tmp/bb_delete.json)" >&2
  exit 1
fi

python3 - <<'PY'
import json
from pathlib import Path
body = json.loads(Path("/tmp/bb_delete.json").read_text())
if not body.get("deleted_at"):
    raise SystemExit("Delete response did not include deleted_at")
print("Smoke test passed")
PY

OPPORTUNITY_ID=""
