#!/bin/bash
# =============================================================
#  一键启动 — Acme Chemical Employee Assistant
#  放到 employee-assistant/ 根目录，chmod +x run.sh 后运行
# =============================================================

cd "$(dirname "$0")"

echo "🚀 Starting Employee Assistant..."

# ── 1. 检查 Ollama ────────────────────────────────────────────
if ! curl -s --max-time 2 http://localhost:11434 > /dev/null 2>&1; then
    echo "⚠️  Ollama not running — launching..."
    open -a Ollama 2>/dev/null || true
    echo "Waiting 6s for Ollama to start..."
    sleep 6
fi

# ── 2. 下载模型（如果还没有）────────────────────────────────
if ! ollama list 2>/dev/null | grep -q "qwen2.5:7b"; then
    echo "📥 First run: pulling qwen2.5:7b (~4-5 GB)..."
    ollama pull qwen2.5:7b
fi

# ── 3. 创建虚拟环境（如果还没有）───────────────────────────
if [ ! -d ".venv" ]; then
    echo "🔧 Creating virtual environment..."
    python3 -m venv .venv
fi

# ── 4. 激活虚拟环境 ───────────────────────────────────────────
source .venv/bin/activate

# ── 5. 安装项目依赖 ───────────────────────────────────────────
if [ ! -f ".venv/.deps_ok" ] || [ requirements.txt -nt ".venv/.deps_ok" ]; then
    echo "📦 Installing project dependencies..."
    pip install -r requirements.txt --quiet
    touch .venv/.deps_ok
else
    echo "✅ Project dependencies up to date."
fi

# ── 6. 确保 pywebview 已安装（单独处理，不依赖 requirements.txt）
if ! python -c "import webview" 2>/dev/null; then
    echo "📦 Installing pywebview..."
    pip install pywebview --quiet
fi

# ── 7. 初始化 .env ────────────────────────────────────────────
if [ ! -f ".env" ]; then
    echo "⚙️  Creating .env from template..."
    cp .env.example .env
    echo ""
    echo "📌 To enable admin uploads, run:"
    echo "   python scripts/hash_password.py"
    echo "   and paste the result into .env at ADMIN_PASSWORD_HASH="
    echo ""
fi

# ── 8. 启动原生桌面窗口 ───────────────────────────────────────
echo "🖥️  Opening native window..."
python launcher.py
