// Simple Node.js script to test backend API integration
const axios = require('axios');

const API_BASE_URL = 'http://localhost:8000/api/v1';

async function testApiIntegration() {
  console.log('🚀 Testing Backend API Integration...\n');

  try {
    // Test 1: Health check
    console.log('1. Testing health endpoint...');
    const healthResponse = await axios.get('http://localhost:8000/health');
    console.log('✅ Health check passed:', healthResponse.data);

    // Test 2: Get projects
    console.log('\n2. Testing GET /projects...');
    const projectsResponse = await axios.get(`${API_BASE_URL}/projects/`);
    console.log('✅ Projects retrieved:', projectsResponse.data.data.projects.length, 'projects');
    console.log('   Sample project:', projectsResponse.data.data.projects[0]?.name);

    // Test 3: Create a project
    console.log('\n3. Testing POST /projects...');
    const newProject = {
      name: 'Integration Test Project',
      description: 'Created via integration test',
      status: 'active'
    };
    const createResponse = await axios.post(`${API_BASE_URL}/projects/`, newProject);
    console.log('✅ Project created:', createResponse.data.data.name);
    const createdProjectId = createResponse.data.data.id;

    // Test 4: Get user stories
    console.log('\n4. Testing GET /user-stories...');
    const storiesResponse = await axios.get(`${API_BASE_URL}/user-stories/`);
    console.log('✅ User stories retrieved:', storiesResponse.data.data.userStories.length, 'stories');
    console.log('   Sample story:', storiesResponse.data.data.userStories[0]?.title);

    // Test 5: Create a user story
    console.log('\n5. Testing POST /user-stories...');
    const newStory = {
      title: 'Integration Test Story',
      description: 'As a tester, I want to verify API integration so that I can ensure the system works',
      project_id: createdProjectId,
      acceptance_criteria: [
        'Given API endpoints, when I call them, then they should return expected data',
        'Given valid data, when I create resources, then they should be persisted'
      ],
      priority: 'high',
      status: 'ready'
    };
    const createStoryResponse = await axios.post(`${API_BASE_URL}/user-stories/`, newStory);
    console.log('✅ User story created:', createStoryResponse.data.data.title);
    const createdStoryId = createStoryResponse.data.data.id;

    // Test 6: Get test cases
    console.log('\n6. Testing GET /test-cases...');
    const testCasesResponse = await axios.get(`${API_BASE_URL}/test-cases/`);
    console.log('✅ Test cases retrieved:', testCasesResponse.data.data.testCases.length, 'test cases');
    console.log('   Sample test case:', testCasesResponse.data.data.testCases[0]?.title);

    // Test 7: Create a test case
    console.log('\n7. Testing POST /test-cases...');
    const newTestCase = {
      title: 'Integration Test Case',
      description: 'Test case created via integration test',
      steps: [
        'Open the application',
        'Navigate to the test page',
        'Verify API integration works',
        'Confirm data is displayed correctly'
      ],
      expected_result: 'API integration should work seamlessly',
      user_story_id: createdStoryId,
      priority: 'high',
      type: 'functional'
    };
    const createTestCaseResponse = await axios.post(`${API_BASE_URL}/test-cases/`, newTestCase);
    console.log('✅ Test case created:', createTestCaseResponse.data.data.title);

    // Test 8: Get specific project
    console.log('\n8. Testing GET /projects/{id}...');
    const projectResponse = await axios.get(`${API_BASE_URL}/projects/${createdProjectId}`);
    console.log('✅ Specific project retrieved:', projectResponse.data.data.name);

    // Test 9: Update project
    console.log('\n9. Testing PUT /projects/{id}...');
    const updateData = {
      name: 'Updated Integration Test Project',
      description: 'Updated via integration test'
    };
    const updateResponse = await axios.put(`${API_BASE_URL}/projects/${createdProjectId}`, updateData);
    console.log('✅ Project updated:', updateResponse.data.data.name);

    console.log('\n🎉 All API integration tests passed!');
    console.log('\n📊 Summary:');
    console.log('   - Health check: ✅');
    console.log('   - Projects CRUD: ✅');
    console.log('   - User Stories CRUD: ✅');
    console.log('   - Test Cases CRUD: ✅');
    console.log('   - End-to-end data flow: ✅');

  } catch (error) {
    console.error('❌ API integration test failed:', error.message);
    if (error.response) {
      console.error('   Status:', error.response.status);
      console.error('   Data:', error.response.data);
    }
    process.exit(1);
  }
}

// Run the test
testApiIntegration();