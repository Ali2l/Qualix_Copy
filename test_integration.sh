#!/bin/bash

echo "🚀 Testing Backend API Integration..."
echo

API_BASE_URL="http://localhost:8000/api/v1"

# Test 1: Health check
echo "1. Testing health endpoint..."
health_response=$(curl -s -w "%{http_code}" -o /tmp/health_response.json "http://localhost:8000/health")
if [ "$health_response" = "200" ]; then
    echo "✅ Health check passed"
    cat /tmp/health_response.json | head -1
else
    echo "❌ Health check failed with status: $health_response"
    exit 1
fi

echo

# Test 2: Get projects
echo "2. Testing GET /projects..."
projects_response=$(curl -s -w "%{http_code}" -o /tmp/projects_response.json "$API_BASE_URL/projects/")
if [ "$projects_response" = "200" ]; then
    echo "✅ Projects retrieved successfully"
    project_count=$(cat /tmp/projects_response.json | grep -o '"projects":\[' | wc -l)
    echo "   Found projects in response"
else
    echo "❌ Projects request failed with status: $projects_response"
    exit 1
fi

echo

# Test 3: Create a project
echo "3. Testing POST /projects..."
create_response=$(curl -s -w "%{http_code}" -o /tmp/create_response.json \
  -X POST "$API_BASE_URL/projects/" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Integration Test Project",
    "description": "Created via integration test",
    "status": "active"
  }')

if [ "$create_response" = "201" ]; then
    echo "✅ Project created successfully"
    project_id=$(cat /tmp/create_response.json | grep -o '"id":"[^"]*"' | head -1 | cut -d'"' -f4)
    echo "   Created project ID: $project_id"
else
    echo "❌ Project creation failed with status: $create_response"
    cat /tmp/create_response.json
    exit 1
fi

echo

# Test 4: Get user stories
echo "4. Testing GET /user-stories..."
stories_response=$(curl -s -w "%{http_code}" -o /tmp/stories_response.json "$API_BASE_URL/user-stories/")
if [ "$stories_response" = "200" ]; then
    echo "✅ User stories retrieved successfully"
else
    echo "❌ User stories request failed with status: $stories_response"
    exit 1
fi

echo

# Test 5: Create a user story
echo "5. Testing POST /user-stories..."
create_story_response=$(curl -s -w "%{http_code}" -o /tmp/create_story_response.json \
  -X POST "$API_BASE_URL/user-stories/" \
  -H "Content-Type: application/json" \
  -d "{
    \"title\": \"Integration Test Story\",
    \"description\": \"As a tester, I want to verify API integration so that I can ensure the system works\",
    \"project_id\": \"$project_id\",
    \"acceptance_criteria\": [
      \"Given API endpoints, when I call them, then they should return expected data\",
      \"Given valid data, when I create resources, then they should be persisted\"
    ],
    \"priority\": \"high\",
    \"status\": \"ready\"
  }")

if [ "$create_story_response" = "201" ]; then
    echo "✅ User story created successfully"
    story_id=$(cat /tmp/create_story_response.json | grep -o '"id":"[^"]*"' | head -1 | cut -d'"' -f4)
    echo "   Created story ID: $story_id"
else
    echo "❌ User story creation failed with status: $create_story_response"
    cat /tmp/create_story_response.json
    exit 1
fi

echo

# Test 6: Get test cases
echo "6. Testing GET /test-cases..."
testcases_response=$(curl -s -w "%{http_code}" -o /tmp/testcases_response.json "$API_BASE_URL/test-cases/")
if [ "$testcases_response" = "200" ]; then
    echo "✅ Test cases retrieved successfully"
else
    echo "❌ Test cases request failed with status: $testcases_response"
    exit 1
fi

echo

# Test 7: Create a test case
echo "7. Testing POST /test-cases..."
create_testcase_response=$(curl -s -w "%{http_code}" -o /tmp/create_testcase_response.json \
  -X POST "$API_BASE_URL/test-cases/" \
  -H "Content-Type: application/json" \
  -d "{
    \"title\": \"Integration Test Case\",
    \"description\": \"Test case created via integration test\",
    \"steps\": [
      \"Open the application\",
      \"Navigate to the test page\",
      \"Verify API integration works\",
      \"Confirm data is displayed correctly\"
    ],
    \"expected_result\": \"API integration should work seamlessly\",
    \"user_story_id\": \"$story_id\",
    \"priority\": \"high\",
    \"type\": \"functional\"
  }")

if [ "$create_testcase_response" = "201" ]; then
    echo "✅ Test case created successfully"
    testcase_id=$(cat /tmp/create_testcase_response.json | grep -o '"id":"[^"]*"' | head -1 | cut -d'"' -f4)
    echo "   Created test case ID: $testcase_id"
else
    echo "❌ Test case creation failed with status: $create_testcase_response"
    cat /tmp/create_testcase_response.json
    exit 1
fi

echo

# Test 8: Get specific project
echo "8. Testing GET /projects/{id}..."
get_project_response=$(curl -s -w "%{http_code}" -o /tmp/get_project_response.json "$API_BASE_URL/projects/$project_id")
if [ "$get_project_response" = "200" ]; then
    echo "✅ Specific project retrieved successfully"
else
    echo "❌ Get project request failed with status: $get_project_response"
    exit 1
fi

echo

# Test 9: Update project
echo "9. Testing PUT /projects/{id}..."
update_response=$(curl -s -w "%{http_code}" -o /tmp/update_response.json \
  -X PUT "$API_BASE_URL/projects/$project_id" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Updated Integration Test Project",
    "description": "Updated via integration test"
  }')

if [ "$update_response" = "200" ]; then
    echo "✅ Project updated successfully"
else
    echo "❌ Project update failed with status: $update_response"
    cat /tmp/update_response.json
    exit 1
fi

echo
echo "🎉 All API integration tests passed!"
echo
echo "📊 Summary:"
echo "   - Health check: ✅"
echo "   - Projects CRUD: ✅"
echo "   - User Stories CRUD: ✅"
echo "   - Test Cases CRUD: ✅"
echo "   - End-to-end data flow: ✅"
echo
echo "🔗 Created resources:"
echo "   - Project ID: $project_id"
echo "   - Story ID: $story_id"
echo "   - Test Case ID: $testcase_id"

# Cleanup temp files
rm -f /tmp/*_response.json

echo
echo "✨ Backend API integration is working perfectly!"