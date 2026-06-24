#!/bin/bash
# Install git pre-push hook for AI log submission
set -e

HOOK_FILE=".git/hooks/pre-push"

cat > "$HOOK_FILE" << 'EOF'
#!/bin/sh
# Submit AI logs to grading server before push
if command -v python >/dev/null 2>&1 && python --version >/dev/null 2>&1; then
  python scripts/submit_log.py
elif command -v python3 >/dev/null 2>&1 && python3 --version >/dev/null 2>&1; then
  python3 scripts/submit_log.py
elif command -v py >/dev/null 2>&1 && py -3 --version >/dev/null 2>&1; then
  py -3 scripts/submit_log.py
else
  echo "[ai-log] Python not found; skipping log submission."
fi
exit 0  # Never block push
EOF

chmod +x "$HOOK_FILE"
echo "[ai-log] Git pre-push hook installed."

# Create .ai-log directory if not exists
mkdir -p .ai-log
touch .ai-log/.gitkeep

echo "[ai-log] Setup complete. Configure AI_LOG_SERVER in your .env file."
