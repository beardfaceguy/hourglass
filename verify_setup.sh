#!/bin/bash

echo "🔍 HouRglass HR System - Setup Verification"
echo "=========================================="

# Check if we're in the right directory
if [ ! -f "docker-compose.yml" ]; then
    echo "❌ Error: Please run this script from the project root directory"
    exit 1
fi

echo "✅ Project structure verified"

# Check Docker services
echo ""
echo "🐳 Checking Docker services..."
if command -v docker &> /dev/null; then
    docker compose ps
else
    echo "❌ Docker not found. Please install Docker first."
    exit 1
fi

# Check backend basedpyright
echo ""
echo "🔧 Checking backend type safety..."
cd backend
if command -v basedpyright &> /dev/null; then
    echo "Running basedpyright..."
    basedpyright_output=$(basedpyright 2>&1)
    echo "$basedpyright_output"
    
    if echo "$basedpyright_output" | grep -q "0 errors, 0 warnings, 0 notes"; then
        echo "✅ Backend type safety: PASSED"
    else
        echo "❌ Backend type safety: FAILED"
        echo "Please check the basedpyright output above"
    fi
else
    echo "❌ basedpyright not found. Please install it: pip install basedpyright"
fi

# Check if services are running
echo ""
echo "🌐 Checking service endpoints..."
cd ..

# Check backend health
if curl -s http://localhost:8000/health > /dev/null; then
    echo "✅ Backend (http://localhost:8000): RUNNING"
else
    echo "❌ Backend (http://localhost:8000): NOT RESPONDING"
fi

# Check frontend
if curl -s http://localhost:3000 > /dev/null; then
    echo "✅ Frontend (http://localhost:3000): RUNNING"
else
    echo "❌ Frontend (http://localhost:3000): NOT RESPONDING"
fi

# Check database
if docker compose exec -T db pg_isready -U postgres > /dev/null 2>&1; then
    echo "✅ Database (PostgreSQL): RUNNING"
else
    echo "❌ Database (PostgreSQL): NOT RESPONDING"
fi

# Check Redis
if docker compose exec -T redis redis-cli ping > /dev/null 2>&1; then
    echo "✅ Redis: RUNNING"
else
    echo "❌ Redis: NOT RESPONDING"
fi

echo ""
echo "📊 Summary:"
echo "==========="

# Count running services
running_services=$(docker compose ps --format json | jq -r '.State' | grep -c "running" 2>/dev/null || echo "0")
total_services=$(docker compose ps --format json | jq -r '.State' | wc -l 2>/dev/null || echo "0")

echo "Docker services: $running_services/$total_services running"
echo "Backend type safety: $(if echo "$basedpyright_output" | grep -q "0 errors, 0 warnings, 0 notes"; then echo "PASSED"; else echo "FAILED"; fi)"
echo "Service endpoints: $(if curl -s http://localhost:8000/health > /dev/null && curl -s http://localhost:3000 > /dev/null; then echo "ALL RESPONDING"; else echo "SOME ISSUES"; fi)"

echo ""
echo "🎯 Next Steps:"
echo "=============="
echo "1. If all checks pass: Your system is ready to use!"
echo "2. If you see IDE errors: Follow the troubleshooting guide in PROGRESS_SUMMARY.md"
echo "3. If services aren't running: Run 'docker compose up -d'"
echo "4. If basedpyright fails: Check the configuration in backend/pyproject.toml"

echo ""
echo "🌐 Access your system:"
echo "====================="
echo "Frontend: http://localhost:3000"
echo "Backend API: http://localhost:8000"
echo "API Documentation: http://localhost:8000/docs"

echo ""
echo "🎉 Verification complete!"

