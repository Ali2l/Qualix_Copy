import { collection, getDocs, query, where, limit } from "firebase/firestore";
import { db } from '../firebase';

// Interfaces
export interface Project {
  id: string;
  name: string;
  description: string;
  status: 'active' | 'archived';
  priority: 'high' | 'medium' | 'low';
  tenant_id: string;
  team_size: number;
  created_at: string;
}

export interface UserStory {
  id: string;
  title: string;
  summary: string;
  description: string;
  status: 'done' | 'in_progress' | 'todo';
  priority: 'low' | 'medium' | 'high' | 'critical';
  sprint: string;
  release: string;
  project_id: string;
  cleaned: boolean;
  tenant_id: string;
  created_at: string;
}

export interface TestCase {
  id: string;
  user_story_id: string;
  project_id: string;
  title: string;
  steps: string[];
  expected_result: string;
  status: 'valid' | 'invalid';
  approved: boolean;
  tenant_id: string;
  created_at: string;
}

export interface Request {
  id: string;
  name: string;
  email: string;
  requested_role: string;
  reason: string;
  status: 'pending' | 'approved' | 'rejected';
  tenant_id: string;
  created_at: string;
}

// Default tenant ID for now (in a real app, this would come from user context)
const DEFAULT_TENANT_ID = "tenant-001";

export async function fetchProjects(): Promise<Project[]> {
  try {
    const q = query(
      collection(db, "projects"),
      where("tenant_id", "==", DEFAULT_TENANT_ID),
      limit(50)
    );
    
    const snapshot = await getDocs(q);
    return snapshot.docs.map((doc) => ({
      id: doc.id,
      ...doc.data(),
    })) as Project[];
  } catch (error) {
    console.error("Error fetching projects:", error);
    return [];
  }
}

export async function fetchUserStories(projectId?: string): Promise<UserStory[]> {
  try {
    let q = query(
      collection(db, "user_stories"),
      where("tenant_id", "==", DEFAULT_TENANT_ID),
      limit(100)
    );

    if (projectId) {
      q = query(
        collection(db, "user_stories"),
        where("tenant_id", "==", DEFAULT_TENANT_ID),
        where("project_id", "==", projectId),
        limit(100)
      );
    }
    
    const snapshot = await getDocs(q);
    return snapshot.docs.map((doc) => ({
      id: doc.id,
      ...doc.data(),
    })) as UserStory[];
  } catch (error) {
    console.error("Error fetching user stories:", error);
    return [];
  }
}

export async function fetchTestCases(): Promise<TestCase[]> {
  try {
    const q = query(
      collection(db, "generated_testcases"),
      where("tenant_id", "==", DEFAULT_TENANT_ID),
      limit(500)
    );
    
    const snapshot = await getDocs(q);
    return snapshot.docs.map((doc) => ({
      id: doc.id,
      ...doc.data(),
    })) as TestCase[];
  } catch (error) {
    console.error("Error fetching test cases:", error);
    return [];
  }
}

export async function fetchRequests(): Promise<Request[]> {
  try {
    const q = query(
      collection(db, "requests"),
      where("tenant_id", "==", DEFAULT_TENANT_ID),
      limit(50)
    );
    
    const snapshot = await getDocs(q);
    return snapshot.docs.map((doc) => ({
      id: doc.id,
      ...doc.data(),
    })) as Request[];
  } catch (error) {
    console.error("Error fetching requests:", error);
    return [];
  }
}

export async function fetchSprintMappings(): Promise<any[]> {
  try {
    const q = query(
      collection(db, "sprint_mappings"),
      where("tenant_id", "==", DEFAULT_TENANT_ID),
      limit(100)
    );
    
    const snapshot = await getDocs(q);
    return snapshot.docs.map((doc) => ({
      id: doc.id,
      ...doc.data(),
    }));
  } catch (error) {
    console.error("Error fetching sprint mappings:", error);
    return [];
  }
}

export async function fetchDashboardStats() {
  try {
    // Fetch all data in parallel
    const [projects, userStories, testCases, sprintMappings] = await Promise.all([
      fetchProjects(),
      fetchUserStories(),
      fetchTestCases(),
      fetchSprintMappings()
    ]);

    // Calculate stats
    const cleanedUserStories = userStories.filter(story => story.cleaned).length;
    const validTestCases = testCases.filter(tc => tc.status === 'valid').length;
    const approvedTestCases = testCases.filter(tc => tc.approved).length;
    const approvalRate = testCases.length > 0 ? (approvedTestCases / testCases.length) * 100 : 0;

    return {
      totalProjects: projects.length,
      rawUserStories: userStories.length,
      cleanedUserStories,
      generatedTestCases: testCases.length,
      validTestCases,
      invalidTestCases: testCases.length - validTestCases,
      sprintMappings: sprintMappings.length,
      approvalRate: Math.round(approvalRate * 100) / 100
    };
  } catch (error) {
    console.error("Error fetching dashboard stats:", error);
    return {
      totalProjects: 0,
      rawUserStories: 0,
      cleanedUserStories: 0,
      generatedTestCases: 0,
      validTestCases: 0,
      invalidTestCases: 0,
      sprintMappings: 0,
      approvalRate: 0
    };
  }
}