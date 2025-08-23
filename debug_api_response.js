// Simple test to understand API response structure
const axios = require('axios');

async function testApiResponses() {
    const client = axios.create({
        baseURL: 'http://localhost:8000',
        headers: {
            'Authorization': 'Bearer YOUR_FIREBASE_TOKEN_HERE'
        }
    });

    try {
        console.log('=== Testing API Responses ===\n');

        // Test projects
        const projectsResponse = await client.get('/api/v1/projects-simple/');
        console.log('Projects Response Structure:');
        console.log('- Type:', typeof projectsResponse.data);
        console.log('- Keys:', Object.keys(projectsResponse.data));
        console.log('- Data type:', typeof projectsResponse.data.data);
        console.log('- Data length:', projectsResponse.data.data?.length);
        console.log('- Sample:', JSON.stringify(projectsResponse.data, null, 2).substring(0, 200) + '...\n');

        // Test user stories
        const storiesResponse = await client.get('/api/v1/user-stories/');
        console.log('User Stories Response Structure:');
        console.log('- Type:', typeof storiesResponse.data);
        console.log('- Keys:', Object.keys(storiesResponse.data));
        console.log('- Data type:', typeof storiesResponse.data.data);
        console.log('- Data length:', storiesResponse.data.data?.length);
        console.log('- Sample:', JSON.stringify(storiesResponse.data, null, 2).substring(0, 200) + '...\n');

        // Test dashboard
        const dashboardResponse = await client.get('/api/v1/dashboard/metrics');
        console.log('Dashboard Response Structure:');
        console.log('- Type:', typeof dashboardResponse.data);
        console.log('- Keys:', Object.keys(dashboardResponse.data));
        console.log('- Sample:', JSON.stringify(dashboardResponse.data, null, 2).substring(0, 200) + '...\n');

    } catch (error) {
        console.error('Error:', error.message);
    }
}

testApiResponses();